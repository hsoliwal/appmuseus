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
