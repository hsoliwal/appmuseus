"""AppMuseus text-only interchange extension, no application or database access."""
import argparse
import json
import os
import tempfile
import re
import sys
from pathlib import Path

MAX_BYTES = 2 * 1024 * 1024
FIELDS = {"id", "idioma", "titol", "descripcio"}
LANGUAGES = {"ca", "es", "en", "fr"}
ID = re.compile(r"fixture-[a-z0-9]+(?:-[a-z0-9]+)*\Z")

def unique(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("duplicate field")
        out[k] = v
    return out

def valid_text(v, limit):
    return (type(v) is str and bool(v.strip()) and
            len(v.encode("utf-16-le")) // 2 <= limit and
            all(c == "\n" or not (ord(c) < 32 or 127 <= ord(c) <= 159) for c in v))

def project(raw, locale):
    if locale not in LANGUAGES or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("input boundary")
    rows = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    if type(rows) is not list or not 0 < len(rows) <= 10000:
        raise ValueError("row boundary")
    output = {}
    for row in rows:
        if type(row) is not dict or set(row) != FIELDS or any(type(v) is not str for v in row.values()):
            raise ValueError("field boundary")
        key = row["id"]
        if len(key) > 64 or not ID.fullmatch(key) or row["idioma"] != locale:
            raise ValueError("explicit fixture ID and locale required")
        if key in output or not valid_text(row["titol"], 160) or not valid_text(row["descripcio"], 4096):
            raise ValueError("duplicate or invalid text")
        output[key] = {"id": key, "title": row["titol"], "description": row["descripcio"]}
    result = (json.dumps([output[k] for k in sorted(output)], ensure_ascii=False,
                         separators=(",", ":")) + "\n").encode("utf-8")
    if len(result) > MAX_BYTES:
        raise ValueError("output boundary")
    return result

def publish_new(output, payload):
    """Publish a closed, complete file once in a trusted local output directory."""
    stage = tempfile.TemporaryDirectory(dir=output.parent, prefix=".placeatlas-")
    try:
        pending = Path(stage.name) / "candidate"
        with pending.open("xb") as stream:
            if stream.write(payload) != len(payload):
                raise OSError("incomplete write")
        # A hard link creates the destination only if absent, including at a race.
        os.link(pending, output)
    finally:
        # The link, once created, is the commit point. Never roll back a winner.
        try:
            stage.cleanup()
        except OSError:
            print("DONOR_EVT\tAPP-MUSEUS-TEXT\tPROJECT\tCLEANUP_REQUIRED", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("locale", choices=sorted(LANGUAGES))
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    a = ap.parse_args()
    try:
        with a.input.open("rb") as f:
            result = project(f.read(MAX_BYTES + 1), a.locale)
        publish_new(a.output, result)
    except (ValueError, UnicodeError, OSError, RecursionError):
        print("DONOR_EVT\tAPP-MUSEUS-TEXT\tPROJECT\tREJECTED", file=sys.stderr)
        return 1
    print("DONOR_EVT\tAPP-MUSEUS-TEXT\tPROJECT\tCANDIDATE_ONLY")
    return 0

if __name__ == "__main__":
    sys.exit(main())
