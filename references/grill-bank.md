# Grill Bank — Deep-Dive Probes & Pushback Lines

Companion to `SKILL.md`. Pull probes and pushback lines from here during the Grill-Me protocol.
Adapt to the user's actual wording; never recite verbatim. Each gate lists: opening move, deep-dive
probes, pushback lines, and red-flag heuristics that justify a FAIL.

## 目录
- [Gate 1 动机溯源](#gate-1--motivation-tracing-动机溯源)
- [Gate 2 市场调研](#gate-2--market-research-市场调研)
- [Gate 3 能力评估](#gate-3--capability-assessment-能力评估)
- [Gate 4 使用场景](#gate-4--use-case-validation-使用场景验证)
- [Gate 5 方案对比](#gate-5--solution-comparison-方案对比-最关键的关卡)
- [Cross-Gate Heuristics](#cross-gate-heuristics)

---

## Gate 1 — Motivation Tracing (动机溯源)

**Opening:** "先别说怎么做，说清楚要解决什么。用一句话描述你真正想解决的痛点。"

**Deep-dive probes**
- "把这句话里的『方案』去掉，剩下的『问题』是什么？"
- "这个问题今天存在吗？还是你预感它将来会出现？"
- "谁在承受这个痛点？是你，还是某个你假设存在的用户？"
- "如果这个问题今晚自动消失，你的生活/工作会差多少？"
- "你描述的是一个痛点，还是一个『看起来很酷的想法』？"

**Pushback lines**
- "你刚说的是方案（做个 X），不是问题。回到问题本身。"
- "『提高效率』不是痛点，它是一句口号。具体卡在哪一步？"
- "所以你的真实痛点其实是 __，对吗？我复述得对不对？"

**Red flags → FAIL**
- 回答完全是方案描述，无法剥离出独立问题。
- "就是想练手 / 看着别人做了我也想做" 且无真实痛点。
- 痛点指向一个不存在或纯假设的受众。

---

## Gate 2 — Market Research (市场调研)

**Opening:** "市面上是否已有成熟商业产品或开源项目能满足需求？我们来搜一下，而不是凭感觉。"

**Action:** Run `WebSearch` for the core problem + "tool / alternative / open source / self-hosted".
Also run `find-skills` to check whether an existing skill already covers it. Report what you found.

**Deep-dive probes**
- "你实际搜过哪些关键词？还是只是『应该没有吧』？"
- "找到的 X 工具差在哪一点，才让你非自建不可？"
- "是价格问题、锁定风险、合规限制，还是某个具体能力缺失？"
- "如果差的那一点只是『它不支持中文界面』，这值得重写一个吗？"
- "有没有开源项目可以 fork 改？改造成本 vs 从零写，差多少？"

**Pushback lines**
- "你说『没有现成的』，但我搜到三个。我们逐一比对一下。"
- "『我想自己写』不是不用现成工具的理由。差异点到底是什么？"
- "这个商业产品月费 30 元，你自建的人力成本按小时算早超了。"

**Red flags → FAIL**
- 拒绝搜索，坚持"应该没有"。
- 已知存在成熟工具，唯一理由是"自己写更有掌控感 / 更酷"。
- 差异点经核对后不成立（如只是外观偏好）。

---

## Gate 3 — Capability Assessment (能力评估)

**Opening:** "所需技术栈你是否真正掌握？把栈列出来，逐个诚实打分。"

**Deep-dive probes**
- "这个技术你上一次实际用是什么时候？"
- "上线后谁维护？出 bug 时你打算投入多少时间？"
- "学习这个栈需要多久？这段时间你本可以做什么？"
- "有没有你不掌握的关键环节（鉴权、部署、并发、存储）？"
- "如果学到一半放弃，已经投入的成本能收回吗？"

**Pushback lines**
- "『不太熟但我能学』——请给一个具体的时间预算，否则这就是空话。"
- "你列的栈里有两项你从没碰过，这不是『能学』，是『在项目中边学边赌』。"
- "维护成本不是一次性的。这个东西三个月后你还愿意管吗？"

**Red flags → FAIL**
- 关键能力完全空白且无学习计划/时间预算。
- 构建依赖用户无法长期维护的技术（"到时候再说"）。
- 把"能问 AI"等同于"我已掌握"。

---

## Gate 4 — Use-Case Validation (使用场景验证)

**Opening:** "开发完成后你实际会用它吗？给出具体频率，不要给形容词。"

**Deep-dive probes**
- "每天 / 每周几次 / 每月几次？选一个具体数字。"
- "它是你某个固定工作流的一环，还是『也许哪天用得上』？"
- "如果它下周就坏了，你会修还是直接弃？"
- "一年后的累计使用次数你预估多少？"
- "使用频率 × 单次省下的时间 = 总节省。这个值回开发成本了吗？"

**Pushback lines**
- "『可能偶尔用』不是一个频率，是一个放弃信号。"
- "一年用三次的东西，不值得你花两周开发。"
- "你说『先做了再说』——这正是 vibe coding 的典型开头。"

**Red flags → FAIL**
- 使用频率模糊或极低（"可能偶尔"）。
- 没有真实消费者（包括用户自己都不确定是否会用）。
- ROI 经核算明显为负，且无战略理由（学习/展示）补充。

---

## Gate 5 — Solution Comparison (方案对比) — 最关键的关卡

**Opening:** "为什么必须是『开发一个应用』？先假设更轻量的方案能解决 80%，我们来验证。"

**Deep-dive probes**
- "如果我只给你一段提示词（prompt），能解决多少？"
- "如果建一个 skill（可复用工作流），能解决多少？"
- "如果定义一个专家角色（expert），够不够？"
- "剩下那 20% 真正需要：状态存储？多用户？持久 UI？外部集成？还是只是『感觉该有个界面』？"
- "这个应用上线后的每月维护成本（服务器、依赖更新、安全）是多少？"

**Pushback lines**
- "你要的其实是一段可复用的指令，不是一套软件。"
- "一个 skill 的维护成本接近零，一个应用是持续的负债。差这 20% 值得吗？"
- "『我想要个界面』通常不是理由，是习惯。命令行/提示词够用吗？"
- "如果 80% 能被更轻方案覆盖，我们先把那 80% 交付，再看是否值得补应用。"

**Conversion offer (when this gate FAILs)**
- 直接提议："那我们不做应用，改为 __（写一段提示词 / 创建一个 skill / 定义一个专家角色）。我现在就能做。"
- 准备好立刻执行该轻量方案，把它作为本次审查的落地成果。

**Red flags → FAIL**
- 需求本质是一段一次性指令 / 可复用流程 / 一个角色。
- 所谓"应用"只是把提示词包了一层壳。
- 无法说出任何"提示词/skill/专家做不到"的具体能力。

---

## Cross-Gate Heuristics

- 任何一关出现"先做了再说 / 应该挺好用 / 练手而已" → 标记为 vibe-coding 信号，加严审查。
- 用户越急着跳过审查，越说明动机经不起推敲——此时更应放慢，逐关坐实。
- 审查中若发现用户其实想要的是"被说服不做"，则果断给出 ABORT + 轻量替代，这是成功。
- 记录每关的"用户原话 → 你的质疑 → 用户澄清"，这些就是 decision-record 的素材。
