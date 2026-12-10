#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GESP Python 课件渲染引擎：把 content/UXX.json 渲染成与 U04 同风格的 HTML 课件。"""
import json, os, re, html, sys, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

KW = ("and as assert async await break class continue def del elif else except finally for from global if "
      "import in is lambda nonlocal not or pass raise return try while with yield True False None match case")
BI = ("print input len range int float str bool list tuple dict set abs max min sum round sorted type ord chr "
      "bin oct hex enumerate zip map open format isinstance filter reversed divmod pow any all id repr hash "
      "turtle math random time os sys json csv itertools collections functools")

TOKEN_RE = re.compile(
    r"(?P<c>#[^\n]*)"
    r"|(?P<s>\"\"\"[\s\S]*?\"\"\"|'''[\s\S]*?'''|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*')"
    r"|(?P<k>\b(?:" + "|".join(KW.split()) + r")\b)"
    r"|(?P<b>\b(?:" + "|".join(BI.split()) + r")\b)"
    r"|(?P<n>\b\d+(?:\.\d+)?\b)"
)

CLS = {"c": "c", "s": "st", "k": "k", "b": "fn", "n": "num"}


def hl(code):
    """Python 代码高亮，返回可直接放入 <pre> 的 HTML。"""
    out, pos = [], 0
    for m in TOKEN_RE.finditer(code):
        if m.start() > pos:
            out.append(html.escape(code[pos:m.start()]))
        kind = m.lastgroup
        out.append('<span class="%s">%s</span>' % (CLS[kind], html.escape(m.group())))
        pos = m.end()
    if pos < len(code):
        out.append(html.escape(code[pos:]))
    return "".join(out)


def esc(s):
    return html.escape(str(s), quote=False)


def an(i, extra=""):
    return 'class="an %s" style="--i:%d"' % (extra, i)


# ---------------- 各类幻灯片 ----------------

def s_cover(u, ctx):
    code = u.get("cover_code") or "# 我的第一个 Python 程序\nprint(\"你好，GESP！\")"
    pills = "".join('<span class="pill" style="--i:%d">%s</span>' % (3 + i, esc(p))
                    for i, p in enumerate(u.get("pills", [])))
    return f'''<section class="slide s-cover is-active" data-kind="cover">
  <div class="cover-left">
    <div class="brandrow an" style="--i:0">
      <span class="brandmark">Python 编程</span>
      <span class="brandsub">GESP · CCF</span>
    </div>
    <div class="kicker an" style="--i:1">{esc(u.get("kicker", ""))}</div>
    <h1 class="cover-title an" style="--i:2">{esc(u["title"])}</h1>
    <p class="cover-sub an" style="--i:3">{esc(u.get("subtitle", ""))}</p>
    <div class="pills">{pills}</div>
    <div class="cover-meta an" style="--i:{4 + len(u.get("pills", []))}">
      <span class="m-item"><b>{u.get("minutes", 40)}</b> 分钟</span><span class="dot"></span>
      <span class="m-item">GESP Python {u.get("level", 1)} 级 · 考纲对齐</span><span class="dot"></span>
      <span class="m-item">题型：单选 15 + 判断 10 + 编程 2</span>
    </div>
  </div>
  <div class="cover-art" aria-hidden="true">
    <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>
    <div class="codewin">
      <div class="cw-bar"><i></i><i></i><i></i></div>
      <pre class="cw-body">{hl(code)}</pre>
    </div>
  </div>
</section>'''


def s_objectives(o, ctx, i0=0):
    cols = [("知识目标", "obj-1"), ("能力目标", "obj-2"), ("素养目标", "obj-3")]
    keys = ["knowledge", "skill", "literacy"]
    boxes = []
    for n, (label, cls) in enumerate(zip([c[0] for c in cols], [c[1] for c in cols])):
        items = o.get(keys[n], [])
        lis = "".join("<li>%s</li>" % it for it in items)
        boxes.append(f'<div class="obj {cls} {an(i0 + n + 1)}">\n          <div class="obj-h">{label}</div><ul>{lis}</ul></div>')
    return f'''<section class="slide" data-kind="objectives">
  <header class="s-head">
    <div class="s-head-left">
      <h2 class="s-title an" style="--i:1">本单元我们要达成什么</h2>
      <p class="s-sub an" style="--i:2">逐条对应 GESP Python {ctx.get("level",1)} 级考纲的知识条目</p>
    </div>
  </header>
  <div class="s-body"><div class="objs">{''.join(boxes)}</div></div>
</section>'''


def s_ideology(ideo, ctx):
    return f'''<section class="slide s-ideo" data-kind="ideology">
  <header class="s-head">
    <div class="s-head-left">
      <h2 class="s-title an" style="--i:1">{esc(ideo.get("title", "课堂思政"))}</h2>
      <p class="s-sub an" style="--i:2">{esc(ideo.get("sub", "写代码的人，也在写自己的做事方式"))}</p>
    </div>
  </header>
  <div class="s-body"><div class="ideo-wrap">
    <div class="ideo-quote an" style="--i:1">{ideo.get("quote", "")}</div>
    <div class="ideo-topic an" style="--i:2"><span class="it-label">课堂讨论</span>{ideo.get("topic", "")}</div>
  </div></div>
</section>'''


def s_outline(items, ctx):
    lis = "".join('<li class="an" style="--i:%d"><span class="oi">%02d</span><span class="ot">%s</span></li>' % (i + 1, i + 1, x)
                  for i, x in enumerate(items))
    return f'''<section class="slide" data-kind="outline">
  <header class="s-head">
    <div class="s-head-left">
      <h2 class="s-title an" style="--i:1">本单元导览</h2>
      <p class="s-sub an" style="--i:2">四个台阶，走完就能独立写出这一级要求的小程序</p>
    </div>
  </header>
  <div class="s-body"><ol class="outline">{lis}</ol></div>
</section>'''


def s_section(sl, i):
    tip = sl.get("tip")
    tip_html = f'<div class="sec-tip an" style="--i:4">{tip}</div>' if tip else ""
    return f'''<section class="slide s-section" data-kind="section">
  <div class="sec-inner">
    <div class="sec-num an" style="--i:0">{esc(sl.get("num", ""))}</div>
    <h2 class="sec-title an" style="--i:1">{esc(sl.get("title", ""))}</h2>
    <div class="sec-line an" style="--i:2"></div>
    <p class="sec-sub an" style="--i:3">{sl.get("sub", "")}</p>
    {tip_html}
  </div>
</section>'''


def _head(sl):
    k = sl.get("kicker")
    k_html = f'<div class="kicker an" style="--i:0">{esc(k)}</div>' if k else ""
    sub = sl.get("sub")
    sub_html = f'<p class="s-sub an" style="--i:2">{sub}</p>' if sub else ""
    return f'''  <header class="s-head">
    <div class="s-head-left">
      {k_html}
      <h2 class="s-title an" style="--i:1">{sl.get("title","")}</h2>
      {sub_html}
    </div>
  </header>'''


def s_bullets(sl, i):
    items = sl["items"]
    cls = "blist"
    if len(items) >= 7:
        cls += " dense"
    elif len(items) >= 5:
        cls += " small"
    lis = "".join('<li class="an" style="--i:%d"><span class="bl-dot"></span><span>%s</span></li>' % (i + 1, x)
                  for i, x in enumerate(items))
    hint = sl.get("hint")
    hint_html = f'<div class="hint an" style="--i:{len(items)+1}">{hint}</div>' if hint else ""
    body_cls = "s-body col" if hint else "s-body"
    inner = f'<div class="{body_cls}"><ul class="{cls}">{lis}</ul>{hint_html}</div>'
    return f'''<section class="slide" data-kind="bullets">
{_head(sl)}
{inner}
</section>'''


def s_cards(sl, i):
    cards = sl["cards"]
    n = sl.get("cols") or (4 if len(cards) >= 5 else 3 if len(cards) == 3 else 2)
    box = []
    for j, c in enumerate(cards):
        ico = c.get("ico", "")
        ico_html = f'<div class="card-ico">{ico}</div>' if ico else ""
        box.append(f'''<div class="card mini an" style="--i:{j+1}">
          {ico_html}<div class="card-t">{c.get("t","")}</div><div class="card-d">{c.get("d","")}</div></div>''')
    return f'''<section class="slide" data-kind="cards">
{_head(sl)}
  <div class="s-body"><div class="grid cols-{n}">{''.join(box)}</div></div>
</section>'''


def s_table(sl, i):
    head = "".join("<th>%s</th>" % h for h in sl["head"])
    rows = []
    for j, r in enumerate(sl["rows"]):
        tds = "".join("<td>%s</td>" % c for c in r)
        rows.append(f'<tr class="an" style="--i:{j+1}">{tds}</tr>')
    dense = " dense" if len(sl["rows"]) >= 6 else ""
    note = sl.get("note")
    note_html = f'<div class="caption an" style="--i:{len(rows)+1}">{note}</div>' if note else ""
    return f'''<section class="slide" data-kind="table">
{_head(sl)}
  <div class="s-body"><div class="tbl-wrap">
    <table class="tbl{dense}"><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>
    {note_html}
  </div></div>
</section>'''


def s_compare(sl, i):
    def block(c, cls, start):
        lis = "".join('<li class="an" style="--i:%d">%s</li>' % (start + k, x) for k, x in enumerate(c.get("items", [])))
        return f'''<div class="cmp {cls}">
          <div class="cmp-h">{c.get("h","")}</div>
          <ul>{lis}</ul></div>'''
    return f'''<section class="slide" data-kind="compare">
{_head(sl)}
  <div class="s-body"><div class="cmp-wrap">{block(sl["a"], "cmp-a", 1)}{block(sl["b"], "cmp-b", 3)}</div></div>
</section>'''


def _tier(code):
    """按行数分档缩排，保证代码整屏可见（不出现内部滚动）。"""
    n = len(str(code).split("\n"))
    tier = 1 if n <= 12 else 2 if n <= 17 else 3 if n <= 23 else 4 if n <= 30 else 5
    return "cb-t%d" % tier, n


def _codebox(code, lang="Python", fname="", dense=False):
    t, n = _tier(code)
    return f'''<div class="codebox {t}" data-lines="{n}">
      <div class="cb-bar"><span class="cb-lang">{esc(lang)}</span><span class="cb-file">{esc(fname)}</span></div>
      <pre class="cb-code">{hl(code)}</pre></div>'''


def s_codebullets(sl, i):
    items = sl.get("bullets", [])
    cls = "blist small dense" if len(items) >= 4 else "blist small"
    lis = "".join('<li class="an" style="--i:%d"><span class="bl-dot"></span><span>%s</span></li>' % (i + 1, x)
                  for i, x in enumerate(items))
    c = sl["code"]
    code = c["text"] if isinstance(c, dict) else c
    name = c.get("file", "") if isinstance(c, dict) else ""
    lang = c.get("lang", "Python") if isinstance(c, dict) else "Python"
    hint = sl.get("hint")
    hint_html = f'<div class="hint an" style="--i:{len(items)+1}">{hint}</div>' if hint else ""
    return f'''<section class="slide" data-kind="codebullets">
{_head(sl)}
  <div class="s-body two">
    <div class="col-l"><ul class="{cls}">{lis}</ul>{hint_html}</div>
    <div class="col-r">{_codebox(code, lang, name)}</div>
  </div>
</section>'''


def s_code(sl, i):
    c = sl["code"]
    code = c["text"] if isinstance(c, dict) else c
    name = c.get("file", "") if isinstance(c, dict) else ""
    cap = sl.get("note")
    cap_html = f'<div class="caption an" style="--i:2">{cap}</div>' if cap else ""
    return f'''<section class="slide" data-kind="code">
{_head(sl)}
  <div class="s-body">{_codebox(code, "Python", name)}{cap_html}</div>
</section>'''


def s_codetrace(sl, i):
    code = sl["code"]
    trace = sl.get("trace", [])
    lines = []
    for n, ln in enumerate(code.split("\n"), 1):
        lines.append(f'<div class="ct-line"><span class="no">{n}</span><code>{hl(ln) or "&nbsp;"}</code></div>')
    trace_json = html.escape(json.dumps(trace, ensure_ascii=False), quote=True)
    note = sl.get("note", "")
    note_html = f'<div class="ct-note an" style="--i:3">{note}</div>' if note else ""
    out_hint = sl.get("prompt", "点击「运行」，跟着高亮看清楚每一行做了什么")
    return f'''<section class="slide" data-kind="codetrace">
{_head(sl)}
  <div class="s-body">
    <div class="ctrace an" style="--i:3" data-trace="{trace_json}">
      <div class="ct-code">
        <div class="ct-bar"><span class="ct-lang">PYTHON</span>
          <span class="ct-act">
            <button type="button" class="ct-btn" data-ct="play">▶ 运行</button>
            <button type="button" class="ct-btn" data-ct="next">单步</button>
            <button type="button" class="ct-btn" data-ct="reset">重置</button>
          </span>
        </div>
        <div class="ct-lines">{''.join(lines)}</div>
      </div>
      <div class="ct-out"><span class="op">{esc(out_hint)}</span></div>
      {note_html}
    </div>
  </div>
</section>'''


def s_task(sl, i):
    steps = sl.get("steps", [])
    lis = "".join('<li class="an" style="--i:%d">%s</li>' % (i + 2, x) for i, x in enumerate(steps))
    c = sl.get("code")
    code_html = ""
    if c:
        code = c["text"] if isinstance(c, dict) else c
        t, _n = _tier(code)
        code_html = f'<div class="task-code {t} an" style="--i:{len(steps)+2}"><pre class="cb-code">{hl(code)}</pre></div>'
    goal = sl.get("goal")
    goal_html = f'<div class="task-goal an" style="--i:1"><span class="tg-label">任务目标</span>{goal}</div>' if goal else ""
    return f'''<section class="slide" data-kind="task">
{_head(sl)}
  <div class="s-body two">
    <div class="col-l">{goal_html}<ol class="task-steps">{lis}</ol></div>
    <div class="col-r">{code_html}</div>
  </div>
</section>'''


def s_steps(sl, i):
    lis = "".join(f'''<div class="step an" style="--i:{j+1}">
        <div class="step-n">{j+1}</div>
        <div><div class="step-t">{s.get("t","")}</div><div class="step-d">{s.get("d","")}</div></div>
      </div>''' for j, s in enumerate(sl["steps"]))
    return f'''<section class="slide" data-kind="steps">
{_head(sl)}
  <div class="s-body"><div class="steps">{lis}</div></div>
</section>'''


def s_flow(sl, i):
    flows = sl.get("flows", [])
    parts = []
    for j, f in enumerate(flows):
        parts.append(f'''<div class="fl an" style="--i:{j+1}">
        <div class="fl-ico">{f.get("ico","")}</div><div class="fl-t">{f.get("t","")}</div><div class="fl-d">{f.get("d","")}</div>
      </div>''')
        if j < len(flows) - 1:
            parts.append('<div class="fl-arrow"></div>')
    note = sl.get("note")
    note_html = f'<div class="flow-note an" style="--i:{len(flows)+2}">{note}</div>' if note else ""
    return f'''<section class="slide" data-kind="flow">
{_head(sl)}
  <div class="s-body"><div><div class="flow">{''.join(parts)}</div>{note_html}</div></div>
</section>'''


def s_ai(sl, i):
    lis = "".join('<li class="an" style="--i:%d">%s</li>' % (i + 2, x) for i, x in enumerate(sl.get("items", [])))
    return f'''<section class="slide s-ai" data-kind="ai">
{_head(sl)}
  <div class="s-body two">
    <div class="col-l"><div class="ai-card an" style="--i:1">
      <div class="ai-badge">AI</div>
      <p>{sl.get("text","")}</p></div></div>
    <div class="col-r"><ul class="blist small ai-list">{lis}</ul></div>
  </div>
</section>'''


def s_quiz(sl, i):
    items = sl["items"]
    lis = []
    for j, q in enumerate(items):
        qtype = q.get("type", "single")
        tag = {"single": ("single", "单选"), "multi": ("multi", "多选"), "judge": ("judge", "判断")}[qtype]
        opts = q.get("opts")
        if qtype == "judge" and not opts:
            opts = ["正确", "错误"]
        keys = "ABCDE"
        ob = "".join(f'<button type="button" class="opt" data-k="{keys[k]}"><i>{keys[k]}</i><span>{o}</span></button>'
                     for k, o in enumerate(opts))
        code_html = ""
        if q.get("code"):
            code_html = f'<pre class="q-code">{hl(q["code"])}</pre>'
        ans = q["answer"]
        ans_text = ans if qtype != "judge" else ("正确" if ans == "A" else "错误")
        if qtype == "multi":
            ans_text = "、".join(ans)
        lis.append(f'''<li class="quiz-item {qtype} an" style="--i:{j+1}" data-type="{qtype}" data-answer="{ans}">
          <div class="q"><span class="q-no">{j+1:02d}</span>
            <span class="q-tag {tag[0]}">{tag[1]}</span><span class="q-txt">{q.get("q","")}</span></div>
          {code_html}
          <div class="opts">{ob}</div>
          <div class="q-foot"><button type="button" class="q-check">查看答案</button>
            <button type="button" class="q-reset" disabled>重做</button>
            <span class="q-verdict"></span></div>
          <div class="q-ans"><b>答案</b><span class="ans-key">{ans_text}</span><span class="ans-tip">{q.get("tip","")}</span></div>
        </li>''')
    grid2 = " grid2" if len(items) >= 5 else ""
    return f'''<section class="slide" data-kind="quiz">
{_head(sl)}
  <div class="s-body quiz-body">
    <div class="quiz-top an" style="--i:0">
      <span class="quiz-meta">共 <b>{len(items)}</b> 题　·　先独立作答，再点「查看答案」；误点可「重做」</span>
      <span class="quiz-acts">
        <button type="button" class="q-reset-all" id="quizResetAll">全部重做</button>
        <button type="button" class="q-reveal" id="quizReveal">显示全部答案</button>
      </span>
    </div>
    <ol class="quiz dense{grid2}">{''.join(lis)}</ol>
  </div>
</section>'''


def s_summary(sl, i):
    lis = "".join('<li class="an" style="--i:%d"><span class="bl-dot"></span><span>%s</span></li>' % (i + 1, x)
                  for i, x in enumerate(sl["items"]))
    return f'''<section class="slide" data-kind="summary">
{_head(sl)}
  <div class="s-body"><ul class="blist">{lis}</ul></div>
</section>'''


def s_homework(sl, i):
    lis = "".join('<li class="an" style="--i:%d"><span class="bl-dot"></span><span>%s</span></li>' % (i + 1, x)
                  for i, x in enumerate(sl["items"]))
    return f'''<section class="slide" data-kind="homework">
{_head(sl)}
  <div class="s-body"><ul class="blist hw">{lis}</ul></div>
</section>'''


def s_refs(refs, i):
    lis = "".join(f'''<li class="an" style="--i:{j+1}"><span class="ref-idx">{j+1:02d}</span>
      <span class="ref-t">{r["t"]}</span><span class="ref-u">{r["u"]}</span></li>''' for j, r in enumerate(refs))
    return f'''<section class="slide" data-kind="refs">
  <header class="s-head">
    <div class="s-head-left">
      <h2 class="s-title an" style="--i:1">出处与参考</h2>
      <p class="s-sub an" style="--i:2">考点口径以 CCF GESP 认证标准与 Python 官方文档为准</p>
    </div>
  </header>
  <div class="s-body"><ol class="refs">{lis}</ol></div>
</section>'''


def s_end(u, ctx):
    nxt = ctx.get("next")
    if nxt:
        link = f'''<a class="end-next an" style="--i:3" href="{nxt["href"]}"><span class="en-lab">下一讲</span><span class="en-t">{nxt["title"]}</span><span class="en-ar">→</span></a>'''
    else:
        link = '''<span class="end-next is-final an" style="--i:3"><span class="en-lab">已完成</span><span class="en-t">三级全部单元</span></span>'''
    return f'''<section class="slide s-end" data-kind="end">
  <div class="end-inner">
    <div class="end-mark an" style="--i:0">·</div>
    <h2 class="end-t an" style="--i:1">{esc(u.get("id",""))} · 本讲结束</h2>
    <p class="end-s an" style="--i:2">{u.get("end_note","把这一讲的代码亲手敲一遍，比看十遍更有效")}</p>
    {link}
    <a class="end-back an" style="--i:4" href="../index.html"><span>←</span> 返回总目录</a>
  </div>
</section>'''


RENDER = {
    "section": s_section, "bullets": s_bullets, "cards": s_cards, "table": s_table,
    "compare": s_compare, "codebullets": s_codebullets, "code": s_code,
    "codetrace": s_codetrace, "task": s_task, "steps": s_steps, "flow": s_flow,
    "ai": s_ai, "quiz": s_quiz, "summary": s_summary, "homework": s_homework,
}


def build_unit(u, ctx):
    slides = [s_cover(u, ctx), s_objectives(u.get("objectives", {}), ctx)]
    if u.get("ideology"):
        slides.append(s_ideology(u["ideology"], ctx))
    if u.get("outline"):
        slides.append(s_outline(u["outline"], ctx))
    for sl in u.get("slides", []):
        k = sl["kind"]
        if k not in RENDER:
            raise ValueError("%s 未知 kind: %s" % (u.get("id"), k))
        slides.append(RENDER[k](sl, 0))
    slides.append(s_refs(u.get("refs", []), 0))
    slides.append(s_end(u, ctx))

    # 目录项：取标题
    toc = []
    for idx, sl in enumerate(slides):
        m = re.search(r'class="(?:s-title|cover-title|sec-title|end-t)[^"]*"[^>]*>(.*?)</', sl)
        t = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else "第 %d 页" % (idx + 1)
        toc.append(t)
    drawer = "".join('<li data-go="%d"><span class="nv-idx">%02d</span><span class="nv-t">%s</span></li>'
                     % (i, i + 1, esc(t)) for i, t in enumerate(toc))

    css = open(os.path.join(ASSETS, "deck.css"), encoding="utf-8").read() + \
        "\n" + open(os.path.join(ASSETS, "deck.extra.css"), encoding="utf-8").read()
    js = open(os.path.join(ASSETS, "deck.js"), encoding="utf-8").read() + \
        "\n" + open(os.path.join(ASSETS, "deck.extra.js"), encoding="utf-8").read()

    title = "%s %s · GESP Python %d 级课件" % (u["id"], u["title"], u.get("level", 1))
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<style>{css}</style>
</head>
<body>
<div class="wrap"><div class="stage" id="stage">
  <div class="bgfx"><div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div><div class="grid-lines"></div></div>
  <div class="topbar"><i id="bar"></i></div>
{''.join(slides)}
  <div class="legend">← → 翻页　·　C 点击翻页开关　·　O 目录　·　F 全屏　·　P 打印　·　拖动圈选不翻页</div>
  <div class="hud">
    <span class="btn" id="btnClick" data-on="1" title="开启 / 关闭点击鼠标切换页面（快捷键 C）">点击翻页 开</span>
    <span class="btn" id="btnNav">目录</span>
    <span class="btn" id="btnFull">全屏</span>
    <span class="pageno"><b id="cur">1</b> / {len(slides)}</span>
  </div>
  <div class="flip-toast" id="flipToast"></div>
  <div class="drawer" id="drawer">
    <div class="drawer-panel">
      <div class="drawer-h">本单元目录 <span id="drawerClose">关闭 ✕</span></div>
      <ul id="drawerList">{drawer}</ul>
    </div>
  </div>
</div></div>
<script>{js}</script>
</body>
</html>'''
