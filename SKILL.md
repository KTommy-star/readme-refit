---
name: readme-refit
description: |
  给已有的 GitHub 仓库做 README 装帧与翻新：在**基本不改动原文**的前提下重新排版、加目录/锚点、加自适应 SVG 插画（浅/深双主题）、收拢徽章、补无障碍与深色适配；没有 README 或需要重写时，也可只基于仓库事实写一份可信的新 README。核心是内容锁（原文/链接/代码/数字/图片不丢不改）、首屏与 Quickstart 优先、设计只做加分项；自带 80 种 README 视觉方向图鉴、手写 SVG 工艺、15 份模板与 5 个脚本（4 个 Python 标准库工具：仓库侦察、内容指纹/比对、README 评分、SVG 校验；加 1 个 shell 自测）。v1.0.1 明确：所有生成插画素材必须透明底——画布四角/边缘 alpha=0，不铺全画布不透明背景矩形（hero 也不例外），卡片/底板内缩留透明边。
  触发词：README 美化、README 翻新、README 装帧、已有 README、保留原文、不改文字、只做美化、README 重排、README 排版、README 插画、README 配图、README banner、README hero、双主题图、深色模式图、prefers-color-scheme、GitHub README 设计、README 模板、README 体检、README 打分、README refit、readme makeover、美化仓库主页、给仓库写 README、从仓库生成 README、README 插图、SVG 插画、README 目录、README 徽章、badge 整理、content lock、原文保留、change report。
description_en: |
  Refit and beautify an existing GitHub repository README without changing its copy: content-lock baseline and diff, structure and first-screen fixes, TOC/anchors, adaptive light/dark SVG hero and spot illustrations, badge consolidation, accessibility and dark-mode QA. Also writes a grounded new README from repository evidence when none exists. Includes an 80-direction README illustration atlas, GitHub Markdown cookbook, hand-built SVG craft guide, 15 templates, and 5 scripts (4 stdlib-only Python tools for repo scan, content inventory/diff, README scoring and SVG QA, plus 1 shell selftest). Design is strictly additive: content, Quickstart and trust come first. Since v1.0.1 every generated illustration asset must use a transparent canvas: alpha 0 at corners and edges, no full-canvas opaque background rect (hero included); cards and panels are inset with transparent margins.
---

# README Refit · 给已有 GitHub 仓库的 README 重新装帧（v1.0.1）

> **Keep the copy. Lift the page.**
> 文案是产品，设计只是装帧。这个 Skill 让已有仓库的 README 更好看、更好读、更适配深浅主题与手机——**同时原文、链接、代码、数字、截图一个不少、一个不改**。没有 README 时，才基于仓库事实写新的。

**什么时候用**：已有 README 想美化/排版/加插图/改成自适应深浅色/整理徽章/加目录；README 很长但装不下重点；想从零写一份不过度吹的 README；想给现有 README 体检打分但不改文件。
**什么时候不用**：要改写论文叙事/重做整站/搭项目主页 → 用 `survey-repo-builder`；要改代码功能；要伪造数据/徽章/截图；要美化论文原图（论文原图只做忠实导出）。

---

## 1. 三种模式（第一步先定）

| 模式 | 何时用 | 文字规则 | 产物 |
| --- | --- | --- | --- |
| **REFIT（默认）** | 已有 README，想美化/重排/加图 | **内容锁**：P0 呈现 + P1 增量；P2 文本修改必须先征得同意 | `README` 新版 + `assets/editorial/*`（可选）+ `docs/{readme-baseline.json, content-lock-report.md, change-report.md}` |
| **DRAFT** | 没有 README，或用户明确要求「按仓库写一份」 | 只写可证实事实；未知列问题/`Needs confirmation`，不编造 | `README.md` + `docs/repo-brief.md` + `illustration-brief.md`（若配图） |
| **AUDIT** | 只想看问题/分数，不改文件 | 只读 | `readme-audit.md`（评分 + FAIL/WARN + 优化顺序） |

**一句话判断**：说「美化/排版/加图/不改文字」→ REFIT；说「写一个 README」→ DRAFT；说「看看/打分」→ AUDIT。模糊时默认 REFIT，先审计再问。

---

## 2. 核心原则（按优先级排序）

1. **内容完整 > 可运行 > 可信 > 视觉。** 任何美化让安装更远、首屏更挤、原文缺失、深色不可读，直接回退。**设计是加分项，不是主菜。**
2. **REFIT 内容锁**：P0 呈现（包装/宽度/折叠不改字）、P1 增量（TOC、标题、alt、插图、真实徽章）可以做；P2（改/删/合并/重写句子、修 typo、更新命令/版本、删 emoji 标题）默认禁止，逐条征得同意并记录。没跑内容锁比对不算完成。
3. **原文优先于新图**：真实截图、终端输出、图表、代码块是仓库的证据，原样保留；自绘 SVG 只做编辑层（hero / 章节导语 / 页尾），不冒充 UI、不伪造终端、不替代真实截图。
4. **首屏契约**：前 20–35 行（桌面 1280×800、手机 390×844 首屏）必须看得到：1 个 H1、一句话（是什么 / 给谁 / 有何不同）、安装或 Quickstart 入口、1 个视觉锚点（真实截图/终端/代码块或 1 张克制 hero）。**不要把整屏插画插在标题与安装之间。**
5. **一个视觉方向，不是主题公园**：从 80 种方向里选 1 主 + 1 对比；1 张 hero（最多）+ 2–3 张 spot；颜色从仓库已有资产（logo/UI/终端）长出来；全部浅/深成对、**透明底**（所有生成素材，含 hero：画布四角/边缘 alpha=0，不铺全画布不透明背景矩形；卡片/底板内缩并留透明边，让 README 底色透出）、文字转轮廓、无外链。
6. **可验证**：`readme_inventory.py` 内容锁 0 缺失；`check_readme.py` 无 FAIL、分数不低于基线；`svg_check.py` 0 error；真实 GitHub 浅/深 + 390 宽实际渲染过；目录锚点点得动。
7. **报告透明**：交付必须说明「保留了什么（内容锁数字）、改了什么（P0/P1 列表）、需要你决定什么（P2 候选、未验证事实）」。

---

## 3. 标准工作流（REFIT）

| 步 | 做什么 | 命令 / 手册 | 产出 |
| --- | --- | --- | --- |
| 0 侦察 | 扫仓库结构、manifest、命令、已有文档/图；跑基线 README 评分 | `python3 scripts/repo_scan.py . --out docs/repo-brief.md`；`python3 scripts/check_readme.py README.md --type <type>` | `repo-brief.md`、诊断 3 条 |
| 1 内容锁 | **编辑前**保存内容基线 | `python3 scripts/readme_inventory.py README.md --json docs/readme-baseline.json` | `readme-baseline.json` |
| 2 处方 | 选布局处方（不改原文）；列出 P2 候选（先不改） | `references/refit-playbook.md`、`content-lock.md` | `refit-brief.md` |
| 3 装帧 | 按处方重排、加 TOC/标题/`<details>`、收拢徽章、补 alt、加真实徽章 | `references/github-markdown-cookbook.md` | `README` 草稿（如 `README.new.md`） |
| 4 视觉（可选） | 选 1 主 + 1 对比方向；写插画 brief；手写浅/深 SVG；放入 README | `references/illustration-atlas.md`、`svg-craft.md`、`templates/editorial/` | `assets/editorial/*` + `illustration-brief.md` |
| 5 验收 | 内容锁对比 + 评分 + SVG 检查 + 真实渲染（浅/深/390/锚点） | `readme_inventory.py --compare ...`；`check_readme.py`；`svg_check.py`；`visual-qa.md` | `content-lock-report.md` |
| 6 交付 | 汇总保留/改动/Additions/P2/待确认；写 change report；按需替换 README | `templates/change-report.template.md` | `change-report.md`（+ 新 `README.md`） |

**纯呈现版翻新**（不加 TOC/插图/文字）可加严：`readme_inventory.py NEW --compare baseline.json --fail-on-additions`。
**DRAFT** 走 `readme-authoring.md`：repo scan → 事实账本（A 已验证 / B 推断 / C 未知）→ 按 `readme-patterns.md` 选骨架 → 写 → `check_readme.py --min-score 75` → 冻结基线。
**AUDIT** 只跑 Step 0 的 scan/score + 人工 10 秒自检，输出建议，不改文件。

---

## 4. 脚本（5 个文件：4 个 Python 3.9+ 纯标准库工具 + 1 个 shell 自检）

| 脚本 | 作用 | 常用命令 |
| --- | --- | --- |
| `scripts/repo_scan.py` | 只读扫描仓库：语言、manifest（package.json / pyproject / Cargo / go.mod / Makefile / Docker…）、命令候选、已有文档/测试/CI/图片、README 结构；输出 Markdown brief | `python3 scripts/repo_scan.py . --out docs/repo-brief.md` |
| `scripts/readme_inventory.py` | 抽取 README 的七类内容（文本块、代码块、链接、图片、行内代码、数字、代码围栏）并生成 SHA 指纹；`--compare` 检查原文是否被丢/改；`--fail-on-additions` 严格模式；`--report` 出 Markdown 报告 | `python3 scripts/readme_inventory.py README.md --json docs/readme-baseline.json`；`python3 scripts/readme_inventory.py NEW.md --compare docs/readme-baseline.json --report docs/content-lock-report.md` |
| `scripts/check_readme.py` | 静态 README 评分（100 分，6 个维度：首屏 20 / Quickstart 20 / 结构 15 / 视觉 15 / 无障碍 15 / 可信维护 15）+ PASS/WARN/FAIL；支持 `--type library|cli|app|dataset|model|research|skill|generic`、`--min-score`、`--json` | `python3 scripts/check_readme.py README.md --type cli` |
| `scripts/svg_check.py` | SVG 静态 QA：XML、0 活字/字体属性、无外链/脚本、id 唯一、viewBox/title、体积预算、浅/深配对、**透明底门禁**（全画布不透明背景矩形 = error，含 hero） | `python3 scripts/svg_check.py assets/editorial` |
| `scripts/selftest.sh` | 临时 fixture 跑通：扫描 + 内容锁正/反例 + 评分 + SVG 检查 → `SELFTEST OK` | `bash scripts/selftest.sh` |

脚本只读、确定性、不联网；支持在仓库根或任意目录调用（`readme_inventory.py` 定位 README 相对资源）。

---

## 5. 九份手册（references/）

| 手册 | 解决什么 |
| --- | --- |
| `refit-playbook.md` | **核心流程**：REFIT 七步、结构处方表（不改原文的 10 种翻新）、8 种常见 README 路径、REFIT 反模式 |
| `content-lock.md` | 原文保留协议：P0/P1/P2 定义、七类受保护内容、基线/比对/报告读法、P1 增量守则、P2 审批、边界情形 |
| `readme-authoring.md` | DRAFT 模式：仓库侦察、事实账本 A/B/C、一句话定位、通用骨架、Quickstart/示例/截图/徽章/许可规则、缺信息时最多 5 问 |
| `copy-voice.md` | 文案口吻：六条基线、段落模板、双语、无障碍文案、P2 微编辑清单、禁用词、自检 |
| `readme-patterns.md` | 13 种仓库类型（库/SDK、CLI、框架、自托管 App、数据集、模型、Benchmark、研究代码、模板、插件、游戏/创意、合集、个人项目）的首屏/必备章节/视觉方向；通用章节配方；长度节奏 |
| `github-markdown-cookbook.md` | GitHub 沙箱能力边界、`<picture>` 双主题、图片宽度/居中、锚点与 `user-content-` 坑、徽章、`<details>`、表格/代码/公式/Mermaid、渲染坑、验证命令、无障碍 |
| `illustration-atlas.md` | **80 种 README 视觉方向**（10 族 × 8）+ 选型矩阵 + 5 个 art direction 示例 + 3 套配色起点 + 来源；帮你选「1 主 + 1 对比」 |
| `svg-craft.md` | 手写 README SVG 工程：资产类型/画布/预算、token 与深浅配方、`<picture>`、字体转轮廓（0 活字）、生成器结构、构图法、30–60 分钟配方、反模式 |
| `visual-qa.md` | 验收：两把尺子（内容锁门禁 + 评分）、评分模型、真实渲染验收、内容/资产清单、10 秒人工自检、失败信号、交付报告要点 |

---

## 6. 模板（15 份，templates/）

- **README 骨架（5）**：`README.library.md`、`README.cli.md`、`README.app.md`、`README.dataset-model.md`、`README.research-tool.md`（DRAFT 起手；占位符替换后删掉注释）。
- **工作文档（3）**：`refit-brief.template.md`（翻新前 brief + 内容锁计划）、`illustration-brief.template.md`（视觉方向/资产/alt/guardrails）、`change-report.template.md`（交付报告）。
- **编辑层套件（6）**：`editorial/editorial-tokens.template.json`（Refit Fox 起始 token）、`editorial/adaptive-picture.template.html`（hero/spot/真实截图/双主题真实截图 4 段片段）、`editorial/svg-hero.template.svg` + `-dark`、`editorial/svg-spot.template.svg` + `-dark`（可直接改造的透明底浅/深 starter，Refit Fox 已内置）。
- **CI（1）**：`workflows/readme-checks.yml`（PR 跑内容锁/评分/SVG 检查）。

---

## 7. 任务路由

| 用户说 | 模式 | 先读 | 动作 |
| --- | --- | --- | --- |
| 「美化这个 README，文字基本别动」 | REFIT | `refit-playbook.md` + `content-lock.md` | 先跑 repo_scan + 存 baseline，再按处方重排；加图可选 |
| 「给这个仓库写个 README」 | DRAFT | `readme-authoring.md` + `readme-patterns.md` | scan → 事实账本 → 骨架写作 → 评分 → 冻结基线 |
| 「给它加点好看的图 / banner / 深色版」 | REFIT + 视觉 | `illustration-atlas.md` + `svg-craft.md` | 1 主 + 1 对比、最多 1 hero + 3 spots；浅深成对；不伪造 UI |
| 「README 太长/太乱/徽章太多/没目录」 | REFIT | `refit-playbook.md` 处方表 | TOC、`<details>`、徽章收成一行（一个不删）、原文全留 |
| 「只看不改 / 打几分」 | AUDIT | `visual-qa.md` | `repo_scan` + `check_readme`（+ 旧版无 baseline 时先只读审计），出建议 |
| 「改个错别字/更新过期命令」 | P2 | `copy-voice.md` §5 | 先列批准清单；同意后改并记入 Approved edits |
| 「加深色适配 / 修图片在暗色下看不清」 | REFIT | `github-markdown-cookbook.md` §2 | 新编辑 SVG 做成对；真实截图不改色（有真实暗色截图才配对） |
| 「接入 CI 防止以后把 README 改坏」 | 自动化 | `workflows/readme-checks.yml` | 提交 baseline JSON + workflow，按项目调整 `--type` / `--min-score` |

---

## 8. 反模式（看到就停）

- 把「美化」做成改写：删句子、改 tagline、改数字/版本/命令、压缩长段、重写标题——却声称「原文没动」。
- 首屏被 1 张以上大图占满；安装/Quickstart 被挤到第二屏以后；连续 3 屏全是插画/装饰。
- 插画占 60% 篇幅，核心内容变配角；为了给插画腾位置删/折叠安装、用法、License。
- 伪造终端输出、假产品截图、假徽章（coverage/downloads/评分）、与仓库不符的 UI/功能/数字。
- 用 AI 重画/替换真实截图；把原图调色、裁掉关键信息当「美化」。
- 在 README 正文塞 `<style>`/`<script>`/内联 `<svg>`；靠外链字体/`currentColor`；只做浅色或深色图直接消失。
- 徽章从 12 个「整理」成 4 个（删了原文内容）；把长表格/代码块改写成 bullet。
- 只跑 Markdown 预览不测真实 GitHub；不测 390px；锚点在 GitHub 上点不动。
- 没有 baseline、没有 change report、不列 P2/未确认事实就宣布完成。

---

## 9. 交付自检（门禁）

1. `git status`：只改了预期文件；`README` 或 `README.new.md` + 可选 `assets/editorial/*` + `docs/{readme-baseline.json, content-lock-report.md, change-report.md}`。
2. **内容锁**：`readme_inventory.py NEW --compare docs/readme-baseline.json` → `MISSING/ALTERED = 0`；Additions 逐条有解释；所有 P2 有批准记录。
3. **评分**：`check_readme.py` 无 FAIL；分数 ≥ 编辑前（REFIT）或 ≥75（DRAFT）；`QUICKSTART_POS`、`FIRST_VISUAL`、`LOCAL_LINKS/ASSETS`、`ALT`、`FENCES` 通过。
4. **SVG**：`svg_check.py assets/editorial` 0 error；0 活字/字体属性/外链；浅/深成对、同画布、**所有生成素材透明底（含 hero；0 个全画布不透明背景矩形，四角/边缘 alpha=0）**、预算内。
5. **真实渲染**：`gh api /markdown` 检查 `<picture>`/锚点；本地 GitHub 浅/深 880 宽 + 真 390 宽无溢出；若公开仓库，真实页面浅/深切换 `currentSrc` 且图片全部 `naturalWidth>0`，目录锚点可点。
6. **10 秒人工自检**（`visual-qa.md` §5）：删掉所有新插画，README 是否仍完整好读？是才合格。
7. **交付**：`change-report.md` 写清「保留了什么 / P0 / P1 / P2 / 待确认」；不把「没改原文」停留在口头。

---

## 10. 文件地图

```text
readme-refit/
├── SKILL.md                    本文件：模式、原则、流程、路由、反模式、自检
├── README.md                   展示页（原文保留 → 装帧 → 验证）
├── references/                 9 份手册：refit-playbook / content-lock / readme-authoring / copy-voice /
│                               readme-patterns / github-markdown-cookbook / illustration-atlas /
│                               svg-craft / visual-qa
├── scripts/                    5 个文件：repo_scan.py · readme_inventory.py · check_readme.py ·
│                               svg_check.py · selftest.sh
├── templates/                  15 份：5 README 骨架 · 3 brief/report · 6 editorial 套件 · 1 workflow
└── assets/                     README 的 5 组浅/深自适应 SVG + assets/src/ 生成器 + assets/README.md
```

**与 `survey-repo-builder` 的分工**：那边从论文稿件建 companion repo + 项目主页 + 数据层 + 匿名合规 + 宣发；这里只专注**已有仓库 README 的写作 / 保留原文的翻新 / 插图装帧 / 体检**。不要混用模式或强行加项目站。

**素材与许可**：字体 Fraunces / Inter / JetBrains Mono（SIL OFL，仅转轮廓，字体文件不入库）；插画为本仓库原创 SVG；引用第三方资产须登记来源与许可。
