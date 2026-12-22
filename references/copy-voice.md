# Copy & Voice · 文案口吻与微编辑（DRAFT / 获批的 P2）

> REFIT 默认不碰文案；本手册用于 ① DRAFT 模式写新 README；② 用户明确批准后的 P2 微编辑。
> 目标不是「写得漂亮」，而是**具体、可信、可扫读、可执行**。

---

## 1. 六条语气基线

1. **先具体，再形容**：`A CLI that finds unused dependencies in package.json.` 优于 `A powerful tool for modern teams.` 每个形容词后面都要有事实兜底。
2. **动词优先、句短**：标题与 bullet 用动词（Install / Run / Configure / Export），一句只做一件事；英文句 ≤ 22 词，中文 ≤ 45 字。
3. **事实有单位，数字有分母**：`~12 ms p50 on 1M rows`；`95% CI [1.05, 3.68]; 9/10 pairs`；不裸写「快 3 倍」。
4. **能力与限制并列**：写了支持什么，也写不支持/需要什么（OS、GPU、token、账号、网络）；限制是可信度，不是减分项。
5. **hedge 有度**：未在生产验证就写 `tested on <env>` / `currently supports`；不用 `blazing / revolutionary / seamless / world-class / next-gen / game-changing / 极致 / 颠覆`。
6. **术语、大小写、格式一致**：产品名、命令、文件名、参数全篇同拼写；code 用反引号；标题 Sentence case（专名除外）；不在标题里全大写刷屏（≤4 词 kicker 例外且别用长句）。

---

## 2. 常用段落的写法模板

### 一句话定位（H1 下）
```
<Project> <verb(s) + object> for <audience> — <single concrete differentiator>.
```
- `pdfrag turns long PDFs into searchable, citation-linked notes for researchers.`
- `mockqueue is a zero-dependency in-memory job queue for Go tests.`
- 避免：`The ultimate workspace for everyone.` / `一个强大的、现代化的解决方案。`

### 特性 bullet（3–6 条）
```
- **<Verb-led benefit>** — <how it works / what you get> (<evidence or limit>).
```
- `**Deterministic exports** — same seed and inputs produce byte-identical SQL; verified by golden tests.`
- `**Offline first** — all processing stays local; remote sync is optional and off by default.`

### Quickstart 引导句
- `Requires Python 3.10+ and a Postgres 14 database.`（前置条件）
- `Install from PyPI:` / `Run the demo against the bundled sample dataset:`（每步一句）
- `You should see ...`（预期结果）

### 限制与注意事项
- `Known limits:` 3 条以内、具体：`Only Linux and macOS are tested in CI; Windows is untested.`
- `Not for:` 1 条，帮读者快速排除：`Not for multi-tenant production workloads.`

### 变更/维护
- `Status: maintained / experimental / archived.` 状态真实；实验性项目写 `API may change without notice.`

---

## 3. 中英文双语（同一 README 或两份文件）

- **只维护一份主语言**；另一语言放 `README.zh-CN.md` / `README.en.md`，顶部互相链接（`English | 简体中文`）。
- 不做「段段双语对照」：占 2 倍长度、难维护；除非用户明确要求。
- 术语表：首次出现中文 + 原词，如「依赖图（dependency graph）」；之后统一。
- 代码、命令、路径、API 名保持原样，不翻译；中文与英文/数字之间留一个半角空格。
- 翻译 ≠ 重写：先保证主语言 README 内容锁已通过；翻译版要同步更新，过时翻译比没有更糟。

---

## 4. 无障碍与扫读细节

- 标题写读者要找的词：`Installation`、`Configuration`、`Troubleshooting`、`API`，不要写 `More stuff`、`Misc`。
- 链接文字要自解释：`See the migration guide` 而不是 `click here`；不要裸贴长 URL 当正文。
- 列表保持平行结构（动词开头一组、名词开头一组，不混排）。
- 表格用于比较（2–5 列），不给单列内容套表格；表头首字母大写（Title Case）或统一句式。
- Emoji：默认 0–3 个，且不承载唯一语义（`⚠️` 旁写 `Breaking`）；不用 emoji 当 bullet 替代信息层级；学术/机构/安全项目默认不用。
- 图注/alt 写「读者要看什么」：`Dashboard showing 3 failed jobs and the retry button` 而不是 `screenshot.png`。
- 引用块用于提醒/限制/提示，长度 ≤3 行；重要限制不要藏在折叠块里。

---

## 5. P2 微编辑清单（仅在用户明确批准后）

只做批准范围内的最小修改，并记录 before → after：

| 类型 | 可以修 | 不要顺手做 |
| --- | --- | --- |
| 拼写/标点 | 明显的拼写错误、重复词、缺失空格 | 统一作者个人风格、改引号样式、改中英混排风格 |
| 失效链接 | 旧链接→官方新地址（确认 200） | 重写链接文字、删除「过时」链接 |
| 过时版本/命令 | 用当前仓库真实版本/命令替换（已实测） | 更新没验证的 badge、删旧版迁移说明 |
| 敏感信息 | 移除真实 token/内网地址/个人邮箱（安全优先） | 改写安全事件描述 |
| 夸大表述 | 去掉 `revolutionary/first/guaranteed` 等无证据最高级 | 重写整段价值主张 |
| 标题 | 仅修错字/层级（如需改层级先确认） | 改章节顺序、改术语、删 emoji 标题 |

**微编辑三步**：① 先出清单（位置 + 现文 + 建议 + 原因）；② 用户批准具体条目；③ 改后跑内容锁，并在报告 `Approved baseline edits` 列出每一处。未批准 = 不改。

---

## 6. 禁用/慎用词清单（DRAFT 与获批 P2）

- 空词：revolutionary, cutting-edge, state-of-the-art, best-in-class, world-class, seamless, effortless, robust (unless quantified), powerful, next-generation, game-changing, 极致, 颠覆, 赋能, 一站式（堆砌时）。
- 无证据断言：first, only, guaranteed, always, never, 100%, proven, eliminates（除非引用具体范围/测试）。
- 模糊量词：fast, tiny, lightweight — 没有数字/对比就补或删。
- 未定义缩写：首次出现给全称；非通用缩写不写。
- 占位符：`TODO`, `TBD`, `coming soon`, `lorem ipsum` 不进交付正文；确实未知就删节或放确认清单。

---

## 7. 快速自检（贴交付前）

- [ ] H1 与一句话后，陌生人 5 秒能说出「这是什么、给谁、有什么不同」
- [ ] 所有命令都在仓库中能验证（或明确标注未验证/需配置）
- [ ] 没有无法追溯的数字、最高级、空词
- [ ] 标题/链接/alt 用读者搜索的词，不是内部代号
- [ ] 中英文术语、大小写、代码格式一致
- [ ] 任何对原文的改动都在批准清单里，没有「顺手改」
