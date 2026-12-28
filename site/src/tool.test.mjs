import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { refit } from '../tool/refit.js'
test('retains CRLF, ignores fenced code, deduplicates slugs and does not decorate twice', async () => {
  const input = [
    '# Demo',
    '## Overview',
    '~~~md',
    '## Hidden',
    '~~~',
    '## Overview',
    '<script>alert(0)</script>',
    '',
  ].join('\r\n')
  const options = { depth: 3, art: 'none' }
  const { matched, lock, output, tocCount, preview } = await refit(input, options)
  assert.equal(matched, true)
  assert.equal(tocCount, 2)
  assert.match(output, /#overview-1/)
  assert(!preview.includes('<script>'))
  assert.equal(output.slice(0, lock.offsetUTF16) + output.slice(lock.offsetUTF16 + lock.insertedUTF16), input)
  assert.equal((await refit(output, options)).output, output)
})
test('project links to a local tool without loading a vendor bundle on entry', () => {
  const html = (path) => readFileSync(new URL(path, import.meta.url), 'utf8')
  assert.match(html('../index.html'), /href="tool\/"/)
  const tool = html('../tool/index.html')
  assert.match(tool, /type="module" src="app.js"/)
  assert.doesNotMatch(tool, /<script[^>]+src="(?:https?:|vendor\/)/)
})
