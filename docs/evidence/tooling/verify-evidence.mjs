import fs from 'node:fs'
import path from 'node:path'

const root = path.resolve('docs/evidence')
const json = (name) => JSON.parse(fs.readFileSync(path.join(root, name), 'utf8'))
const sources = json('sources.json')
const requirements = json('requirements.json')
const tests = json('tests.json')
const claims = json('claims.json')
const log = fs.readFileSync(path.join(root, 'evidence-log.jsonl'), 'utf8').trim().split(/\r?\n/).map((line) => JSON.parse(line))
const unique = (rows) => new Set(rows.map((row) => row.id)).size === rows.length
const sourceIds = new Set(sources.map((row) => row.id))
const eventIds = log.map((row) => row.eventId)

if (!unique(sources) || !unique(requirements) || !unique(tests) || !unique(claims)) throw new Error('Duplicate stable ID')
if (new Set(eventIds).size !== eventIds.length) throw new Error('Duplicate evidence event ID')
for (const claim of claims) for (const sourceId of claim.sourceIds) if (!sourceIds.has(sourceId)) throw new Error('Unknown claim source: ' + sourceId)

const diagrams = ['architecture.svg', 'visitor-flow.svg', 'evidence-drilldown.svg']
for (const file of diagrams) {
  const svg = fs.readFileSync(path.join(root, 'diagrams', file), 'utf8')
  if (!svg.startsWith('<svg') || svg.includes('<script') || svg.includes('javascript:')) throw new Error('Unsafe or invalid SVG: ' + file)
}
const result = { status: 'passed', sources: sources.length, requirements: requirements.length, tests: tests.length, claims: claims.length, events: log.length, svgDiagrams: diagrams.length }
console.log(JSON.stringify(result, null, 2))
