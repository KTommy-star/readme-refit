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

test('keeps a hand-written contents list, flags unmatched preview anchors and ignores fenced examples', async () => {
  const options = { depth: 3, art: 'none' }
  for (const heading of ['Table of content', 'Table of contents', '📎 目录']) {
    const input = '# Demo\n\n## ' + heading + '\n\n- [Topic](#topic)\n- [Old](#gone)\n\n## Topic\n'
    const res = await refit(input, options)
    assert.equal(res.output, input)
    assert.equal(res.tocCount, 0)
    assert.match(res.issues.join(''), /#gone/)
  }
  assert.equal((await refit('# Demo\n\n~~~\n## Contents\n~~~\n## Topic\n', options)).tocCount, 1)
})

test('preview heading lookup ignores badges while keeping the original link intact', async () => {
  const input = '## Contents\n\n- [Topic](#topic--)\n\n## Topic [![badge](img.png)](url)\n'
  const result = await refit(input, { depth: 2, art: 'none' })
  assert.match(result.preview, /data-heading="Topic"/)
  assert.equal(result.output, input)
})
