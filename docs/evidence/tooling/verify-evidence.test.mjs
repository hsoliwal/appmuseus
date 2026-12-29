import { readFileSync } from 'node:fs'
import test from 'node:test'
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'

test('M3 evidence registries and diagrams verify', () => {
  const result = spawnSync(process.execPath, ['docs/evidence/tooling/verify-evidence.mjs'], { encoding: 'utf8' })
  assert.equal(result.status, 0, result.stderr)
  const value = JSON.parse(result.stdout)
  assert.equal(value.status, 'passed')
  assert.equal(value.sources, 32)
  assert.equal(value.requirements, 15)
  assert.equal(value.tests, 32)
  assert.equal(value.claims, 9)
  assert.equal(value.svgDiagrams, 3)
})

test('The P01 archive correction preserves the expected digest and points readers to local evidence', () => {
  const read = (name) => readFileSync(new URL('../' + name, import.meta.url), 'utf8')
  const manifest = JSON.parse(read('manifest.json'))
  const events = read('evidence-log.jsonl').trim().split(/\r?\n/).map((line) => JSON.parse(line))
  const correction = events.find((event) => event.eventId === 'EVT-20261229-P01-008')
  assert.ok(correction, 'Missing archive correction')
  assert.equal(correction.observedBytes, 10809)
  assert.equal(correction.status, 'incomplete')
  assert.equal(manifest.crossProjectArchive.bytes, 219912)
  assert.equal(manifest.crossProjectArchive.sha256, correction.expectedSha256)
  assert.notEqual(correction.observedSha256, correction.expectedSha256)
  assert.equal(correction.supersedes.length, 2)
  assert.equal(events.filter((event) => event.date === '2026-12-23').length, manifest.counts.standaloneLogEvents)
  for (const name of ['README.md', 'overview.md']) {
    const text = read(name)
    assert.doesNotMatch(text, /\]\([^)]*\.zip(?:[?#][^)]*)?\)/i)
    assert.match(text, /incomplete/i)
    assert.ok(text.includes('./evidence-log.jsonl'))
  }
})
