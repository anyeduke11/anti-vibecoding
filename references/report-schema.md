# HTML 报告数据 schema

`scripts/build_report.py` 读取以下 JSON 并渲染科技风 light 报告。审查结束时，由审查员（WorkBuddy）
把五关结论与反馈整理成该 JSON，再调用脚本生成 `anti-vibecoding-report-YYYYMMDD.html`。

## 字段说明

```json
{
  "idea": "想法名称（一句话）",                 // 必填
  "date": "2026-07-24",                        // 可选，默认今天
  "requester": "提出者",                        // 可选
  "original_ask": "用户原始诉求原文",            // 可选
  "verdict": "PROCEED | PAUSE | ABORT",        // 必填，决定裁决横幅颜色
  "gates": [                                   // 必填，非空数组，5 项
    {
      "id": "G1",                              // 建议 G1..G5
      "name": "动机溯源",                       // 关卡名
      "question": "该关核心问题",               // 会显示在卡片上
      "verdict": "PASS | CONDITIONAL | FAIL",  // 单关裁决
      "evidence": "关键依据（用户原话/检核结论）",
      "pushback": "审查交锋（质疑与澄清）"
    }
    // ... G2..G5 同结构
  ],
  "scope": "PROCEED 时填写：最小 MVP 范围与硬约束",   // 可选
  "lighter_alt": "ABORT/PAUSE 时填写：推荐轻量替代方案", // 可选
  "scope_events": [                                // 可选，中途加戏拦截记录
    {
      "addition": "用户想追加的功能描述",
      "verdict": "APPROVED | DEFERRED | BLOCKED",
      "reason": "判定理由（一句话）",
      "mini_gate": "迷你门禁三问的结论摘要"
    }
  ],
  "oss_tools": [                                   // 可选，Mode 2 交付物：开源工具/轻量起点清单
    {
      "name": "工具/项目/技能名称",
      "url": "https://... （可选）",
      "why": "为何推荐：作为轻量替代 或 作为二次开发起点"
    }
  ],
  "prd": {                                         // 可选，Mode 2 交付物：初步 PRD（二次开发起点）
    "problem": "要解决的问题陈述",
    "goals": "目标（1-3 条）",
    "scope_mvp": "最小可行范围",
    "non_goals": "明确不做的事",
    "tech_notes": "技术考量（可选）",
    "risks": "主要风险",
    "next_steps": "建议下一步"
  },
  "reviewer_notes": "审查员备注（可选）"
}
```

## 调用方式

```bash
# 从文件读取
python3 scripts/build_report.py --data review.json

# 从管道读取
cat review.json | python3 scripts/build_report.py

# 指定输出路径
python3 scripts/build_report.py --data review.json --out /path/report.html
```

默认输出：`anti-vibecoding-report-YYYYMMDD.html`（当前目录）。脚本仅用 Python 标准库，无第三方依赖。

## 示例

```json
{
  "idea": "个人密码管家",
  "date": "2026-07-24",
  "requester": "Duke",
  "original_ask": "我想用 Electron 做个本地密码管理器",
  "verdict": "ABORT",
  "gates": [
    {"id":"G1","name":"动机溯源","question":"你真正想解决的痛点是什么？","verdict":"PASS","evidence":"多个密码记不住、怕复用","pushback":"用户澄清痛点是『跨设备同步不安全』而非『没有工具』"},
    {"id":"G2","name":"市场调研","question":"现成产品为何不用？","verdict":"FAIL","evidence":"已知 Bitwarden/1Password 成熟","pushback":"用户未搜索，仅说『想自己写』；差异点不成立"},
    {"id":"G3","name":"能力评估","question":"技术栈是否掌握？","verdict":"CONDITIONAL","evidence":"Electron 未实战","pushback":"接受学习成本但无时间预算"},
    {"id":"G4","name":"使用场景","question":"实际会用吗？","verdict":"PASS","evidence":"每天登录多个系统","pushback":"频率高，真实消费者存在"},
    {"id":"G5","name":"方案对比","question":"为何必须是应用？","verdict":"FAIL","evidence":"需求本质是『安全存储+自动填充』","pushback":"一段提示词+现成工具即可覆盖 80%"}
  ],
  "lighter_alt":"直接用 Bitwarden 自托管，或写一段『安全密码策略』提示词；无需自建应用。",
  "reviewer_notes":"G2、G5 双 FAIL，典型 vibe coding 冲动，建议转轻量方案。"
}
```

## 示例 2 — PROCEED 并带 Mode 2 交付物（开源工具 + 初步 PRD）

```json
{
  "idea": "团队内部需求收集看板",
  "date": "2026-07-26",
  "requester": "Duke",
  "original_ask": "想用 Next.js + Postgres 做个内部需求看板",
  "verdict": "PROCEED",
  "gates": [
    {"id":"G1","name":"动机溯源","question":"痛点？","verdict":"PASS","evidence":"需求散落在群聊、易漏","pushback":"确认为真实痛点"},
    {"id":"G2","name":"市场调研","question":"现成？","verdict":"CONDITIONAL","evidence":"飞书多维表可顶，但需私有化","pushback":"合规要求私有化，飞书不满足"},
    {"id":"G3","name":"能力评估","question":"技术？","verdict":"PASS","evidence":"Next.js 熟悉","pushback":"可维护"},
    {"id":"G4","name":"使用场景","question":"频率？","verdict":"PASS","evidence":"每周需求评审","pushback":"高频"},
    {"id":"G5","name":"方案对比","question":"为何应用？","verdict":"PASS","evidence":"需私有化+权限+持久数据","pushback":"prompt/skill 不够，确需应用"}
  ],
  "scope": "MVP：需求提交表单 + 列表看板 + 基础权限；不含评论/通知。",
  "oss_tools": [
    {"name":"PostHog 自托管","url":"https://posthog.com","why":"可作为事件/看板底座，减少自研"},
    {"name":"anti-vibecoding skill","url":"","why":"二次开发前的需求审查起点，本审查即由它产出"},
    {"name":"Refine","url":"https://refine.dev","why":"低代码 CRUD 框架，快速搭内部看板"}
  ],
  "prd": {
    "problem":"团队需求散落在群聊，缺统一收集与优先级视图。",
    "goals":["统一入口收集需求","可视化优先级看板","私有化部署满足合规"],
    "scope_mvp":"提交表单 + 列表/看板视图 + 基础角色权限",
    "non_goals":"不做评论、通知、OKR 关联",
    "tech_notes":"Next.js + Postgres；权限用 RBAC 最小实现",
    "risks":"私有化部署运维成本；需求字段随流程漂移",
    "next_steps":"用 Refine 脚手架 1 周内出 MVP，先内部灰度"
  },
  "reviewer_notes":"五关全过，已附开源起点与 PRD，可直接交二次开发。"
}
```

> `oss_tools` 与 `prd` 缺失时，HTML 报告自动省略这两节，不影响其它内容渲染。
> `prd` 也可直接传字符串（整段 PRD 文本），脚本会原样放入"初步 PRD"卡片。
```
