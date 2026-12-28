import { MarkdownIt, Slugger } from './vendor/markdown.js'
import { artNames } from './art.js'

const md = new MarkdownIt({ html: true, linkify: false, typographer: false, maxNesting: 36 })
const esc = md.utils.escapeHtml
const start = '<!-- readme-refit:begin -->'
const end = '<!-- readme-refit:end -->'
const file = 'assets/editorial/refit-hero'
const textOf = (tokens) =>
  tokens
    .filter((t) => !['html_inline', 'image'].includes(t.type))
    .map((t) => t.content)
    .join('')
const decode = (str) => {
  try {
    return decodeURIComponent(str)
  } catch {
    return str
  }
}

// A preview may refer to a generated local illustration but never fetch a URL from user input.
md.renderer.rules.html_block = md.renderer.rules.html_inline = (tokens, i, options, env) => {
  const html = tokens[i].content
  if (env.picture && html.trim() === env.picture) return '<img src="' + env.image + '" alt="新增的装帧插画">'
  if (html.trim().startsWith('<!--')) return ''
  if (/^\s*<(?:img|picture|svg)\b/i.test(html)) return '<span class="placeholder">原图 · 已保留</span>'
  return esc(html.replace(/<[^>]+>/g, '')).trim()
}
md.renderer.rules.image = (tokens, i) =>
  '<span class="placeholder">图片 · ' + esc(tokens[i].content || '无替代文字') + '</span>'
md.renderer.rules.link_open = (tokens, i) => {
  const href = tokens[i].attrGet('href') || ''
  return href.startsWith('#') ? '<a href="#refit-' + esc(href.slice(1)) + '">' : '<a class="offsite">'
}

function scan(text) {
  const slugger = new Slugger()
  const tokens = md.parse(text, {})
  const headings = [],
    code = [],
    links = [],
    images = [],
    inline = [],
    blocks = [],
    numbers = [],
    fences = []
  let openFence = false
  function htmlInfo(str) {
    for (const tag of str.matchAll(/<(a|img|source)\s+[^>]*>/gi)) {
      const attr = (name) =>
        tag[0].match(new RegExp('\\b' + name + '\\s*=\\s*["\\x27]([^"\\x27]+)["\\x27]', 'i'))?.[1] || ''
      if (tag[1].toLowerCase() === 'a') {
        if (attr('href')) links.push(attr('href'))
      } else
        images.push({
          src: attr('src') || attr('srcset'),
          alt: attr('alt'),
          source: tag[1].toLowerCase() === 'source',
        })
    }
  }
  const lines = text.split(/\r\n|\r|\n/)
  for (const [i, t] of tokens.entries()) {
    if (t.type === 'heading_open') {
      const label = textOf(tokens[i + 1].children).trim()
      const id = slugger.slug(label)
      t.attrSet('id', 'refit-' + id)
      t.attrSet('data-heading', label)
      if (t.level === 0) headings.push({ label, level: +t.tag[1], id, line: t.map[0], end: t.map[1] })
    }
    if (t.type === 'fence' || t.type === 'code_block') {
      code.push({ text: t.content, lang: t.info.trim() })
      if (t.type === 'fence') {
        fences.push(t.markup)
        const last = lines[t.map[1] - 1]?.trim() || ''
        if (t.map[1] === t.map[0] + 1 || !last.startsWith(t.markup)) openFence = true
      }
    }
    if (t.type === 'html_block') htmlInfo(t.content)
    if (t.type === 'inline') {
      blocks.push(t.content)
      for (const child of t.children) {
        if (child.type === 'code_inline') inline.push(child.content)
        if (child.type === 'image') images.push({ src: child.attrGet('src'), alt: child.content })
        if (child.type === 'link_open') links.push(child.attrGet('href'))
        if (child.type === 'html_inline') htmlInfo(child.content)
        if (child.type === 'text') numbers.push(...(child.content.match(/-?\d+(?:[.,]\d+)*%?/g) || []))
      }
    }
  }
  const stats = {
    blocks: blocks.length,
    code: code.length,
    links: links.length,
    images: images.length,
    inline: inline.length,
    numbers: numbers.length,
    fences: fences.length,
  }
  return { tokens, headings, code, links, images, lines, stats, openFence, text }
}

function audit(s) {
  const { text, headings, code, links, images, lines } = s
  const has = (re) => headings.some((h) => re.test(h.label))
  const lead = lines.slice(0, 35).join('\n')
  const install = /安装|入门|快速|上手|install|quick\s*start|getting started|setup/i
  const ids = new Set(headings.map((h) => h.id))
  for (const m of text.matchAll(/<(?:a|h[1-6])\b[^>]*(?:id|name)=["']([^"']+)["']/gi)) ids.add(m[1])
  const bad = links.filter((l) => l?.startsWith('#') && l.length > 1 && !ids.has(decode(l.slice(1))))
  const media = images.filter((im) => !im.source)
  const checks = [
    [
      '首屏信息',
      20,
      [
        [headings.filter((h) => h.level === 1).length === 1, '保留一个一级标题'],
        [
          lead.split('\n').some((l) => !l.match(/^\s*[#<|!]/) && l.trim().length >= 16),
          '开头用一句话说明项目用途',
        ],
        [
          headings.some((h) => install.test(h.label) && h.line < Math.max(90, lines.length / 2)),
          '将快速开始提前',
        ],
        [/<img|<picture|!\[/i.test(lead), '为首屏补充有意义的图示'],
      ],
    ],
    [
      '快速开始',
      20,
      [
        [has(install), '补充安装或快速开始段落'],
        [code.length, '给出实际运行命令'],
        [code.length && code.every((c) => c.lang), '为示例标注代码语言'],
        [has(/示例|用法|使用|demo|example|usage/i), '展示使用示例'],
      ],
    ],
    [
      '结构与导航',
      15,
      [
        [headings.filter((h) => h.level === 2).length >= 3, '按任务拆分二级标题'],
        [links.some((l) => l?.startsWith('#')) || has(/目录|contents/i), '增加章节跳转'],
        [headings.every((h, i) => !i || h.level <= headings[i - 1].level + 1), '修正跳级标题'],
        [!bad.length, '检查失效锚点 ' + bad.slice(0, 3).join('、')],
        [new Set(headings.map((h) => h.label)).size === headings.length, '为重复标题补充上下文'],
      ],
    ],
    [
      '媒体与视觉',
      15,
      [
        [media.length, '提供真实截图或插画'],
        [media.every((m) => m.src), '修复缺少资源地址的图片'],
        [images.filter((m) => /shields\.io|badgen\.net/.test(m.src)).length <= 8, '精简徽章'],
      ],
    ],
    [
      '可访问性与格式',
      15,
      [
        [media.every((m) => m.alt?.trim()), '为图片补充替代文字'],
        [
          [...text.matchAll(/<picture\b[^>]*>([\s\S]*?)<\/picture>/gi)].every((m) => /<img\b/i.test(m[1])),
          '为 picture 添加 img 回退',
        ],
        [!s.openFence, '检查未闭合的代码围栏'],
      ],
    ],
    [
      '可信与维护',
      15,
      [
        [/licen[sc]e|许可|授权协议/i.test(text), '标明许可协议'],
        [has(/贡献|引用|contribut|citation|cite/i), '注明贡献或引用方式'],
        [/测试|复现|\b(test|pytest|vitest|CI|benchmark)\b/i.test(text), '说明如何验证'],
        [!/\b(todo|tbd|fixme|lorem ipsum)\b/i.test(text), '核对待办占位符'],
      ],
    ],
  ]
  const rows = checks.map(([label, max, tests]) => {
    const warnings = tests.filter((t) => !t[0]).map((t) => t[1])
    return { label, max, points: Math.round(max * (1 - warnings.length / tests.length)), warnings }
  })
  return { rows, score: rows.reduce((sum, r) => sum + r.points, 0) }
}

async function digest(str) {
  const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(str))
  return Array.from(new Uint8Array(hash), (n) => n.toString(16).padStart(2, '0')).join('')
}

export async function refit(input, { depth, art }) {
  const before = scan(input)
  const newline = input.match(/\r\n|\n|\r/)?.[0] || '\n'
  const existing = before.tokens.some((t) => t.type === 'html_block' && t.content.includes(start))
  const headings = before.headings.filter((h) => h.level > 1 && h.level <= depth && h.label && h.id)
  const manual =
    !existing &&
    before.headings.some(
      (h) =>
        /^(?:table of contents?|contents|目录|目錄)$/i.test(
          h.label.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, ''),
        ) && before.links.some((link) => link?.startsWith('#')),
    )
  const toc = manual
    ? []
    : headings.map(
        (h) =>
          '  '.repeat(h.level - 2) +
          '- [' +
          h.label.replace(/([\\[\]<>*_~\x60])/g, '\\$1') +
          '](#' +
          encodeURIComponent(h.id) +
          ')',
      )
  const useArt = !existing && artNames[art] && !input.includes(file + '.svg')
  const picture = useArt
    ? [
        '<picture>',
        '  <source media="(prefers-color-scheme: dark)" srcset="' + file + '-dark.svg">',
        '  <img src="' + file + '.svg" alt="' + artNames[art] + '" width="100%">',
        '</picture>',
      ].join('\n')
    : ''
  const insert = []
  if (picture) insert.push(picture)
  if (!existing && toc.length) insert.push('**目录**\n\n' + toc.join('\n'))
  // Use the first top-level section boundary, never a heading-like line inside a fenced block.
  const firstTitle = before.headings.find((h) => h.level === 1)
  let line =
    before.headings.find((h) => h.level > 1 && h.line >= (firstTitle?.end || 0))?.line ?? firstTitle?.end
  if (line == null && /^---\s*$/.test(before.lines[0])) {
    const end = before.lines.findIndex((s, i) => i > 0 && /^(?:---|\.\.\.)\s*$/.test(s))
    if (end > 0) line = end + 1
  }
  const offsets = [0]
  for (const m of input.matchAll(/\r\n|\r|\n/g)) offsets.push(m.index + m[0].length)
  const at = line == null ? (input.startsWith('\ufeff') ? 1 : 0) : (offsets[line] ?? input.length)
  const addition = insert.length
    ? ('\n\n' + start + '\n\n' + insert.join('\n\n') + '\n\n' + end + '\n\n').replace(/\n/g, newline)
    : ''
  const output = input.slice(0, at) + addition + input.slice(at)
  const restored = output.slice(0, at) + output.slice(at + addition.length)
  const after = addition ? scan(output) : before
  const original = await digest(input)
  const lock = {
    schema: 'readme-refit/browser-v1',
    original,
    output: await digest(output),
    restored: await digest(restored),
    offsetUTF16: at,
    insertedUTF16: addition.length,
    stats: before.stats,
  }
  const issues = []
  const keptContents = manual && depth
  const targets = new Set(after.headings.map((h) => h.id))
  const missing = new Set(
    after.links.filter((url) => url?.startsWith('#') && url.length > 1 && !targets.has(decode(url.slice(1)))),
  )
  if (missing.size)
    issues.push(
      '预览中有 ' +
        missing.size +
        ' 个锚点未匹配到章节，请核对 ' +
        [...missing]
          .slice(0, 3)
          .map((url) => url.slice(0, 60))
          .join('、') +
        '。',
    )
  if (existing) issues.push('已检测到装帧区块，保留现状。请使用原始文件重新设置。')
  if (!existing && !manual && depth && !headings.length) issues.push('没有匹配的二、三级标题，未添加目录。')
  if (!existing && art !== 'none' && !useArt) issues.push('原文已引用同名插画，未覆盖。')
  if (before.openFence) issues.push('原文有未闭合代码围栏，请检查。')
  const safePreview = md.renderer.render(after.tokens, md.options, { picture, image: 'refit-local-art' })
  return {
    output,
    preview: safePreview,
    lock,
    matched: input === restored && lock.restored === original,
    before: audit(before),
    after: audit(after),
    useArt: !!useArt,
    tocCount: existing ? 0 : toc.length,
    issues,
    keptContents: Boolean(keptContents),
  }
}
