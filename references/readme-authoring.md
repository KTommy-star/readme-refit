# README Authoring · 从仓库写一份可信的 README（DRAFT 模式）

> 适用：仓库没有 README、README 只剩 TODO，或用户明确要求「按仓库写一份新的」。
> 原则：**只写仓库能证明的事；不能证明的，列问题，不编。**

---

## 1. 先侦察，再写字

```bash
python3 scripts/repo_scan.py . --out docs/repo-brief.md
# 读 scan 输出，再人工打开关键文件：manifest、入口文件、examples/、tests/、docs/、CI、LICENSE、CITATION
```

**事实账本（写前必填，可放 `docs/readme-facts.md`）**

| 等级 | 定义 | 例子 | 能不能写进 README |
| --- | --- | --- | --- |
| **A · 已验证** | 仓库文件/命令直接证明，且你实际跑过或看到输出 | `pyproject.toml` 有 `[project.scripts] foo = ...`；`foo --help` 输出正常 | 直接写 |
| **B · 可推断** | 文件强烈暗示但未运行/未确认 | `package.json` 有 `dev` 脚本但没有 Node 版本；Dockerfile 暴露 8080 | ⚠️ 写前核对；不确定就放「Needs confirmation」 |
| **C · 未知** | 仓库里没线索 | 为什么做这个项目、支持哪些平台、性能数字、路线图 | 不写；列成问题（最多 5 个，优先问能影响首屏的） |

**扫码输出里已经给的东西**：名称/描述/版本/脚本/依赖/入口、安装/测试候选命令、目录、CI、LICENSE/CITATION、README 结构、图片数量。
**必须亲自核对的**：安装/快速开始命令能否真正跑通（在干净环境或至少 `--help`/`--version`）；端口/URL；Node/Python/Go 版本；示例输入输出是否真实；截图是否来自当前版本。

---

## 2. 读者与定位（先写一句，再写全文）

README 的第一使命：让**目标读者**在最短时间内知道「这是什么、给我什么、怎么开始、能不能信」。

- **一句话定位公式**：`<项目名> is a <类别/形态> for <谁> that <核心动作/结果>.`  
  中文：`<项目名> 是一个面向 <谁> 的 <工具/库/应用>，用来 <核心动作/结果>。`
  - 例：`dep-check is a CLI that flags unused dependencies in package.json before CI.`
  - 例：`capytrace records keyboard-level telemetry for HCI studies and exports anonymised session logs.`
  - 避免：`A revolutionary, seamless, AI-powered platform that transforms your workflow.`（无对象、无动作、无证据）
- **读者三问**决定首屏顺序：我来这干什么（安装/使用/集成/看结果/引用/贡献）？哪条路径最短？出错找谁？
- 首屏（约 390–600px / 前 20–35 行）：H1 + 一句话 + 徽章/主链接 + 主视觉或最短示例 + 安装/Quickstart 入口。**不放大段愿景、发展史、个人感谢。**

---

## 3. 通用骨架（按需删减，不为填空而写）

```markdown
# Project Name
> One sentence: what it is + who it is for.   ← 可并入 H1 下方副标题或 badge 下一行

[badges: build / version / license / docs — only real, 2–5 枚一行]

![hero or screenshot with meaningful alt](assets/...)

## Why / Features        ← 3–6 条：动词开头 + 结果 + 证据（链接/数字/截图）
## Quickstart           ← 最短可运行路径：前置条件 → 安装 → 一条命令 → 预期输出
## Usage / Examples     ← 1 个主示例 + 1–2 个变化；真实代码/输出
## Configuration / API  ← 表格/代码块；长内容移 docs 并链接
## Architecture / How it works ← 小图/短段；编辑层插图可放这里做导览
## Evaluation / Results ← 仅当有真实数据/测试/benchmark；没有就不写
## Limitations / Notes  ← 限制、已知问题、平台要求（可信度来源）
## Contributing / Citation / License
```

**按仓库类型的必备节**见 `readme-patterns.md`；**口吻**见 `copy-voice.md`。

---

## 4. 写每一节的可操作规则

### 4.1 Quickstart（最重要的一节）

- 顺序：**前置条件 → 安装 → 验证 → 第一件事 → 预期输出**。
- 命令要可复制：一个代码块一条路径；不混合 `$` 提示符与 shell 变量；注释用 `#` 单独行。
- 安装方式按生态首选：`npm i pkg` / `pip install pkg` / `cargo install pkg` / `go install ...` / `docker run ...`；仓库没有发布到 registry 时明说「from source」并给 clone + 构建命令。
- 有外部服务/密钥时写清环境变量名与获取位置；**绝不放真实密钥**；若需配置，给 `.env.example` 已存在的变量名。
- 「预期输出」用真实输出（可截短，不编造）；没有输出就给可观察结果（页面 URL、生成的文件、状态码）。
- 能用 Docker 一键跑就放最前；若需要 GPU/特殊系统，在命令前显眼写。

### 4.2 示例与代码

- 先给**一个完整可运行例子**，再给变体；每块代码前一行说明「这会做什么」。
- 示例代码来自真实 API/测试/`--help`；无法验证时标注「未在本机验证」并放进待确认。
- 长输出只留关键 5–10 行，注明 `...`；不伪造 benchmark 或日志。

### 4.3 截图与媒体

- 真实截图/录屏优先：首屏 1 张可说明「它长什么样」；功能点配图 ≤3 张。
- 截图三原则：**当前版本**、**无敏感信息/真实密钥**、**有 alt 与一句「看图要点」**。
- 文件预算：单图尽量 WebP ≤300 KB；GIF ≤4 MB；长视频放链接。无截图时用编辑插画（见 `illustration-atlas.md`），但**不要画假 UI 假装截图**。

### 4.4 徽章（badge）只放真实事实

- 2–5 枚足够：build/CI（若有 workflow）、最新版本/release（若有 registry）、license（有 LICENSE）、docs/website（有链接）。
- 不放：coverage 没有报告、downloads 没人统计、评分/赞助/空洞标签；不放「made with ❤️」刷屏。
- 一行排，统一 `style=flat-square` 与 `labelColor`；每枚写 `alt`。

### 4.5 许可、引用、贡献

- 有 `LICENSE`：在末尾写许可名并链接 `LICENSE`；有多个许可/第三方素材分开写。
- 有 `CITATION.cff` 或论文：加 `## Citation`，给 BibTeX/链接；没有就不要编。
- 贡献：默认 **Issue-only**——欢迎开 Issue 说明现象、复现步骤与期望；除非维护者明确接受代码贡献，否则只给 Issue 入口，不放 PR 流程或空的 `CONTRIBUTING.md` 链接。
- 引用：写清推荐引用格式（项目名 / 作者 / 年份 / 仓库链接，或论文 BibTeX）；代码与文档/插画的许可分开写，并说明转载、改编时的署名要求。
- 安全/行为准则：有 `SECURITY.md` / `CODE_OF_CONDUCT.md` 就链接，不重复全文。

---

## 5. 缺信息时：问最多 5 个问题

只在**影响首屏/命令正确性**时问，其余用明确占位不强装完成：

1. 一句话定位 + 目标读者？
2. 支持的系统/运行时最低版本？
3. 首选安装方式与最短可运行示例？
4. 是否有可用截图/demo/基准数据？
5. 许可与引用方式？

无法得到的答案：写入 `docs/repo-brief.md` 的 `Needs confirmation`，**不要用猜测句写进 README**；不要留下 `TODO/TBD/lorem ipsum` 在交付正文里（确实要等用户确认的短内容，交付时说明由用户替换，或先不写该节）。

---

## 6. 写完后的门禁

```bash
python3 scripts/check_readme.py README.md --type <type> --min-score 75
python3 scripts/readme_inventory.py README.md --json docs/readme-baseline.json   # 冻结为后续基线
python3 scripts/svg_check.py assets templates/editorial   # 若有 SVG 视觉
```

再按 `visual-qa.md` 做真实渲染检查（浅/深/390）与人工 10 秒自检。**内容第一：如果装饰让 check_readme 的 Quickstart 位置或首屏可读性变差，删装饰。**
