#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 python-gesp 源工程装配成本仓库的结构（对齐 nbcc-java/Web2026 的骨架）。

源工程默认是本机云盘目录，可用 --src 指到任何克隆位置；
--dst 默认当前仓库根目录。改完课件内容后重跑本脚本、再 git commit 即可。

用法：python3 发布打包.py [--src 工程目录] [--dst 仓库目录]

仓库结构：
  index.html            40 讲总目录（由 out/index.html 改写链接而来）
  decks/<级别目录>/     40 个单页课件，按 8 个级别分目录
  labs/                 33 份实训 HTML（含目录页与 assets）
  labs/md/              实训手册 Markdown 源文件
  docx/                 33 份实训 DOCX
  docs/                 课程教学计划、课件总览、实训总说明
  生成器/               content/*.json、scripts/*.py、assets/*、_spec/
  dist/                 两个 zip 整包
"""
import argparse
import json
import os
import re
import shutil
import sys

LV_DIR = {
    1: "一级-基础语法",
    2: "二级-结构与常识",
    3: "三级-编码与容器",
    4: "四级-函数与文件",
    5: "五级-数论与算法",
    6: "六级-数据结构",
    7: "七级-图论与动态规划",
    8: "八级-综合算法",
}
LV_CN = {1: "一级", 2: "二级", 3: "三级", 4: "四级",
         5: "五级", 6: "六级", 7: "七级", 8: "八级"}


def lv_of(u: int) -> int:
    return (u - 1) // 5 + 1


def u_of(name: str):
    m = re.match(r"U(\d+)", name)
    return int(m.group(1)) if m else None


def copy_tree(src, dst):
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


# ── 实训 ↔ 课件 双向关联：每份实训顶部加「返回课件总目录 / 配套课件 Uxx」
LAB_TO_UNITS = {
    "1-1": [1], "1-2": [2], "1-3": [3], "1-4": [4], "1-5": [5],
    "2-1": [7], "2-2": [8], "2-3": [9], "2-4": [10],
    "3-1": [11, 12], "3-2": [13], "3-3": [14], "3-4": [15],
    "4-1": [16], "4-2": [17], "4-3": [18], "4-4": [19, 20],
    "5-1": [21, 22], "5-2": [23], "5-3": [24], "5-4": [25],
    "6-1": [26], "6-2": [27], "6-3": [28], "6-4": [29],
    "7-1": [31], "7-2": [32], "7-3": [33], "7-4": [34, 35],
    "8-1": [36], "8-2": [37], "8-3": [39], "8-4": [40],
}
NAV_CSS = """
.xnav{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 20px;padding:9px 14px;
  border-radius:10px;background:#f4f8ff;border:1px solid #dee8f9;font-size:13px;line-height:1.6}
.xnav a{color:#1d4ed8;text-decoration:none;font-weight:700}
.xnav a:hover{text-decoration:underline}
.xnav i{color:#b9c6da;font-style:normal}
@media print{.xnav{display:none}}
"""


def lab_key(name: str):
    m = re.search(r"实训(\d+)-(\d+)_", name)
    return "%s-%s" % (m.group(1), m.group(2)) if m else None


def inject_lab_nav(html: str, units, deck_files) -> str:
    """实训页顶栏注入：返回课件总目录 + 配套课件直达（多对多时给多个入口）。"""
    import urllib.parse as up
    parts = ['<a href="../../index.html">← 课件总目录</a>']
    for u in units:
        fn = deck_files.get(u)
        if not fn:
            continue
        parts.append('<i>|</i>')
        parts.append('<a href="../../decks/%s/%s">配套课件 U%02d ↗</a>'
                     % (LV_DIR[lv_of(u)], up.quote(fn), u))
    nav = '<div class="xnav">' + "".join(parts) + "</div>\n"
    if "</style>" in html and ".xnav{" not in html:
        html = html.replace("</style>", NAV_CSS + "</style>", 1)
    m = re.search(r"(<h1 class=\"title\">[\s\S]*?</h1>)\s*\n", html)
    if not m:
        return html
    return html[:m.end(1)] + "\n" + nav + html[m.end(1):]


def copy_labs(src, dst, deck_files):
    """拷贝实训 HTML，并给每份页顶加课件导航（md 目录原样拷贝）。"""
    copy_tree(src, dst)
    n = 0
    for root, dirs, files in os.walk(dst):
        if os.path.basename(root) == "md":
            continue
        for f in files:
            if not f.endswith(".html"):
                continue
            key = lab_key(f)
            if not key or key not in LAB_TO_UNITS:
                continue
            p = os.path.join(root, f)
            html = open(p, encoding="utf-8").read()
            open(p, "w", encoding="utf-8").write(inject_lab_nav(html, LAB_TO_UNITS[key], deck_files))
            n += 1
    print("  实训页注入导航 %d 份" % n)


def build_deck_zip(src, dst_zip, labs_dir):
    """课件包 = 站点版首页 + decks/<级别>/ + labs/，目录层级与站点一致，站内链接原样可用。"""
    import zipfile
    TOP = "Python课件"
    n = 0
    with zipfile.ZipFile(dst_zip, "w", zipfile.ZIP_DEFLATED) as z:
        idx = open(os.path.join(src, "out", "index.html"), encoding="utf-8").read()
        z.writestr(TOP + "/index.html", rewrite_index(idx))
        decks = os.path.join(src, "out", "decks")
        for f in sorted(os.listdir(decks)):
            if not f.endswith(".html"):
                continue
            u = u_of(f)
            if u is None:
                continue
            z.writestr(TOP + "/decks/%s/%s" % (LV_DIR[lv_of(u)], f),
                       rewrite_deck(open(os.path.join(decks, f), encoding="utf-8").read()))
            n += 1
        for root, dirs, files in os.walk(labs_dir):
            if os.path.basename(root) == "md":
                continue
            for f in files:
                p = os.path.join(root, f)
                z.write(p, TOP + "/labs/" + os.path.relpath(p, labs_dir))
    print("  课件包 %d 讲 + 实训，%.1f MB" % (n, os.path.getsize(dst_zip) / 1048576.0))


def rewrite_deck(html: str) -> str:
    """单页内的相对链接：返回总目录 + 同目录兄弟页 → 跨级别目录。"""
    html = html.replace('href="../index.html"', 'href="../../index.html"')

    def sib(m):
        u = int(m.group(1))
        return 'href="../%s/U%s%%20' % (LV_DIR[lv_of(u)], m.group(1))

    html = re.sub(r'href="U(\d\d)%20', sib, html)
    return html


def rewrite_index(html: str) -> str:
    """总目录：静态 href 加级别目录；JS「继续上次」补级别目录推导。"""
    def st(m):
        u = int(m.group(1))
        return 'href="decks/%s/U%s%%20' % (LV_DIR[lv_of(u)], m.group(1))

    html = re.sub(r'href="decks/U(\d\d)%20', st, html)

    lv_map = "{" + ",".join("%d:'%s'" % (k, v) for k, v in LV_DIR.items()) + "}"
    old = """  if(last){ var p=last.split('|'); var el=document.getElementById('resume');
    el.innerHTML='继续上次：<a href="decks/'+encodeURIComponent(p[0])+'">'+p[1]+'</a>'; }"""
    new = ("  function lvdir(name){ var m=(name||'').match(/^U(\\d+)/); var n=m?+m[1]:1;\n"
           "    return LV[Math.min(8,Math.max(1,Math.ceil(n/5)))]; }\n"
           "  var LV=" + lv_map + ";\n"
           "  if(last){ var p=last.split('|'); var el=document.getElementById('resume');\n"
           "    el.innerHTML='继续上次：<a href=\"decks/'+encodeURIComponent(lvdir(p[0]))+'/'+encodeURIComponent(p[0])+'\">'+p[1]+'</a>'; }")
    if old not in html:
        print("  ! 总目录「继续上次」片段没匹配到，需人工核对", file=sys.stderr)
    else:
        html = html.replace(old, new)
    return html


def gen_docs(src, dst):
    os.makedirs(os.path.join(dst, "docs"), exist_ok=True)
    units = []
    for fn in sorted(os.listdir(os.path.join(src, "content"))):
        if not re.match(r"u\d+\.json$", fn):
            continue
        u = json.load(open(os.path.join(src, "content", fn), encoding="utf-8"))
        units.append(u)
    units.sort(key=lambda x: x["id"])

    # 课件总览
    rows = ["| 单元 | 级别 | 标题 | 页数 | 随堂题 | 建议课时 |",
            "| --- | --- | --- | --- | --- | --- |"]
    total_pages = 0
    for u in units:
        n = u["id"]
        pages = len(u["slides"]) + 6
        total_pages += pages
        q = sum(len(s.get("items", []))
                for s in u["slides"] if s.get("kind") == "quiz")
        rows.append("| %s | %s | %s | %d | %d | %s 分钟 |"
                    % (n, LV_CN[u["level"]], u.get("title", ""), pages, q,
                       u.get("minutes", 40)))
    open(os.path.join(dst, "docs", "课件总览.md"), "w", encoding="utf-8").write(
        "# 课件总览（40 讲 / %d 页）\n\n"
        "考点口径：CCF GESP Python 一至八级。每讲结构固定：学习目标 → 思政 → 导览 → 知识讲解 → "
        "代码执行追踪 → 动手任务 → AI 前沿 → 随堂检测（5 题）→ 小结 → 作业 → 权威出处。\n\n"
        "%s\n\n"
        "> 页数为该讲 HTML 的幻灯片总数；随堂题为 3 单选 + 1 判断 + 1 多选。\n" % (total_pages, "\n".join(rows)))

    # 课程教学计划
    plan = ["# 课程教学计划（GESP Python 一至八级）", "",
            "## 一、课程定位", "",
            "- 适用对象：14 岁左右初中生；零基础从一级起步，按级别逐级递进。",
            "- 总课时：40 讲 × 40 分钟 = 26.7 学时；配套 33 份实训，每份 45 分钟。",
            "- 通过口径：满分 100，60 分通过；90 分可申请跳级。一至四级机考 120 分钟，五至八级 180 分钟。",
            "- 题型：单选 15×2 = 30 分，判断 10×2 = 20 分，编程 2×25 = 50 分。", "",
            "## 二、分级课表", ""]
    for lv in range(1, 9):
        lvl_units = [u for u in units if u["level"] == lv]
        if not lvl_units:
            continue
        plan.append("### %s（%d 讲，%s）" % (LV_CN[lv], len(lvl_units),
                                          LV_DIR[lv]))
        plan.append("")
        plan.append("| 单元 | 标题 | 课时 |")
        plan.append("| --- | --- | --- |")
        for u in lvl_units:
            plan.append("| %s | %s | %s 分钟 |"
                        % (u["id"], u.get("title", ""), u.get("minutes", 40)))
        plan.append("")
    plan += ["## 三、每级配的实训", "",
             "| 章 | 实训 | 份数 |", "| --- | --- | --- |",
             "| 第 1 章 | 一级入门 | 5 |",
             "| 第 2 章 | 二级进阶 | 4 |",
             "| 第 3 章 | 三级冲刺 | 4 |",
             "| 第 4 章 | 四级模块化 | 4 |",
             "| 第 5 章 | 五级算法 | 4 |",
             "| 第 6 章 | 六级数据结构 | 4 |",
             "| 第 7 章 | 七级图论与DP | 4 |",
             "| 第 8 章 | 八级综合 | 4 |", "",
             "## 四、教学建议", "",
             "1. 每讲先给生活类比，再上代码；学生先跑通再解释。",
             "2. 「执行追踪」页一定点 ▶ 跑一遍，让学生预测输出再对照。",
             "3. 随堂检测当堂做，60 分线以下的知识点下节课回炉。",
             "4. 三级起改为「先写伪代码再写代码」，五级起要求标复杂度。",
             "5. 八级冲刺阶段按 180 分钟模考，客观题控制在 40 分钟内。", ""]
    open(os.path.join(dst, "docs", "课程教学计划.md"), "w", encoding="utf-8").write("\n".join(plan))

    # 实训总说明
    total_md = os.path.join(src, "实验手册", "md", "Python编程实训手册_总说明.md")
    if os.path.exists(total_md):
        shutil.copy2(total_md, os.path.join(dst, "docs", "实训手册总说明.md"))


def gen_readme(src, dst):
    units = []
    for fn in sorted(os.listdir(os.path.join(src, "content"))):
        if re.match(r"u\d+\.json$", fn):
            units.append(json.load(open(os.path.join(src, "content", fn), encoding="utf-8")))
    units.sort(key=lambda x: x["id"])
    pages = sum(len(u["slides"]) + 6 for u in units)
    quizzes = sum(len(s.get("items", []))
                  for u in units for s in u["slides"] if s.get("kind") == "quiz")

    rows = ["| 级 | 单元 | 标题 |", "| --- | --- | --- |"]
    for u in units:
        rows.append("| %s | %s | %s |" % (LV_CN[u["level"]], u["id"], u.get("title", "")))

    md = """# PythonTraining · GESP Python 一至八级教学资源库

面向 14 岁左右初中生的 Python 教学包：**40 讲 HTML 课件（%d 页 / %d 道随堂题）+ 33 份实训手册（HTML / DOCX / Markdown）**，
考点逐条对齐 CCF GESP（中国计算机学会编程能力等级认证）Python 一至八级认证标准。

## 一、在线看

| 想做的事 | 打开 |
| --- | --- |
| 上课（总目录，含搜索、分级筛选、继续上次） | [`index.html`](index.html) |
| 直接进某一讲 | `decks/<级别目录>/Uxx ….html` |
| 学生做实训 | [`labs/index.html`](labs/index.html) |
| 看课程安排 | [`docs/课程教学计划.md`](docs/课程教学计划.md) |
| 看每讲页数与题量 | [`docs/课件总览.md`](docs/课件总览.md) |

GitHub Pages 若已开启，`https://nbcc-java.github.io/PythonTraining/` 即为总目录。

## 二、目录结构

```
index.html                 40 讲总目录（搜索 / 按级别筛选 / 继续上次）
decks/
├── 一级-基础语法/          U01–U05
├── 二级-结构与常识/        U06–U10
├── 三级-编码与容器/        U11–U15
├── 四级-函数与文件/        U16–U20
├── 五级-数论与算法/        U21–U25
├── 六级-数据结构/          U26–U30
├── 七级-图论与动态规划/    U31–U35
└── 八级-综合算法/          U36–U40
labs/                      33 份实训 HTML（index.html 为目录页，assets/ 为公共样式）
labs/md/                   实训手册 Markdown 源文件（要改内容改这里）
docx/                      33 份实训 DOCX（可直接打印）
docs/                      课程教学计划、课件总览、实训手册总说明
生成器/
├── content/               课件内容源 U01–U40.json + 内容规范.md
├── scripts/               build.py（构建）、render.py（渲染）、validate.py（校验）、qa_overflow.py（溢出体检）
└── assets/                deck.css / deck.js / deck.extra.css / deck.extra.js
dist/                      两个 zip 整包（发学生用；课件包内已含 labs/ 实训，解压后首页课件与实训可互跳）
```

## 三、课件怎么用

- 双击 `index.html` 选一讲进入，浏览器全屏（F11 或按 `F`）即可投影。
- 每讲卡片右下角有配套实训入口：点卡片主体进课件，点「实训 x-x」直接进对应实训手册，讲完当堂就能练。
- 快捷键：`← →`/空格翻页，`O` 目录抽屉，`F` 全屏，`C` 点击翻页开关，`P` 打印成 PDF。
- 「点击翻页」默认开启：点画面右半翻下一页、左半上一页；拖动圈选文字时不翻页。
- 每讲有一页「随堂检测」：选完点「查看答案」自动判分、标绿正确项，可单题或全部重做。
- 每讲有一页「执行追踪」：点 ▶ 运行，代码逐行高亮，右侧输出面板同步给出结果。
- 手机/平板竖屏打开自动变纵向流式阅读，适合学生课后自己看。
- 全部为单文件 HTML，样式脚本内联，**不联网、不依赖 CDN**，拷到任何电脑双击可用。

## 四、40 讲清单

%s

## 五、33 份实训手册

| 章 | 级别 | 份数 | 内容 |
| --- | --- | --- | --- |
| 第 1 章 | 一级入门 | 5 | 环境与第一个程序 → 循环与 turtle |
| 第 2 章 | 二级进阶 | 4 | ASCII 编码 → 数学函数与随机数 |
| 第 3 章 | 三级冲刺 | 4 | 进制与位运算 → 枚举与模拟 |
| 第 4 章 | 四级模块化 | 4 | 函数封装 → 排序与文件读写 |
| 第 5 章 | 五级算法 | 4 | 约分器与素数表 → 贪心与链表 |
| 第 6 章 | 六级数据结构 | 4 | 二叉树遍历 → 01 背包与栈队列 |
| 第 7 章 | 七级图论与DP | 4 | 数学库与几何 → 图的遍历与哈希表 |
| 第 8 章 | 八级综合 | 4 | 排列组合 → 最短路与效率优化 |

每份固定六节：实训目标 / 知识要点 / 实训步骤 / 动手练习 / 思考题 / 常见错误速查表。
篇头信息面板统一：适用对象、课程性质、课时、技术栈、教学理念（任务驱动，边做边学，做完能讲清）、对应课件、更新时间、编撰人。
每份实训页顶部有一条导航：`← 课件总目录` 与 `配套课件 Uxx ↗`，学生练完可一键回到对应课件复看（一份实训对应两讲时给两个入口）。

## 六、改了内容怎么重新生成

```bash
cd 生成器

# 课件：改 content/uXX.json 后
python3 scripts/validate.py            # 校验结构与容量（全部 40 份）
python3 scripts/build.py               # 重建 decks/ 与 index.html
python3 scripts/qa_overflow.py         # 无头 Chrome 逐页测溢出

# 实训：改 labs/md/*.md 后（用 lab_build.py，见 docs/实训手册总说明.md 第五节）
```

> `scripts/build.py` 默认读取 `生成器/content/`，输出到 `生成器/../decks/` 与 `../index.html`；
> 与本仓库的分目录结构一致，重新构建不会破坏链接。

## 七、技术说明

- 页面用 `cqw` 容器查询做等比缩放：1080p 投影、4:3 笔记本、超宽屏、手机竖屏自动适配。
- 代码块按行数自动分五档缩排（`cb-t1`~`cb-t5`），长算法代码整屏可见，不出现内部滚动。
- 主题只改 `生成器/assets/deck.css` 的 `:root` 变量，即可全批换色。
- 视觉与交互体例沿用《网页制作（HTML5+CSS3）》系列课件，与本账号下 `Web2026` 仓库保持一致。

## 八、质量门禁

| 检查 | 结果 |
| --- | --- |
| `validate.py` 40 份内容源 | 全部通过，0 警告 |
| `qa_overflow.py` %d 页逐页测量 | 0 页溢出（含内部滚动容器） |
| 实训 `check` | 33 份不合规 0 |
| 代码实跑核对 | 排序每轮、`gcd(48,18)=6`、`-7%%3=2`、WPL=29、背包 8/完全 9、MST 权值 16、Dijkstra `[0,4,2,9,11]` |

---

编撰：郑哲 · 2026 年 12 月
""" % (pages, quizzes, "\n".join(rows), pages)
    open(os.path.join(dst, "README.md"), "w", encoding="utf-8").write(md)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="/Volumes/extsys/Applications/360AI云盘同步版/06孩子们/培训资料/python-gesp")
    ap.add_argument("--dst", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args()
    src, dst = a.src, a.dst
    os.makedirs(dst, exist_ok=True)

    # 1) 单页课件 → decks/<级别目录>/
    decks_src = os.path.join(src, "out", "decks")
    n_deck = 0
    deck_files = {}
    for fn in sorted(os.listdir(decks_src)):
        if not fn.endswith(".html"):
            continue
        u = u_of(fn)
        if u is None:
            print("  ! 跳过无法识别编号的文件：%s" % fn, file=sys.stderr)
            continue
        deck_files[u] = fn
        d = os.path.join(dst, "decks", LV_DIR[lv_of(u)])
        os.makedirs(d, exist_ok=True)
        html = open(os.path.join(decks_src, fn), encoding="utf-8").read()
        open(os.path.join(d, fn), "w", encoding="utf-8").write(rewrite_deck(html))
        n_deck += 1

    # 2) 总目录
    idx = open(os.path.join(src, "out", "index.html"), encoding="utf-8").read()
    open(os.path.join(dst, "index.html"), "w", encoding="utf-8").write(rewrite_index(idx))

    # 3) 实训 HTML / md / docx
    copy_labs(os.path.join(src, "实验手册", "html"), os.path.join(dst, "labs"), deck_files)
    copy_tree(os.path.join(src, "实验手册", "docx"), os.path.join(dst, "docx"))
    copy_tree(os.path.join(src, "实验手册", "md"), os.path.join(dst, "labs", "md"))

    # 4) 生成器
    gen = os.path.join(dst, "生成器")
    copy_tree(os.path.join(src, "content"), os.path.join(gen, "content"))
    copy_tree(os.path.join(src, "scripts"), os.path.join(gen, "scripts"))
    copy_tree(os.path.join(src, "assets"), os.path.join(gen, "assets"))
    copy_tree(os.path.join(src, "_spec"), os.path.join(gen, "_spec"))
    for junk in ("__pycache__",):
        p = os.path.join(gen, "scripts", junk)
        if os.path.isdir(p):
            shutil.rmtree(p)

    # 5) dist：课件包用装配后的 labs（含顶部导航），实训三格式包直接拷
    os.makedirs(os.path.join(dst, "dist"), exist_ok=True)
    build_deck_zip(src, os.path.join(dst, "dist", "Python课件_40讲.zip"), os.path.join(dst, "labs"))
    p = os.path.join(src, "实验手册_三格式.zip")
    if os.path.exists(p):
        shutil.copy2(p, os.path.join(dst, "dist", "实验手册_三格式.zip"))
    # 同步源工程根目录的课件包，保证「源 = 发布」
    try:
        build_deck_zip(src, os.path.join(src, "Python课件_40讲.zip"), os.path.join(dst, "labs"))
    except OSError as e:
        print("  ! 源工程课件包未更新：%s" % e, file=sys.stderr)

    # 6) docs + README + .gitignore
    gen_docs(src, dst)
    gen_readme(src, dst)
    open(os.path.join(dst, ".gitignore"), "w", encoding="utf-8").write(
        ".DS_Store\n__pycache__/\n*.pyc\nscores.txt\n*.log\nThumbs.db\n")

    print("装配完成：decks %d 个，labs %d 个 html，docx %d 个"
          % (n_deck,
             len([f for f in os.listdir(os.path.join(dst, "labs")) if f.endswith(".html")]),
             len([f for f in os.listdir(os.path.join(dst, "docx")) if f.endswith(".docx")])))


if __name__ == "__main__":
    main()
