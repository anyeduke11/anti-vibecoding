#!/usr/bin/env python3
"""Generate a tech-light HTML review report for the anti-vibecoding skill.

Reads a JSON review record (schema in references/report-schema.md) and renders a
self-contained, light-themed HTML report. The color palette is sourced from
`assets/design-tokens.css` (the skill's unified design tokens, aligned with the
taste-skill semantic-token strategy) so the report stays visually consistent with
other skills. No third-party dependencies.

Usage:
    python3 build_report.py --data review.json [--out report.html]   # Windows 用 python 或 py
    cat review.json | python3 build_report.py
"""
import argparse
import datetime
import html
import json
import sys
from pathlib import Path

# Resolve the unified design-token CSS shipped with this skill.
TOKEN_CSS_PATH = Path(__file__).resolve().parent.parent / "assets" / "design-tokens.css"

# Fallback tokens (tech-light) so the script never breaks if the asset is missing.
FALLBACK_TOKENS = """
:root{
  --bg-grad-a:#f4f8fd; --bg-grad-b:#e7f0fb; --surface:#ffffff; --surface-elevated:#fbfdff;
  --border:#e2e9f3; --text-primary:#0f2540; --text-muted:#5f6b7a;
  --accent:#2563eb; --accent-2:#0891b2; --success:#16a34a; --warning:#d97706; --danger:#dc2626;
  --shadow-card:0 6px 20px rgba(37,99,235,.06); --shadow-hero:0 12px 30px rgba(37,99,235,.18);
}
"""

# Status colors reference the unified semantic tokens (kept in sync with design-tokens.css).
VERDICT_COLORS = {"PROCEED": "var(--success)", "PAUSE": "var(--warning)", "ABORT": "var(--danger)"}
GATE_COLORS = {"PASS": "var(--success)", "CONDITIONAL": "var(--warning)", "FAIL": "var(--danger)"}
SCOPE_COLORS = {"APPROVED": "var(--success)", "DEFERRED": "var(--warning)", "BLOCKED": "var(--danger)"}

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>反氛围编程审查报告 · __IDEA__</title>
<style>
__TOKENS__
*{box-sizing:border-box;}
body{margin:0;font-family:"Inter",-apple-system,"Segoe UI",Roboto,"PingFang SC","Microsoft YaHei",sans-serif;
  background:linear-gradient(180deg,var(--bg-grad-a) 0%,var(--bg-grad-b) 100%);color:var(--text-primary);line-height:1.65;}
.wrap{max-width:940px;margin:0 auto;padding:40px 22px 72px;}
.hero{background:linear-gradient(120deg,var(--accent),var(--accent-2));color:#fff;border-radius:18px;
  padding:30px 32px;box-shadow:var(--shadow-hero);}
.hero h1{margin:0 0 6px;font-size:24px;letter-spacing:.5px;}
.hero .sub{opacity:.92;font-size:14px;}
.hero .meta{margin-top:16px;display:flex;flex-wrap:wrap;gap:10px;}
.chip{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.28);
  padding:5px 12px;border-radius:999px;font-size:12.5px;}
.card{background:var(--surface);border:1px solid var(--border);border-radius:14px;
  padding:22px 24px;box-shadow:var(--shadow-card);margin:18px 0;}
.card h2{margin:0 0 14px;font-size:17px;display:flex;align-items:center;gap:8px;color:var(--accent);}
.gates{display:grid;grid-template-columns:1fr;gap:14px;}
.gate{border:1px solid var(--border);border-left:4px solid var(--accent,var(--blue));
  border-radius:12px;padding:16px 18px;background:var(--surface-elevated);}
.gate .ghead{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;gap:12px;}
.gate .gname{font-weight:600;font-size:15px;}
.gate .gq{color:var(--text-muted);font-size:13px;margin-bottom:10px;}
.gate .gbody{font-size:14px;}
.gate .row{margin:6px 0;}
.gate .label{font-weight:600;color:var(--text-primary);}
.pill{font-size:12px;font-weight:700;padding:4px 12px;border-radius:999px;color:#fff;
  background:var(--accent,var(--blue));white-space:nowrap;}
.verdict{font-size:22px;font-weight:800;text-align:center;padding:22px;border-radius:14px;
  color:#fff;background:var(--accent);box-shadow:0 10px 24px rgba(0,0,0,.12);}
.feedback{font-size:14.5px;}
.feedback li{margin:9px 0;}
.feedback .k{font-weight:700;color:var(--accent);}
pre{white-space:pre-wrap;word-break:break-word;background:#f6f9fd;border:1px solid var(--border);
  border-radius:10px;padding:12px 14px;font-size:13px;color:var(--text-primary);margin:0;}
.foot{color:var(--text-muted);font-size:12.5px;text-align:center;margin-top:26px;}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <h1>反氛围编程审查报告</h1>
    <div class="sub">Anti-Vibecoding Review · 在动手写代码之前，先把想法审查透</div>
    <div class="meta">
      <span class="chip">想法：__IDEA__</span>
      <span class="chip">日期：__DATE__</span>
      <span class="chip">提出者：__REQUESTER__</span>
      <span class="chip">审查员：WorkBuddy</span>
    </div>
  </div>

  <div class="card">
    <h2>原始诉求</h2>
    <pre>__ORIGINAL__</pre>
  </div>

  <div class="card">
    <h2>五关审查明细</h2>
    <div class="gates">
__GATES__
    </div>
  </div>

__SCOPE__

  <div class="verdict" style="--accent:__VERDICT_COLOR__">总体裁决：__VERDICT__</div>

  <div class="card" style="margin-top:18px;">
    <h2>详细总结与反馈</h2>
    <ul class="feedback">
__FEEDBACK__
    </ul>
  </div>

__OSS__

__PRD__

  <div class="foot">本报告由 anti-vibecoding skill 自动生成 · __GEN_TIME__</div>
</div>
</body>
</html>
"""


def esc(text):
    return html.escape(str(text if text is not None else ""), quote=True)


def load_tokens():
    try:
        return TOKEN_CSS_PATH.read_text(encoding="utf-8")
    except OSError:
        return FALLBACK_TOKENS


def gate_card(g):
    gid = esc(g.get("id", ""))
    name = esc(g.get("name", ""))
    verdict = str(g.get("verdict", "FAIL")).upper()
    color = GATE_COLORS.get(verdict, "var(--text-muted)")
    question = esc(g.get("question", ""))
    evidence = esc(g.get("evidence", ""))
    pushback = esc(g.get("pushback", ""))
    return f'''      <div class="gate" style="--accent:{color}">
        <div class="ghead">
          <span class="gname">{gid} · {name}</span>
          <span class="pill">{esc(verdict)}</span>
        </div>
        <div class="gq">{question}</div>
        <div class="gbody">
          <div class="row"><span class="label">关键依据：</span>{evidence}</div>
          <div class="row"><span class="label">审查交锋：</span>{pushback}</div>
        </div>
      </div>'''


def scope_card(events):
    if not events:
        return ""
    rows = []
    for e in events:
        add = esc(e.get("addition", ""))
        verdict = str(e.get("verdict", "BLOCKED")).upper()
        color = SCOPE_COLORS.get(verdict, "var(--text-muted)")
        reason = esc(e.get("reason", ""))
        mini = esc(e.get("mini_gate", ""))
        rows.append(f'''      <div class="gate" style="--accent:{color}">
        <div class="ghead"><span class="gname">{add}</span><span class="pill">{esc(verdict)}</span></div>
        <div class="gbody">
          <div class="row"><span class="label">判定：</span>{reason}</div>
          <div class="row"><span class="label">迷你门禁：</span>{mini}</div>
        </div>
      </div>''')
    body = "\n".join(rows)
    return f'''  <div class="card">
    <h2>范围变更拦截（中途加戏审查）</h2>
    <div class="gates">
{body}
    </div>
  </div>'''


def build_feedback(data):
    items = []
    for g in data.get("gates", []):
        gid = esc(g.get("id", ""))
        name = esc(g.get("name", ""))
        verdict = str(g.get("verdict", "FAIL")).upper()
        evidence = esc(g.get("evidence", ""))
        items.append(f'<li><span class="k">[{gid} {name}]</span> {esc(verdict)} — {evidence}</li>')

    verdict = str(data.get("verdict", "ABORT")).upper()
    if verdict == "PROCEED":
        scope = data.get("scope", "")
        if scope:
            items.append(f'<li><span class="k">约定范围（最小可行）：</span>{esc(scope)}</li>')
        if data.get("scope_events"):
            items.append('<li><span class="k">范围纪律：</span>本次存在中途追加，已逐条经迷你门禁审查（见上方拦截区）。</li>')
        items.append('<li><span class="k">结论：</span>五关全过，开发被批准。请严格按最小 MVP 推进，警惕范围蔓延。</li>')
    elif verdict in ("ABORT", "PAUSE"):
        failed = [g.get("id", "?") for g in data.get("gates", []) if str(g.get("verdict", "")).upper() == "FAIL"]
        if failed:
            items.append(f'<li><span class="k">未过关卡：</span>{esc(", ".join(failed))}。理由见上方明细。</li>')
        alt = data.get("lighter_alt", "")
        if alt:
            items.append(f'<li><span class="k">推荐轻量替代：</span>{esc(alt)}</li>')
        items.append('<li><span class="k">结论：</span>本次不建议直接开发应用。优先采用更轻量方案，或补齐条件后复审。</li>')
    notes = data.get("reviewer_notes", "")
    if notes:
        items.append(f'<li><span class="k">审查员备注：</span>{esc(notes)}</li>')
    return "\n".join(items)


def oss_section(data):
    """Optional 'recommended open-source tools / lighter starting points' card (Mode 2 handoff)."""
    tools = data.get("oss_tools")
    if not isinstance(tools, list) or not tools:
        return ""
    rows = []
    for t in tools:
        if not isinstance(t, dict):
            t = {"name": str(t), "why": ""}
        name = esc(t.get("name", ""))
        url = esc(t.get("url", ""))
        why = esc(t.get("why", ""))
        url_chip = f'<span class="chip" style="background:rgba(8,145,178,.12);border-color:rgba(8,145,178,.3);color:var(--accent-2)"><a href="{url}" style="color:inherit;text-decoration:none" target="_blank" rel="noopener">{esc(url)}</a></span>' if url else ""
        rows.append(f'''      <div class="gate" style="--accent:var(--accent-2)">
        <div class="ghead"><span class="gname">{name}</span>{url_chip}</div>
        <div class="gbody"><div class="row">{why}</div></div>
      </div>''')
    body = "\n".join(rows)
    return f'''  <div class="card">
    <h2>推荐开源工具 / 轻量起点</h2>
    <div class="gates">
{body}
    </div>
  </div>'''


def prd_section(data):
    """Optional 'preliminary PRD' card (Mode 2 handoff). Accepts a string or a dict."""
    prd = data.get("prd")
    if not prd:
        return ""
    if isinstance(prd, str):
        inner = f'<pre>{esc(prd)}</pre>'
    elif isinstance(prd, dict):
        order = [
            ("problem", "问题陈述"),
            ("goals", "目标"),
            ("scope_mvp", "MVP 范围"),
            ("non_goals", "明确不做"),
            ("tech_notes", "技术考量"),
            ("risks", "主要风险"),
            ("next_steps", "建议下一步"),
        ]
        items = []
        for key, label in order:
            val = prd.get(key)
            if val:
                items.append(f'<div class="row"><span class="label">{label}：</span>{esc(val)}</div>')
        inner = "\n".join(items) if items else '<pre>（PRD 为空）</pre>'
    else:
        inner = f"<pre>{esc(prd)}</pre>"
    return f'''  <div class="card">
    <h2>初步 PRD（二次开发起点）</h2>
    <div class="gbody">
{inner}
    </div>
  </div>'''


def render(data):
    verdict = str(data.get("verdict", "ABORT")).upper()
    vcolor = VERDICT_COLORS.get(verdict, "var(--text-muted)")
    gates_html = "\n".join(gate_card(g) for g in data.get("gates", []))
    scope_html = scope_card(data.get("scope_events", []))
    out = HTML_TEMPLATE
    out = out.replace("__TOKENS__", load_tokens().strip())
    out = out.replace("__IDEA__", esc(data.get("idea", "未命名想法")))
    out = out.replace("__DATE__", esc(data.get("date", datetime.date.today().isoformat())))
    out = out.replace("__REQUESTER__", esc(data.get("requester", "—")))
    out = out.replace("__ORIGINAL__", esc(data.get("original_ask", "（未记录）")))
    out = out.replace("__GATES__", gates_html)
    out = out.replace("__SCOPE__", scope_html)
    out = out.replace("__VERDICT_COLOR__", vcolor)
    out = out.replace("__VERDICT__", esc(verdict))
    out = out.replace("__FEEDBACK__", build_feedback(data))
    out = out.replace("__OSS__", oss_section(data))
    out = out.replace("__PRD__", prd_section(data))
    out = out.replace("__GEN_TIME__", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    return out


def main():
    ap = argparse.ArgumentParser(description="Render anti-vibecoding HTML report.")
    ap.add_argument("--data", help="Path to review JSON. If omitted, reads stdin.")
    ap.add_argument("--out", help="Output HTML path. Default: anti-vibecoding-report-YYYYMMDD.html in cwd.")
    args = ap.parse_args()

    raw = Path(args.data).read_text(encoding="utf-8") if args.data else sys.stdin.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        sys.exit(f"[ERROR] 无法解析 JSON: {e}")

    if not isinstance(data.get("gates"), list) or not data.get("gates"):
        sys.exit("[ERROR] JSON 必须包含非空 gates 数组")

    html_out = render(data)
    out_path = args.out or f"anti-vibecoding-report-{datetime.date.today().isoformat()}.html"
    Path(out_path).write_text(html_out, encoding="utf-8")
    print(f"[OK] 报告已生成: {out_path}")
    sys.exit(0)


if __name__ == "__main__":
    main()
