# GitHub Markdown Cookbook · 沙箱里能做什么、会踩什么坑

> GitHub 的 README 是「GFM + 白名单 HTML」的沙箱：**没有自定义 CSS、没有 JS、没有内联 `<style>`**。
> 把它当排版系统而不是网页来做；下面每条都在真实仓库/真实 GitHub 渲染里验证过。

---

## 1. 能力边界（先知道什么不行）

| 能做 | 不能做 |
| --- | --- |
| GFM：标题、列表、表格、任务列表、脚注、代码块、引用、`<details>`、`<picture>`、`<kbd>`、`<sub>/<sup>`、`<br>`、`<hr>` | `<style>`、`style="..."`、`class` 依赖、`<script>`、`<iframe>`、`<form>`、`<input>`（在 README 正文通常被剥掉/转义） |
| `<div align="center">`、`<p align="center">`、`<img width="100%">`、`<a>`、`<figure>`?（figure 基本可用但不要依赖样式） | 自定义字体/颜色/圆角/阴影/CSS 动画（README 正文） |
| 图片：PNG/JPG/WebP/GIF/SVG（相对路径；`width`/`height` 属性）；`<picture>` 按配色换图 | 外链字体加载、`currentColor` 继承（外链 SVG 拿不到页面 CSS 变量） |
| 代码块语法高亮（语言提示）、Mermaid 围栏（` ```mermaid `） | 在 Markdown 表格里放复杂块（列表/代码块/多段落）——拆成列表或独立小节 |
| 数学：`$...$`（行内）、`$$...$$`（块级），部分复杂宏/环境不保证 | 用 `<sub>/<sup>` 手搓公式或多行对齐公式 |
| GitHub 特有：`> [!NOTE]` / `[!TIP]` / `[!IMPORTANT]` / `[!WARNING]` / `[!CAUTION]` 提示块、任务列表 `- [x]` | 用这些 alert 塞长段正文（只有标题行+短段更好看） |
| 相对链接：`docs/guide.md`、`#anchor`、`./assets/x.svg` | 绝对本机路径、`file://`、指向 master 以外不存在的分支路径 |

---

## 2. 响应式与深浅主题（核心配方）

### 2.1 `<picture>` 双主题图

```html
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/hero-dark.svg">
    <img src="assets/editorial/hero.svg" alt="…" width="100%">
  </picture>
</p>
```

- `<source>` 必须在 `<img>` 前；`media` 用 `(prefers-color-scheme: dark)`；**所有路径用相对路径**（`assets/...`），不要用 `/assets/...`（在仓库非根 README 会失效）。
- 两版必须**同画布尺寸**（建议 1200 宽，高一致），否则切换时布局跳。
- **主题跟随的细微差别**：GitHub 在 `auto` 主题下页面 UI 与 `<picture>` 一起切换（本地真实 GitHub 实测）；但读者若手动把 GitHub 固定为浅色/深色，图片仍可能跟浏览器/系统配色走。因此**两版都要独立成立**：深色版不能只在深色页可读，浅色版也不能靠白边。
- 旧写法 `#gh-dark-mode-only` / `#gh-light-mode-only` 已弃用，不要用。
- 外链 SVG 无法读取页面 CSS/`currentColor`：颜色要在 SVG 内写死（两版各一份）。

### 2.2 图片宽度与居中

```html
<!-- 全宽 hero / 大图 -->
<img src="assets/editorial/hero.svg" alt="…" width="100%">

<!-- 小 logo（固定宽度，不拉满） -->
<img src="assets/logo.svg" alt="Project logo" width="96" height="96">

<!-- 居中块 -->
<div align="center">
  <img src="assets/figures/demo.svg" alt="…" width="100%">
</div>
```

- Markdown 原生 `![alt](src)` 无法可靠设显示宽度；需要比例控制时用 HTML `<img width="…">`。
- **不要**两个 `width` 冲突（外层 div 无宽，img 100% 即可）。
- 图片写 `width/height` 属性有助于减少布局位移（CLS），尤其是 raster 截图。

---

## 3. 锚点与目录（最容易踩的坑）

- GitHub 自动给标题生成锚点：小写、去标点、空格→`-`、保留 Unicode（中文）、重复标题末尾追加 `-1`、`-2`。
  - `## The Atelier · 这是什么` → `#the-atelier--这是什么`（点号删除，两侧空格变两个 `-`）。
- **自定义锚点会被改写**：`<a name="install" id="install"></a>` 经 GitHub 清洗后变成 `id="user-content-install"`；所以目录链接要写 `href="#user-content-install"`，不是 `#install`。
  - 优先用 Markdown 自动锚点（直观、无需维护）；必须自定义时用 `user-content-` 前缀并实际点击验证。
- 链接到其他文件：`[guide](docs/guide.md#section)`；锚点同规则。
- 页面内跳转用 `<a href="#…">` 或 Markdown 链接；不要用 `javascript:`。
- 验证：`gh api -X POST /markdown -f text=@README.md -f mode=gfm -f context=OWNER/REPO > /tmp/rendered.html` 看实际 DOM 的 id/href；再用浏览器点击锚点。

---

## 4. 徽章（shields.io 等）

```html
<p align="center">
  <a href="https://github.com/OWNER/REPO/actions/workflows/ci.yml"><img alt="CI status" src="https://img.shields.io/github/actions/workflow/status/OWNER/REPO/ci.yml?style=flat-square&amp;labelColor=343B4F&amp;color=2F7A63"></a>
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-2F7A63?style=flat-square&amp;labelColor=343B4F">
</p>
```

- **3–6 枚一行足够**；每个必须有 `alt`；`&` 在 HTML 属性里写 `&amp;`；统一 `style=flat-square`（或 `for-the-badge` 只用一组）与 `labelColor`。
- 静态徽章只写事实（license 类型、支持平台、版本）；动态徽章需真实仓库路径与权限；**不要**编造 downloads、coverage、评分、赞助徽章。
- 徽章也是链接：能点进 CI、release、LICENSE 才有用；不能点的装饰性徽章（纯 color hex）尽量少。
- **REFIT**：原有徽章一枚不删；收成一行时保持每一枚的链接与 alt；原本没 alt 的补 alt 属于 P1 增量。

---

## 5. `<details>` 折叠与内容层级

```markdown
<details>
<summary>Table of contents</summary>

- [Install](#install)
- [Usage](#usage)

</details>
```

- `<details>` 与内部 Markdown 之间**留空行**，否则内部 Markdown 可能不被渲染；`<summary>` 内写短句，不要放图。
- 可以折叠：长 changelog、完整配置表、附录、很长的示例输出、旧版迁移说明。
- **不要**折叠：安装/Quickstart、一句话定位/简介、License、安全警告、核心 API 第一条示例。首屏永远默认展开。
- `<details open>` 默认展开；不要用折叠「隐藏」不利信息。

---

## 6. 表格、代码块、提示块

- **表格**：第二行是 `| --- | :--: | --: |` 对齐行；单元格里用 `\|` 转义管道；表头建议 short（首列 2 个汉字在窄列里可能被挤换行，必要时用 `#` 或加宽）。单元格里尽量纯文本/代码，不放多段/列表。
- **代码块**：围栏必须闭合；声明语言（bash/python/json/tsx/yaml…）；一个块只放一个可复制路径；不要用「$」混在可复制命令里（除非明确是终端 transcript，且在 `bash`/`console` 里单独放）。
- **行内代码**：命令、参数、路径、字段名用反引号；长文件名/URL 不要放行内代码导致横向滚动。
- **甘特/流程**：Mermaid 围栏可直接渲染（`flowchart LR` / `sequenceDiagram`）；图表不宜承担唯一信息，始终配文字说明；复杂图用自绘 SVG/PNG 并给可读 alt。
- **数学**：`$E=mc^2$` 行内、`$$...$$` 块级；表格内 `$...$` 如包含 `|` 要避开或改到表外；公式后加一句白话解释。
- **Alerts**：`> [!NOTE]` 后接一行短句；一个 README ≤2 个，不要变成五彩横幅。

---

## 7. 常见渲染坑

| 坑 | 现象 | 解法 |
| --- | --- | --- |
| 自定义锚点 | 点目录不动 | 用 Markdown 自动锚点，或 `href="#user-content-<name>"` |
| 行尾 `<br>` + 换行 | 出现两个空行（多一个 `<br>`） | 把两行写在同一个源行：`第一行<br>第二行`，或只留一个真换行 |
| HTML 块后紧跟 Markdown | 标题/列表被当原始文本 | HTML 块与 Markdown 之间留空行；只用 `<div>` 包纯 HTML 子块 |
| `<picture>` 缺 fallback | 不匹配 media 时空白 | 永远保留 `<img>` 默认源与 alt |
| 相对路径 `/assets/...` | 在子目录或某些视图失效 | 统一写 `assets/...`（相对 README 文件） |
| 大面积内联 SVG | 显示成代码/被转义 | README 正文不要直接嵌入 `<svg>` 标签；写成 `.svg` 文件后用 `<img>`/`<picture>` 引用 |
| 图太大 | 首屏慢、GitHub 压缩模糊 | hero 1200 宽、≤180 KB；spot ≤60 KB；截图 WebP ≤300 KB；保留原图链接 |
| 表格太宽 | 手机横向溢出/挤成竖排 | 列压到 ≤5–6 列；长表移 `<details>` 或换列表；列头短 |
| 外链字体/脚本 | GitHub 剥掉或加载失败 | SVG 内文字转轮廓；不用外链字体 CSS/JS |
| 重复标题 | 锚点 `-1` 后缀，目录链错 | 标题名唯一；改标题后重跑目录链接检查 |
| Badge 的 `&` | 校验/颜色参数被截断 | HTML 属性写 `&amp;`；Markdown 图片 URL 写 `&` 即可（`?a=1&b=2` 原样） |

---

## 8. 渲染验证配方

```bash
# 1) 用 GitHub 自己的 Markdown 管线渲染（返回清洗后的 HTML，验证 <picture>、表格、锚点、相对链接）
gh api -X POST /markdown -f mode=gfm -f context=OWNER/REPO -F text=@README.md > /tmp/rendered.html

# 2) 检查关键结构
grep -o '<picture[^>]*>' /tmp/rendered.html | head
grep -o 'id="user-content-[^"]*"' /tmp/rendered.html | head
grep -o 'src="assets/[^"]*"' /tmp/rendered.html | head

# 3) 真实页面（公开仓库）：浏览器打开，切系统浅/深色各看一次；390px 视口看一次；
#    确认每张图 naturalWidth>0、currentSrc 在深色下切到 -dark.svg、锚点可点击。
```

- 本地无真实 GitHub 环境时：下载 `github-markdown-light.css`/`dark.css` 生成预览页截图（1280 浅/深 + 真 390px），但**最终交付前仍要真实 GitHub 看一次**（主题跟随、camo 图片、清洗规则只有真实站点最准）。
- 不要用 `--window-size=390` 的桌面 headless 当手机截图：用设备仿真或 iframe 壳确保布局视口真的是 390px。

---

## 9. 无障碍清单

- [ ] 正好一个 H1；标题层级不跳级（H1→H2→H3）
- [ ] 每张内容图有具体 alt；纯装饰图 `alt=""`；徽章有 alt
- [ ] 链接文字自解释（不用 `click here` / 裸 URL 当唯一文本）
- [ ] 颜色不是唯一语义（深浅主题、色盲友好）
- [ ] 正文字号/对比由 GitHub 主题保证；你自己画的图里不要放 <14px 的说明字（外链图在 880 栏宽下会缩到 0.7×）
- [ ] 不用动图闪烁/自动播放视频替代关键说明；需要时给静态图/文字版
- [ ] 代码/命令在 390px 下不撑破页面（长命令让代码块滚动，不要塞进表格）
