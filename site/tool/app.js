import { $, notify, fileInput, download } from './ui.js'
import { makeArt } from './art.js'

const example = [
  '# Field Notes',
  '',
  '把散落在文件夹里的 Markdown 笔记整理成可搜索的本地索引。这里是一份用来试排的示例。',
  '',
  '## 快速开始',
  '',
  '在示例项目目录中生成索引。',
  '',
  '~~~sh',
  'python index.py notes/ --output index.json',
  '~~~',
  '',
  '## 使用示例',
  '',
  '用 \x60--tag\x60 筛选笔记，或传入多个目录。',
  '',
  '### 标签检索',
  '',
  '~~~sh',
  'python index.py notes/ --tag paper',
  '~~~',
  '',
  '## 输出格式',
  '',
  '每条记录保留标题、相对路径与更新时间。日期使用 ISO 8601 格式。',
  '',
  '## 贡献',
  '',
  '提交改动前用 \x60python -m unittest\x60 运行测试。',
  '',
  '## 许可',
  '',
  '[MIT License](LICENSE)',
  '',
].join('\n')
const actionIds = ['copy', 'pack', 'md', 'report']
const metrics = {
  blocks: '文本块',
  code: '代码块',
  links: '链接',
  images: '图片',
  inline: '行内代码',
  numbers: '数字',
  fences: '围栏组',
}
const worker = new Worker(new URL('./worker.js', import.meta.url), { type: 'module' })
let seq = 0,
  timer,
  raw = '',
  result = null,
  art = '',
  view = 'preview',
  dark = matchMedia('(prefers-color-scheme: dark)').matches

function setReady(ready) {
  for (const id of actionIds) $(id).disabled = !ready
}
function setSource(value) {
  raw = value
  $('original').value = value
  schedule(true)
}
function schedule(now = false) {
  clearTimeout(timer)
  seq++
  result = null
  setReady(false)
  $('lock').textContent = ''
  $('pack').textContent = '下载完整 ZIP ↓'
  const input = raw
  const size = new TextEncoder().encode(input).length
  $('count').textContent = (size / 1024).toFixed(1) + ' KB · ' + input.split(/\r\n|\r|\n/).length + ' 行'
  if (!input.trim() || size > 1024 ** 2) {
    $('preview').replaceChildren()
    $('markdown').value = ''
    $('audit').replaceChildren()
    $('metrics').replaceChildren()
    $('changes').textContent = ''
    $('summary').textContent = input.trim() ? '文件超过 1 MB，请分段处理。' : '请先粘贴或打开 README。'
    return
  }
  art = $('art').value
  $('summary').textContent = '正在核对内容…'
  timer = setTimeout(
    () => worker.postMessage({ seq, input, options: { art, depth: +$('depth').value } }),
    now ? 0 : 200,
  )
}

function paint() {
  $('preview').classList.toggle('dark', dark)
  $('variant').textContent = dark ? '浅色预览' : '深色预览'
  if (!result) return
  const template = document.createElement('template')
  template.innerHTML = result.preview
  const illustration = template.content.querySelector('img')
  if (illustration)
    illustration.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(makeArt(art, dark))
  $('preview').replaceChildren(template.content)
}
function output() {
  const { matched, output, issues, lock, before, after, tocCount, useArt } = result
  $('lock').textContent = matched ? '原文逐字节一致 ✓' : '核对未通过'
  $('metrics').innerHTML = Object.entries(metrics)
    .map(([key, title]) => '<div><small>' + title + '</small><b>' + lock.stats[key] + '</b></div>')
    .join('')
  $('changes').textContent = [
    '移除本次新增区块后比对 SHA-256。',
    '新增 ' + tocCount + ' 条目录链接' + (useArt ? '和一组双主题插画。' : '。'),
    ...(result.keptContents ? ['已保留原有目录，未重复添加。'] : []),
    ...issues,
  ].join(' ')
  $('changes').classList.toggle('warn', !!issues.length)
  $('summary').textContent =
    issues[0] ||
    (result.keptContents
      ? '已保留原有目录，未重复添加。'
      : useArt
        ? '插画随 ZIP 下载。'
        : '原有资源路径保持不变。')
  $('markdown').value = output
  paint()
  $('audit').innerHTML =
    '<h3>结构体检 · 浏览器版</h3><p><strong>' +
    before.score +
    ' → ' +
    after.score +
    '</strong> / 100</p><p class="hint">左侧为原文，右侧为装帧后。按六个维度的静态检查通过比例计分。未联网验证资源，也未运行命令。</p>'
  for (const [i, item] of after.rows.entries()) {
    const row = document.createElement('div')
    row.innerHTML =
      '<div class="between"><b>' +
      item.label +
      '</b><span class="mono">' +
      before.rows[i].points +
      ' → ' +
      item.points +
      ' / ' +
      item.max +
      '</span></div><meter min="0" max="' +
      item.max +
      '" value="' +
      item.points +
      '"></meter>'
    const note = document.createElement('p')
    note.className = 'hint'
    note.textContent = item.warnings.join(' · ') || '该项静态检查通过。'
    row.append(note)
    $('audit').append(row)
  }
  setReady(matched)
}
function report() {
  return [
    '# README 结构体检',
    '',
    '浏览器版按单个文件的六类静态规则计分。未检查外部网址、仓库文件或命令执行结果。',
    '',
    '原文 ' + result.before.score + ' / 100，装帧后 ' + result.after.score + ' / 100。',
    '',
    ...result.after.rows.flatMap((r) => [
      '## ' + r.label + '（' + r.points + '/' + r.max + '）',
      '',
      ...(r.warnings.length ? r.warnings.map((s) => '- ' + s.replace(/[<>]/g, '')) : ['该项静态检查通过。']),
      '',
    ]),
    '## 原文保留核对',
    '',
    $('changes').textContent,
    '',
    '原始 SHA-256　' + result.lock.original,
    '',
    '还原 SHA-256　' + result.lock.restored,
    '',
  ].join('\n')
}
worker.onmessage = ({ data }) => {
  if (data.seq !== seq) return
  $('pack').textContent = '下载完整 ZIP ↓'
  if (data.error) {
    $('summary').textContent = '处理失败，请检查文件后重试。'
    if (result) setReady(true)
    return
  }
  if (data.stream) {
    download('readme-refit.zip', data.stream, 'application/zip')
    setReady(true)
    return
  }
  result = data.result
  output()
}
worker.onerror = () => {
  $('summary').textContent = '无法加载排版模块，请检查网络并刷新。'
}
$('preview').onclick = (e) => {
  const a = e.target.closest('a[href^="#"]')
  if (!a) return
  e.preventDefault()
  let id
  try {
    id = decodeURIComponent(a.getAttribute('href').slice(1))
  } catch {
    return
  }
  let section = $(id)
  const frame = $('preview')
  if (!section || !frame.contains(section)) {
    const label = a.textContent.trim().toLowerCase()
    const matches = [...frame.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(
      (h) => h.textContent.trim().toLowerCase() === label,
    )
    if (!label || matches.length !== 1) return notify('预览中未找到此锚点。')
    section = matches[0]
    notify('原锚点未匹配，预览已按标题定位。请核对原文链接。')
  }
  frame.scrollTop += section.getBoundingClientRect().top - frame.getBoundingClientRect().top - 12
}
$('views').onclick = (e) => {
  const next = e.target.dataset.view
  if (!next) return
  view = next
  for (const button of $('views').children) {
    const show = button.dataset.view === view
    button.setAttribute('aria-pressed', show)
    $(button.dataset.view).hidden = !show
  }
  $('variant').hidden = view !== 'preview'
  $('report').hidden = view !== 'audit'
  $('md').hidden = $('copy').hidden = view === 'audit'
}
$('variant').onclick = () => {
  dark = !dark
  paint()
}
$('original').oninput = () => {
  raw = $('original').value
  schedule()
}
$('depth').onchange = $('art').onchange = () => schedule(true)
$('example').onclick = () => setSource(example)
$('clear').onclick = () => {
  setSource('')
  $('original').focus()
}
fileInput(
  'file',
  async (file) => {
    if (file.size > 1024 ** 2) throw Error('README 超过 1 MB，请分段处理。')
    let text
    try {
      text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(await file.arrayBuffer())
    } catch {
      throw Error('请选择 UTF-8 编码的 Markdown。')
    }
    if (text.includes('\0')) throw Error('请选择 Markdown 文本文件。')
    setSource(text)
  },
  'source',
)
$('copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(result.output)
    notify('已复制装帧后的 Markdown。')
  } catch {
    $('views').querySelector('[data-view=markdown]').click()
    $('markdown').select()
    notify('已选中源码，请手动复制。')
  }
}
$('md').onclick = () => {
  download('README.md', result.output, 'text/markdown;charset=utf-8')
  if (result.useArt) notify('需要插画文件时，请下载完整 ZIP。')
}
$('report').onclick = () => download('readme-audit.md', report())
$('pack').onclick = () => {
  setReady(false)
  $('pack').textContent = '正在打包…'
  const pack = {
    'README.md': result.output,
    'docs/README.original.md': raw,
    'docs/content-lock.json': JSON.stringify(result.lock, null, 2) + '\n',
    'docs/readme-audit.md': report(),
  }
  if (result.useArt)
    for (const mode of [false, true])
      pack['assets/editorial/refit-hero' + (mode ? '-dark' : '') + '.svg'] = makeArt(art, mode)
  worker.postMessage({ seq, pack })
}
setSource(example)
