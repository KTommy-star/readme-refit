# README Patterns · 按仓库类型选结构

> 同一个 README 骨架不能套所有仓库。先认类型，再决定首屏放什么、哪些节必须有、什么图合适。
> 用 `check_readme.py README.md --type <type>` 按类型加分/提醒。

---

## 1. 十三种仓库类型速查

| 类型 | 读者最想先知道 | 首屏必备 | 必备章节 | 可省 / 别做 | 适合的视觉方向（atlas） |
| --- | --- | --- | --- | --- | --- |
| **Library / SDK** | 能解决什么、怎么装、接口长什么样 | 一句话 + 安装命令 + 最小 import/调用 + 支持语言版本 + docs 链接 | Install · Quickstart · Usage/API 示例 · Compatibility · License | 不必写商业模式；别用大图挡 import；不要只放 wiki 链接 | I01 + A01/J02；代码块为主，1 张 hero 足够 |
| **CLI 工具** | 装完第一条命令是什么、输出长什么样 | 一句话 + 安装 + 一条命令 + 终端输出/短 GIF + 支持 OS | Install · Usage（最常见 3 条命令）· Options/Config · Exit codes · License | 不需要 API 参考；不要把 flag 全塞首屏 | E01 Terminal Card / I03 / I01；终端卡比插画更像证据 |
| **Framework / 平台** | 心智模型、最小可跑应用、与库的区别 | 一句话 + 安装 + 5 行最小示例 + 架构/概念图 + 文档/教程入口 | Quickstart · Concepts · Examples · Integrations · Migration · License | 别在 README 写完整手册；概念别超过 3 个 | G01 架构图 / D03 Bento + G03 流程图 |
| **Self-hosted App** | 我能部署吗、要什么、长什么样 | 一句话 + 一张真实界面截图 + 一键部署/Docker 命令 + 依赖 | Screenshots · Quickstart（Docker/Compose）· Configuration（env 表）· Backup/Upgrade · Security · License | 不要只给源码编译；别用假 UI 图；别藏 env 依赖 | F11 档案/Museum 或 D03；用真实截图做 hero |
| **Dataset** | 有什么数据、多大、许可、怎么下/加载 | 一句话 + 规模/语言/领域 + 许可 + 下载/加载代码 + 数据样例 | Overview · Data format/schema · Collection/annotation · Splits/statistics · License/Ethics · Citation · Limitations | 不要只写论文链接；不要堆未定义统计 | G14 数据营养标签 / G07 统计图 / I11 索引 |
| **ML Model / Weights** | 能做什么、基座/输入输出、怎么用、评测与限制 | 一句话 + 模型大小/模态 + 加载示例或 Hugging Face 链接 + 评测摘要 + 限制 | Model details · Usage · Training data · Evaluation · Limitations/Bias · License · Citation | 不写「超越 SOTA」无口径；不隐藏失败场景；别用生成图冒充样例 | I04 System Card / I09 Model Card / G04 科学渲染（仅概念） |
| **Benchmark / Leaderboard** | 测什么、怎么评、怎么提交、当前榜单 | 一句话 + 指标/数据规模 + 榜单入口 + 提交方式 | Leaderboard · Task/Construction · Metrics · Submission · License · Citation | 不要截一张图当唯一榜单；规则/日期/版本要可见 | A14 榜单优先（survey-repo-builder 用法）+ I09；G10 矩阵 |
| **Research Toolkit / Paper Code** | 对应哪篇论文、怎么复现、环境多难 | 一句话 + 论文链接 + 复现三步 + 环境/数据/权重位置 | Paper/Citation · Installation · Data/Checkpoints · Evaluation/Reproduce · Limitations · License | 不要把整篇 Abstract 粘来；别把脚本藏进 notebooks 才说明 | I09 Model Card + E01 Terminal；G03 方法图（标注 schematic） |
| **Template / Boilerplate** | 生成什么、怎么用、可改哪里 | 一句话 + `Use this template` / `degit` 一行 + 生成后截图 + 技术栈 | Quickstart · What's inside · Customization · Deploy · License | 不要只贴目录树；不要写与实际不符的 feature 清单 | I02 产品卡 + D03 Bento；1 张 before/after |
| **Plugin / Extension** | 宿主是什么、装完在哪看到效果、权限 | 一句话 + 支持的宿主版本 + 安装步骤 + 启用/验证方式 | Install（Marketplace/手动）· Usage · Permissions/Scopes · Settings · Troubleshooting | 不要省略宿主版本；不要只链到商店 | E01/I03 小终端卡或宿主内截图 |
| **Game / Creative Coding** | 好不好玩/好看、怎么运行、操作是什么 | 一句话 + 主视觉/GIF + 运行方式（Web/本地）+ 操作键位 | Demo/Play · Controls · Requirements · How it works · Credits/License | 不要只放长背景；别藏 demo 链接；图多也要控大小 | E07 像素 / C06 赛璐璐 / J04 Blue Note / H05 生成艺术 |
| **Awesome / 资源合集** | 主题、收录标准、怎么贡献、目录 | 一句话 + 收录标准 + TOC/分类 + 贡献入口 + 更新日期 | TOC · Categories（每项一句说明）· Contributing criteria · License | 不要只贴链接不带说明；目录别手写到与正文不一致 | I11 索引 / I01 + F02 票据式分类；少装饰，重导航 |
| **Personal / Portfolio 项目** | 你为什么做、它是什么、能看什么 | 一句话 + 1 张主视觉/截图 + 状态/时间 + 联系/演示 | About · Highlights · Usage · Status/Roadmap · License/Contact | 不要写成日记；不要自夸无证据；维护状态要真实 | A01 编辑衬线 / C03 吉祥物 / H04 Dada 剪贴；敢有个性 |

---

## 2. 通用章节配方（REFIT 时原样保留，DRAFT 时按需写）

| 章节 | 目的 | REFIT 怎么处理（不改原文） | DRAFT 写法要点 |
| --- | --- | --- | --- |
| Header / Hero | 3 秒判断「这是什么」 | 原句/原图保留；仅加包装、居中、宽度、响应式 | H1 + 一句话 + 2–5 徽章 + 可选 1 张主视觉 |
| Quickstart / Install | 让读者跑起来 | 在顶部加 `#install` 跳转或把原节原样前移；不改命令 | 前置 → 安装 → 验证 → 预期输出，≤5 条命令 |
| Why / Features | 说明价值与差异 | 原文保留；可加小标题/空行/分隔线增强层次 | 3–6 条动词开头，各带证据/限制 |
| Usage / Examples | 展示真实用法 | 原代码块逐字保留；可加 TOC/标题（新增 P1） | 先完整一例，再变化；输出真实 |
| Configuration / API | 参数与边界 | 保留全部表格/列表；可折叠长参考 | 表格列名清晰；默认值/必填/示例 |
| Architecture / How | 建立心智模型 | 原图/原段保留；可加 1 张带 `Schematic` 标注的编辑插图做导览 | 一张图 ≤5 个模块；箭头带动词 |
| Results / Benchmark | 证明有效 | 保留原始数字/表；不重画结果 | 口径、数据集、指标、硬件/版本、对比基线 |
| Limitations / Notes | 建立信任 | 原文保留；可在顶部加跳转 | 具体限制 ≥2 条；不写空话 |
| FAQ / Troubleshooting | 减少提问 | 可把已有问答/细节原样放进 `<details>` | 只写真实遇到的问题 |
| Contributing / Citation / License | 让人参与与引用 | 原文保留；缺失只提醒不编造 | 链接 CONTRIBUTING/LICENSE/CITATION |
| Footer | 致谢/星标/来源 | 原文保留；可收进 `</details>` 或页尾 | 不新增虚假赞助/徽章 |

---

## 3. 不同长度的节奏

- **< 40 行（小工具/脚本）**：H1 + 一句话 + 安装 + 1 个例子 + License 足够；不要硬塞 hero、TOC、架构图。**克制比丰富重要。**
- **40–150 行（多数库/CLI/模板）**：1 个 hero 或终端卡；3–6 个 H2；安装在前 40–60 行内；最多 2 张补充图；1 个 TOC（可选）。
- **150–350 行（框架/App/数据集）**：完整路径；TOC；3–5 个 H2 块；1–3 张真实截图/图表 + 1–2 张编辑图；长参考 `<details>` 或移到 `docs/`。
- **> 350 行**：README 只留导航层（是什么、装、用、去哪看），把大参考拆到 `docs/` 并链接；原文完整保留（可在折叠里或 docs 镜像，注意内容锁需保留原单元）。

---

## 4. 选型问题（30 秒）

1. 读者是**使用者、贡献者、集成者、审稿人还是路人**？首屏只服务第 1 优先角色。
2. 仓库的「证据」是什么：命令输出、截图、API 代码、数据统计、评测表，还是纯创意？→ 第一视觉围绕它，不要用插画替代。
3. 这个项目现在处于什么状态：实验 / 活跃 / 维护 / 归档？→ 状态真实写，徽章与口吻一致；归档项目重点写「别用新的，去哪」。
4. 现有 README 的长度与质量：REFIT 还是 DRAFT？`check_readme.py` 分数与 WARN 是起点，不是终点。
