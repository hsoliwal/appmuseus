import json
import unittest
import os
import subprocess
import sys
import tempfile
from unittest.mock import patch
from pathlib import Path
from project_text import project, publish_new, MAX_BYTES

class ProjectionTest(unittest.TestCase):
    def setUp(self):
        self.raw = Path(__file__).with_name("fixture.json").read_bytes()
        self.rows = json.loads(self.raw)
    def test_equivalence(self):
        out = project(self.raw, "en")
        self.assertEqual(["fixture-book", "fixture-tea"], [r["id"] for r in json.loads(out)])
        self.assertEqual(out, project(json.dumps(self.rows[::-1]).encode(), "en"))
        self.assertEqual(set(json.loads(out)[0]), {"id", "title", "description"})
    def test_refusals(self):
        for raw, locale in [
            (b"", "en"), (b"x" * (MAX_BYTES+1), "en"), (b"[\xff]", "en"),
            (self.raw, "ca"), (self.raw, "zz"), (b"[]", "en"),
            (self.raw + b"{}", "en"),
            (b'[{"id":"fixture-a","id":"fixture-b","idioma":"en","titol":"x","descripcio":"y"}]', "en"),
            (json.dumps(self.rows * 2).encode(), "en"),
            (json.dumps([dict(self.rows[0], extra="x")]).encode(), "en"),
            (json.dumps([dict(self.rows[0], id="not-fixture")]).encode(), "en"),
            (json.dumps([dict(self.rows[0], titol=" ")]).encode(), "en"),
            (json.dumps([dict(self.rows[0], descripcio="x"*4097)]).encode(), "en"),
            (json.dumps([dict(self.rows[0], descripcio="\x00")]).encode(), "en"),
            (json.dumps([dict(self.rows[0], titol=12)]).encode(), "en"),
            (json.dumps([dict(self.rows[0], titol="\ud800")]).encode(), "en"),
        ]:
            with self.subTest(locale=locale, size=len(raw)), self.assertRaises((ValueError, UnicodeError)):
                project(raw, locale)

class PublicationTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.output = self.root / "result.json"
        self.fixture = Path(__file__).with_name("fixture.json")
        self.payload = project(self.fixture.read_bytes(), "en")
        self.command = [sys.executable, "-B", str(self.fixture.with_name("project_text.py")),
                        "en", str(self.fixture), str(self.output)]

    def test_publish_exact_bytes(self):
        publish_new(self.output, self.payload)
        self.assertEqual(self.output.read_bytes(), self.payload)
        self.assertEqual(list(self.root.iterdir()), [self.output])

    def test_exclusive_name(self):
        self.output.write_bytes(b"prior")
        with self.assertRaises(FileExistsError):
            publish_new(self.output, self.payload)
        self.assertEqual(self.output.read_bytes(), b"prior")
        self.assertEqual(list(self.root.iterdir()), [self.output])

    def test_no_partial_result_on_write_or_close_failure(self):
        for mode in ("write", "close", "short"):
            with self.subTest(mode=mode):
                with patch("project_text.Path.open") as opened:
                    stream = opened.return_value
                    stream.__enter__.return_value = stream
                    stream.write.return_value = len(self.payload)
                    if mode == "write":
                        stream.write.side_effect = OSError("write")
                    if mode == "close":
                        stream.__exit__.side_effect = OSError("close")
                    if mode == "short":
                        stream.write.return_value = 3
                    with patch("project_text.os.link") as link, self.assertRaises(OSError):
                        publish_new(self.output, self.payload)
                    link.assert_not_called()
                self.assertEqual(list(self.root.iterdir()), [])

    def test_no_link_support(self):
        with patch("project_text.os.link", side_effect=OSError("unsupported")):
            with self.assertRaises(OSError):
                publish_new(self.output, self.payload)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_late_cleanup_error_keeps_winner(self):
        import io
        cleanup = tempfile.TemporaryDirectory.cleanup

        def report_error(stage):
            cleanup(stage)
            raise OSError("cleanup")

        with patch.object(tempfile.TemporaryDirectory, "cleanup", report_error), \
                patch("sys.stderr", new_callable=io.StringIO) as diagnostic:
            publish_new(self.output, self.payload)
        self.assertTrue(diagnostic.getvalue().endswith("CLEANUP_REQUIRED\n"))
        self.assertEqual(self.output.read_bytes(), self.payload)

    def test_competing_creation_at_commit(self):
        def win(tmp, target):
            self.assertEqual(Path(tmp).read_bytes(), self.payload)
            self.assertFalse(self.output.exists())
            self.output.write_bytes(b"winner")
            original(tmp, target)
        original = os.link
        with patch("project_text.os.link", side_effect=win), self.assertRaises(FileExistsError):
            publish_new(self.output, self.payload)
        self.assertEqual(self.output.read_bytes(), b"winner")
        self.assertEqual(list(self.root.iterdir()), [self.output])

    @unittest.skipUnless(sys.platform.startswith("linux"), "requires Linux file size limit")
    def test_disk_limit_then_retry(self):
        cap = ("import os,resource,signal,sys; "
               "signal.signal(signal.SIGXFSZ,signal.SIG_IGN); "
               "resource.setrlimit(resource.RLIMIT_FSIZE,(32,32)); "
               "os.execv(sys.argv[1],sys.argv[1:])")
        failed = subprocess.run([sys.executable, "-B", "-c", cap, *self.command],
                                capture_output=True, timeout=15)
        self.assertEqual(failed.returncode, 1)
        self.assertEqual(failed.stdout, b"")
        self.assertEqual(failed.stderr.strip(), b"DONOR_EVT\tAPP-MUSEUS-TEXT\tPROJECT\tREJECTED")
        self.assertEqual(list(self.root.iterdir()), [])
        retry = subprocess.run(self.command, capture_output=True, timeout=15)
        self.assertEqual(retry.returncode, 0)
        self.assertEqual(retry.stdout.strip(), b"DONOR_EVT\tAPP-MUSEUS-TEXT\tPROJECT\tCANDIDATE_ONLY")
        self.assertEqual(self.output.read_bytes(), self.payload)

    def test_two_cli_writers(self):
        writers = [subprocess.Popen(self.command, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE) for _ in range(2)]
        for proc in writers:
            with proc:
                proc.communicate(timeout=15)
        self.assertEqual(sorted(proc.returncode for proc in writers), [0, 1])
        self.assertEqual(self.output.read_bytes(), self.payload)
        self.assertEqual(list(self.root.iterdir()), [self.output])


if __name__ == "__main__":
    unittest.main(verbosity=2)
