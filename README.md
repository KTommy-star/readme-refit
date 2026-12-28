<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner.svg" alt="README Refit — a README refit skill, v1.0.1: 9 reference manuals, 80 README art directions, 5 stdlib scripts, with the Refit Fox bookbinder" width="100%">
  </picture>
</div>

<p align="center">
  <a href="https://ktommy-star.github.io/readme-refit/"><img alt="project website: ktommy-star.github.io/readme-refit" src="https://img.shields.io/badge/website-readme--refit-2F7A63?style=flat-square&amp;labelColor=343B4F"></a>
  <img alt="version 1.0.1" src="https://img.shields.io/badge/version-1.0.1-2F7A63?style=flat-square&amp;labelColor=343B4F">
  <img alt="license MIT + CC BY 4.0" src="https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY%204.0-17343C?style=flat-square&amp;labelColor=343B4F">
  <img alt="format SKILL.md + 9 references" src="https://img.shields.io/badge/format-SKILL.md%20%2B%209%20references-B05D3B?style=flat-square&amp;labelColor=343B4F">
  <img alt="scripts 5, stdlib only" src="https://img.shields.io/badge/scripts-5%2C%20stdlib%20only-7A8E92?style=flat-square&amp;labelColor=343B4F">
  <img alt="selftest SELFTEST OK" src="https://img.shields.io/badge/selftest-SELFTEST%20OK-2F7A63?style=flat-square&amp;labelColor=343B4F">
</p>

<p align="center">
  <b>给已有 GitHub 仓库的 README 重新装帧：原文不动，页面提起来。</b><br>
  <sub>Keep the copy. Lift the page. A README authoring &amp; refit skill for existing GitHub repositories.</sub>
</p>

<p align="center">
  <a href="https://ktommy-star.github.io/readme-refit/"><b>项目主页</b></a> · <a href="#the-atelier--这是什么">工&nbsp;坊</a> · <a href="#the-method--原文不动页面升级">方&nbsp;法</a> · <a href="#the-atlas--80-种视觉方向">图&nbsp;鉴</a> · <a href="#start-here--安装与使用">安装与使用</a> · <a href="#the-toolkit--里面有什么">工具箱</a> · <a href="#editions--版本记录">版&nbsp;本</a> · <a href="#contributing-and-feedback--贡献与反馈">贡&nbsp;献</a>
</p>

---

**[在浏览器中在线装帧 →](https://ktommy-star.github.io/readme-refit/tool/)**　粘贴或选择 Markdown，检查原文、生成目录和双主题插画，下载完整文件包。文件由当前设备处理，无需登录。

## The Atelier · 这是什么

`readme-refit` 是一个装在本地 Agent 里的独立 Skill：**针对已有的 GitHub 仓库，重写或翻新 README**。最常用的是 **REFIT** 模式——原文、链接、代码、数字、截图一个不少、一个不改，只重新排版、加目录、补 alt、加浅/深自适应 SVG 插画与少量真实徽章；没有 README 时，用 **DRAFT** 模式只基于仓库事实写一份可信的新 README；只想看问题就用 **AUDIT**。

**一句话立场：文案是产品，设计只是装帧。** 好看是加分项，不是主菜——任何让安装更远、首屏更挤、事实更模糊的「美化」都会被打回。

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/refit-dark.svg">
    <img src="assets/refit.svg" alt="装帧工坊插画：左边 BEFORE 页面有六行原文，右边 AFTER 页面保留完全相同的六行原文，但有了主视觉、徽章和卡片；中间的小狐狸装帧师在装订台前挥手，珊瑚色丝带把两页连起来" width="100%">
  </picture>
</div>

| 模式 | 什么时候用 | 文字规则 | 主产物 |
| --- | --- | --- | --- |
| **REFIT**（默认） | 已有 README，想美化 / 排版 / 加插图 / 整理徽章 / 深色适配 | **内容锁**：只做 P0 呈现 + P1 增量；P2 文本修改先征得同意 | 新 README + 可选 `assets/editorial/*` + 内容锁与变更报告 |
| **DRAFT** | 没有 README，或用户明确要求「按仓库写一份」 | 只写仓库可证实的事实；未知进 `Needs confirmation`，不编造 | `README.md` + `repo-brief.md` |
| **AUDIT** | 只想看问题 / 打分，不改文件 | 只读 | 评分 + FAIL/WARN + 优化顺序 |

**适合**：任何已有 GitHub 仓库（库 / CLI / 应用 / 数据集 / 模型 / 研究工具 / 模板 / 游戏 / 个人项目）的 README 写作、保留原文的翻新、插图装帧与体检。<br>**不适合**：从论文稿件搭整套 companion repo + 项目主页 + 数据层 + 宣发（用 `survey-repo-builder`）；改代码功能；伪造数据、徽章或截图。

---

## The Method · 原文不动，页面升级

五个工位，一条从「现状」到「交付」的流水线。插画里的编号 `01`–`05` 与下表一一对应。

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/pipeline-dark.svg">
    <img src="assets/pipeline.svg" alt="五站流水线插画：01 放大镜扫描仓库清单、02 给基线文档上锁、03 重排卡片结构、04 浏览器卡片与色卡画笔、05 核对清单与通过印章，由珊瑚色缝线串联" width="100%">
  </picture>
</div>

| 工位 | 对应脚本 / 手册 | 这一站做什么 |
| :--: | --- | --- |
| `01` 侦察 | `repo_scan.py`、`readme-patterns.md` | 只读扫描仓库结构、manifest、命令候选、测试 / CI / License；给现有 README 打分并写 3 条诊断。 |
| `02` 锁原文 | `readme_inventory.py --json baseline.json`、`content-lock.md` | **动工前**给原文做内容指纹：文本块、代码、链接、图片、行内代码、数字全部登记；之后任何缺失/改写都会被比对拦下。 |
| `03` 调结构 | `refit-playbook.md`、`github-markdown-cookbook.md` | 只做不改字的处方：加目录、拆长文进 `<details>`、把安装提前、徽章收成一行（一枚不删）、补 alt、修正锚点。 |
| `04` 加装帧 | `illustration-atlas.md`、`svg-craft.md`、`templates/editorial/` | 从 80 种方向里选 1 主 + 1 对比；最多 1 张 hero + 2–3 张 spot；**所有生成素材透明底（含 hero：画布四角 alpha=0、不铺全画布背景矩形，卡片内缩留透明边）**；浅/深成对、文字转轮廓、0 外链。插画不挡安装，不伪造界面。 |
| `05` 验收 | `readme_inventory.py --compare`、`check_readme.py`、`svg_check.py`、`visual-qa.md` | 内容锁 `MISSING = 0`；评分不低于基线；SVG 0 error；真实 GitHub 浅/深 + 390px + 锚点全过；出 `change-report.md`。 |

三条硬规则，优先级从高到低：

- **原文保留是门禁**：REFIT 里改写一个句子、删一个链接、动一个命令或数字，都会被 `readme_inventory.py` 判 FAIL；想改先走 P2 批准并逐条记录。原文没有 H1、没有 alt 这类「缺什么」可以 **P1 增量**补，但已有文字不动。
- **首屏先服务读者**：H1 + 一句话 + 安装/Quickstart 入口在首屏可见；插画只能放在这之后。装帧让 `QUICKSTART_POS` 变差，就删图。
- **证据是原图，不是插画**：真实截图、终端输出、图表原样保留并补 alt；编辑插画必须标明 non-evidence，不画假 UI / 假日志 / 假数字。

---

## The Atlas · 80 种视觉方向

视觉方向是一张菜单，不是固定皮肤。`references/illustration-atlas.md` 按 **10 族 × 8 种** 收录了 80 种适合 README 的装帧方向：编辑与字体、印刷与颜料、线条与角色、数字产品、复古与互联网、工艺与文化、数据与系统、实验与动感、README 原生做法、品牌与发布。

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/atlas-dark.svg">
    <img src="assets/atlas.svg" alt="六张挂签式风格卡：衬线 Aa、终端提示符、蓝图线稿、孔版叠色、像素爱心、植物图鉴，小狐狸装帧师拿着色卡指向它们" width="100%">
  </picture>
</div>

- **10 族**：Editorial & Typographic（8）· Print & Pigment（8）· Line & Character（8）· Digital Product（8）· Retro & Internet（8）· Craft & Culture（8）· Data & Systems（8）· Experimental & Motion（8）· README-Native Patterns（8）· Brand & Campaign（8）。
- **怎么选**：从仓库已有 logo / 截图 / 终端主题取色 → 按 `readme-patterns.md` 的仓库类型挑 3 个主候选 → 选 **1 个主方向 + 1 个对比方向** → 写 `illustration-brief.md`。每个方向都带「配方 / 参照气质 / 最适合 / 边界」和 5 个一句话 art direction 示例。
- **Refit Fox 只是本仓库自己的案例**：本 README 的装帧使用原创角色 Refit Fox（围裙、眼镜、书签带），它属于图鉴里的 C03 / I08 做法，也是 `templates/editorial/` 的起始素材；**不是**所有仓库的默认画风。工具库可以走极简终端、后端服务可以走蓝图、数据集可以走数据营养标签——甚至 **0 张插画** 也可能是最优解。

---

## Start Here · 安装与使用

```bash
# WorkBuddy（或任何读取 ~/.workbuddy/skills/ 的 Agent）
git clone https://github.com/KTommy-star/readme-refit.git ~/.workbuddy/skills/readme-refit

# 其他支持 SKILL.md 的 Agent：放进它的 skills 目录即可
# 自检（纯标准库，Python 3.9+）
bash ~/.workbuddy/skills/readme-refit/scripts/selftest.sh   # → SELFTEST OK
```

### 对已有 README 做「保留原文」的翻新

```bash
# 0. 侦察 + 评分 + 存档内容基线（编辑前必做）
python3 scripts/repo_scan.py . --out docs/repo-brief.md
python3 scripts/check_readme.py README.md --type cli
python3 scripts/readme_inventory.py README.md --json docs/readme-baseline.json

# 1. 按 refit-playbook 的处方装帧（先做 P0/P1；P2 先列清单等确认）
#    可选：按 illustration-atlas 选 1 主 + 1 对比方向，做浅/深 SVG

# 2. 三道验收
python3 scripts/readme_inventory.py README.new.md --compare docs/readme-baseline.json \
  --report docs/content-lock-report.md
python3 scripts/check_readme.py README.new.md --type cli
python3 scripts/svg_check.py assets/editorial
```

### 直接用自然语言触发

```text
用 readme-refit 美化这个仓库的 README：原文、链接、代码和数字一个都不要改，只重排、加目录和插图。
这个 README 太长了，把它整理成先安装、再用法、长参考折叠；文字别动，徽章收成一行但一个都别删。
给这个没有 README 的仓库写一份：先扫仓库，命令和事实要能对上，不确定的列问题给我，别编。
看看这个 README 有什么问题，打个分，先别改文件。
按 illustration-atlas 给这个 CLI 选一个终端卡 hero 和两张章节插图，浅深两版都要，别挡住安装。
检查我改完的 README：用内容锁和评分脚本对比基线，深色和手机都看一眼，出 change report。
```

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/closing-dark.svg">
    <img src="assets/closing.svg" alt="小狐狸装帧师向完成装帧的 README 浏览器卡片挥手，卡片上有书签带与通过印章" width="100%">
  </picture>
</div>

---

## The Toolkit · 里面有什么

**9 份手册 · 80 种 README 视觉方向 · 4 个 Python 标准库脚本 + 1 个 shell 自检 · 15 份模板**。手册讲清规则与配方，脚本把「原文有没有被改」变成可验证门禁，模板给可以直接改造的起点——插画永远是可选的加分项。

### `references/` · 9 份手册

| 手册 | 解决什么 |
| --- | --- |
| `refit-playbook.md` | REFIT 七步、不改原文的结构处方表、8 种常见 README 翻新路径、反模式 |
| `content-lock.md` | P0/P1/P2 改动分级、七类受保护内容、基线/比对/报告读法、P1 增量守则、P2 审批 |
| `readme-authoring.md` | DRAFT：仓库侦察、事实账本 A/B/C、一句话定位、通用骨架、命令/截图/徽章/许可规则 |
| `copy-voice.md` | 语气与文案：句式模板、双语、无障碍文案、获批 P2 微编辑清单、禁用词 |
| `readme-patterns.md` | 13 种仓库类型的首屏/必备章节/视觉方向；通用章节配方；长度节奏 |
| `github-markdown-cookbook.md` | GitHub 沙箱能力、`<picture>` 双主题、锚点 `user-content-` 坑、表格/代码/Details、渲染校验 |
| `illustration-atlas.md` | **80 种 README 视觉方向**：10 族 × 8、选型矩阵、5 个示例、3 套配色、边界与来源 |
| `svg-craft.md` | 手写 README SVG：资产/画布/预算、深浅 token、字体转轮廓、生成器结构、构图法与反模式 |
| `visual-qa.md` | 两把尺子、100 分评分模型、真实渲染验收、10 秒人工自检、失败信号 |

### `scripts/` · 5 个文件（4 个 Python 3.9+ 纯标准库脚本 + 1 个 shell 自检）

| 脚本 | 做什么 |
| --- | --- |
| `repo_scan.py` | 只读扫描仓库，输出 `repo-brief.md` / JSON：语言、manifest、命令、文档、测试/CI、图片、README 结构 |
| `readme_inventory.py` | README 内容指纹（文本块/代码/链接/图片/行内代码/数字）；`--compare` 内容锁；`--fail-on-additions` 严格模式；`--report` 变更报告 |
| `check_readme.py` | 100 分静态评分（首屏 20 / Quickstart 20 / 结构 15 / 视觉 15 / 无障碍 15 / 可信维护 15）+ PASS/WARN/FAIL；`--type`、`--min-score`、`--json` |
| `svg_check.py` | SVG 校验：XML、0 活字/字体属性、无外链/脚本、id 唯一、viewBox/title、预算、浅深配对、**透明底门禁**（全画布不透明背景矩形 = error，含 hero） |
| `selftest.sh` | 临时 fixture 跑通侦察 + 内容锁正反例 + 评分 + SVG 检查 → `SELFTEST OK` |

### `templates/` · 15 份起手模板

- **README 骨架（5）**：`README.library.md`、`README.cli.md`、`README.app.md`、`README.dataset-model.md`、`README.research-tool.md`
- **工作文档（3）**：`refit-brief.template.md`、`illustration-brief.template.md`、`change-report.template.md`
- **编辑层套件（6）**：`editorial/editorial-tokens.template.json`、`editorial/adaptive-picture.template.html`、`editorial/svg-hero.template.svg`（+ `-dark`）、`editorial/svg-spot.template.svg`（+ `-dark`）
- **CI（1）**：`workflows/readme-checks.yml`（PR 自动跑内容锁 / 评分 / SVG 检查）

`assets/` 里还有本 README 的 5 组浅/深自适应插画、生成脚本与[插画说明](assets/README.md)：手写 SVG 几何、透明画布、文字转轮廓，0 外链、0 字体依赖；`templates/editorial/` 的两个起始模板也由同一生成器产出。

---

## Editions · 版本记录

| 版本 | 新增 |
| --- | --- |
| v1.0.1 | 生成素材透明底规范：所有自绘 SVG（含 hero）必须透明画布、禁止全画布不透明背景矩形，卡片/底板内缩留透明边；`svg_check.py` 将全画布背景升级为 error 并加 selftest 反例；`svg-craft` / `visual-qa` / 图鉴与 README 同步 |
| v1.0 | 首个独立版本：REFIT / DRAFT / AUDIT 三模式；内容锁脚本（原文基线 + 前后比对 + 严格模式）；80 种 README 视觉方向图鉴；9 份手册；5 个标准库脚本；15 份模板（5 骨架 / 3 brief-report / 6 editorial / 1 CI）；Refit Fox 自适应插画 5 组 10 个 SVG + 2 组 starter。方法血统来自 `survey-repo-builder v2.9` 的编辑系统与证据保护实践，并针对「已有仓库 README」重新设计。 |

---

## License · 许可

- **代码与脚本**：MIT（见 [LICENSE](LICENSE)）
- **文档文本与原创插画**：CC BY 4.0（引用或改编请注明出处；范围与第三方说明见 [NOTICE.md](NOTICE.md)）
- **字体**：Fraunces / Inter / JetBrains Mono，SIL OFL 1.1；仅用于生成轮廓，字体文件不入库

## Contributing and feedback · 贡献与反馈

- **欢迎提 Issue**：发现内容锁误判、评分漏项、脚本 bug、文档写错，或想补一种新的 README 视觉方向、提出改进建议，直接到 [Issues](https://github.com/KTommy-star/readme-refit/issues) 开一条即可——写清现象、复现步骤（或截图）与期望，不用讲究格式。有想法直接说，维护者会评估和实现。
- **引用（Citation）**：在论文、报告、文章或其他项目中引用本 Skill，请注明项目名 `readme-refit`、作者 `KTommy-star`、年份 `2026` 与仓库链接 [github.com/KTommy-star/readme-refit](https://github.com/KTommy-star/readme-refit)。正式条目可直接使用：

  > KTommy-star. (2026). readme-refit: a README refit skill for existing GitHub repositories (v1.0.1) [Computer software]. https://github.com/KTommy-star/readme-refit
- **许可与再分发**：代码与脚本按 **MIT** 使用（见 [LICENSE](LICENSE)），再分发时保留版权与许可声明；文档文本与原创插画（含 Refit Fox，**Tomphie 品牌标志/签名除外、保留所有权利**）按 **CC BY 4.0** 许可，转载、改编或二次分发请保留署名 `readme-refit · KTommy-star` 并附仓库链接；字体（Fraunces / Inter / JetBrains Mono）为 SIL OFL 1.1，仅用于生成轮廓。

## 说明

- **与 `survey-repo-builder` 的分工**：`survey-repo-builder` 面向「从论文稿件建仓库 + 项目主页 + 数据层 + 匿名合规 + 宣发」；`readme-refit` 只面向**已有 GitHub 仓库的 README**（写、翻新、装帧、体检）。两者可以接力：先用 `survey-repo-builder` 建站，再用 `readme-refit` 单独精修仓库 README。
- **原则不妥协**：任何仓库、任何视觉方向，首屏可用性与原文完整永远优先；**没有插画的 README 也可以是满分的 README**。本 README 里的狐狸工坊只是 Refit Fox 案例——你的项目可以从 80 种方向里选完全不同的气质。

---

<div align="center">
  <a href="https://github.com/KTommy-star" title="Tomphie · KTommy-star">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/tomphie-dark.png">
      <source media="(prefers-color-scheme: light)" srcset="assets/tomphie.png">
      <img src="assets/tomphie.png" alt="Tomphie — Refit Fox 工坊风格签名 logo，旁边是戴圆眼镜、穿鼠尾草围裙的 Refit Fox 装帧师" width="300">
    </picture>
  </a>
  <br>
  <sub>设计与维护 · <a href="https://github.com/KTommy-star">Tomphie（KTommy-star）</a></sub>
</div>
