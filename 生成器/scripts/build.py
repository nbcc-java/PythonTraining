#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量构建：content/*.json → out/decks/*.html + out/index.html"""
import json, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R

ROOT = R.ROOT
CONTENT = os.path.join(ROOT, "content")
OUT = os.path.join(ROOT, "out")
DECKS = os.path.join(OUT, "decks")

LEVEL_NAME = {1: "一级", 2: "二级", 3: "三级", 4: "四级",
              5: "五级", 6: "六级", 7: "七级", 8: "八级"}
LEVEL_DESC = {
    1: "计算机基础与编程环境 · 变量与数据类型 · 三大结构 · 输入输出 · Turtle 绘图",
    2: "存储与网络 · 流程图 · ASCII 与类型转换 · 多层分支循环 · 数学函数与随机数",
    3: "数据编码与进制 · 位运算 · 字符串处理 · 列表元组字典集合 · 枚举与模拟",
    4: "函数与作用域 · 参数传递 · 复合类型嵌套 · 递推 · 三大排序 · 文件读写与异常",
    5: "初等数论 · 辗转相除 · 素数筛与唯一分解 · 二分查找与二分答案 · 递归分治 · 贪心 · 链表",
    6: "树与二叉树 · 哈夫曼编码 · DFS/BFS · 一维 DP 与 01 背包 · 栈队列 · 面向对象",
    7: "数学库函数 · 二维 DP 与最值优化 · LIS/LCS · 图的遍历与泛洪 · 哈希表",
    8: "计数原理与排列组合 · 杨辉三角 · 倍增法 · 平面几何 · 最小生成树 · 单源最短路 · 时空优化",
}
LEVEL_STAGE = {1: "基础奠基", 2: "基础奠基", 3: "基础奠基", 4: "基础奠基",
               5: "进阶跃升", 6: "进阶跃升", 7: "进阶跃升", 8: "进阶跃升"}
LEVEL_COLOR = {1: ("#12A150", "rgba(18,161,80,.10)", "rgba(18,161,80,.30)"),
               2: ("#C2601A", "rgba(255,138,61,.12)", "rgba(255,138,61,.34)"),
               3: ("#6D4AE0", "rgba(124,92,255,.12)", "rgba(124,92,255,.32)"),
               4: ("#1D6FD0", "rgba(47,107,255,.10)", "rgba(47,107,255,.30)"),
               5: ("#0E8C86", "rgba(15,181,201,.12)", "rgba(15,181,201,.32)"),
               6: ("#B0257A", "rgba(216,64,148,.12)", "rgba(216,64,148,.30)"),
               7: ("#8A6A00", "rgba(191,124,0,.13)", "rgba(191,124,0,.32)"),
               8: ("#A32B2B", "rgba(200,50,50,.11)", "rgba(200,50,50,.30)")}

# ── 每讲对应的实训单元（相对 labs/ 的路径，末级为 .html 文件名，不含扩展名前缀路径）
CHAP = {1: "第1章_一级入门", 2: "第2章_二级进阶", 3: "第3章_三级冲刺", 4: "第4章_四级模块化",
        5: "第5章_五级算法", 6: "第6章_六级数据结构", 7: "第7章_七级图论与DP",
        8: "第8章_八级综合"}
LAB_MAP = {
    "U01": ("1-1", "环境与第一个程序"), "U02": ("1-2", "变量与类型转换"),
    "U03": ("1-3", "运算符与输入输出"), "U04": ("1-4", "分支结构"),
    "U05": ("1-5", "循环与turtle"),
    "U07": ("2-1", "ASCII与编码"), "U08": ("2-2", "多层分支"),
    "U09": ("2-3", "多层循环"), "U10": ("2-4", "数学函数与随机数"),
    "U11": ("3-1", "进制与位运算"), "U12": ("3-1", "进制与位运算"),
    "U13": ("3-2", "字符串处理"), "U14": ("3-3", "列表字典集合"),
    "U15": ("3-4", "枚举与模拟"),
    "U16": ("4-1", "函数封装"), "U17": ("4-2", "作用域与参数传递"),
    "U18": ("4-3", "复合嵌套与递推"), "U19": ("4-4", "排序与文件读写"),
    "U20": ("4-4", "排序与文件读写"),
    "U21": ("5-1", "约分器与素数表"), "U22": ("5-1", "约分器与素数表"),
    "U23": ("5-2", "二分查找与二分答案"), "U24": ("5-3", "递归与归并排序"),
    "U25": ("5-4", "贪心与链表"),
    "U26": ("6-1", "二叉树与三种遍历"), "U27": ("6-2", "哈夫曼编码与格雷码"),
    "U28": ("6-3", "DFS与BFS走迷宫"), "U29": ("6-4", "01背包与栈队列"),
    "U31": ("7-1", "数学库与几何计算"), "U32": ("7-2", "二维DP走格子"),
    "U33": ("7-3", "LIS与LCS"), "U34": ("7-4", "图的遍历与哈希表"),
    "U35": ("7-4", "图的遍历与哈希表"),
    "U36": ("8-1", "排列组合与杨辉三角"), "U37": ("8-2", "倍增与快速幂"),
    "U39": ("8-3", "最小生成树"), "U40": ("8-4", "最短路与效率优化"),
}


def lab_link(uid, lv):
    """返回 (href, 标签, 正文, 是否为空)。无对应实训时指向实训总目录。"""
    if uid in LAB_MAP:
        no, name = LAB_MAP[uid]
        href = "labs/%s/实训%s_%s.html" % (CHAP.get(lv, CHAP[1]), no, name)
        return href, "实训 " + no, name, False
    return "labs/index.html", "实训目录", "本讲以识记为主，去总目录挑", True



def load_units():
    units = []
    for fn in sorted(os.listdir(CONTENT)):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(CONTENT, fn), encoding="utf-8") as f:
            u = json.load(f)
        units.append(u)
    units.sort(key=lambda x: x["id"])
    return units


def file_name(u):
    safe = re.sub(r'[\\/:*?"<>|]', "－", u["title"])
    return "%s %s.html" % (u["id"], safe)


def build(only=None):
    os.makedirs(DECKS, exist_ok=True)
    units = load_units()
    for i, u in enumerate(units):
        if only and u["id"] not in only:
            continue
        nxt = None
        if i + 1 < len(units):
            n = units[i + 1]
            nxt = {"href": urllib.parse.quote(file_name(n)), "title": "%s %s" % (n["id"], n["title"])}
        html = R.build_unit(u, {"level": u.get("level", 1), "next": nxt})
        path = os.path.join(DECKS, file_name(u))
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        print("OK  %-14s %6.1f KB  %d 页" % (u["id"], len(html.encode()) / 1024,
                                             html.count('<section class="slide')))
    return units


def build_index(units):
    css = open(os.path.join(R.ASSETS, "deck.css"), encoding="utf-8").read()
    extra = """
/* —— 总目录页 —— */
body{overflow:auto;display:block}
.page{max-width:1180px;margin:0 auto;padding:34px 26px 70px}
.hero{position:relative;border-radius:26px;padding:38px 40px;overflow:hidden;
  background:linear-gradient(120deg,#0f1e3d,#1d3a78 55%,#0e6f88);color:#fff;
  box-shadow:0 34px 70px -34px rgba(16,34,74,.65)}
.hero::after{content:"";position:absolute;right:-90px;top:-90px;width:320px;height:320px;border-radius:50%;
  background:radial-gradient(circle,rgba(124,92,255,.55),transparent 65%)}
.hero h1{font-size:38px;font-weight:900;letter-spacing:-.01em}
.hero .sub{margin-top:10px;font-size:15px;color:#a9c4e8;line-height:1.8;max-width:760px}
.hero .tags{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}
.hero .tags span{font-size:12.5px;font-weight:700;color:#d6ecff;background:rgba(255,255,255,.1);
  border:1px solid rgba(140,200,235,.35);border-radius:999px;padding:5px 12px}
.bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:26px 0 8px}
.chip{cursor:pointer;font-family:inherit;font-size:13px;font-weight:700;color:#33456b;background:#fff;
  border:1px solid #e0e9fb;border-radius:999px;padding:8px 16px;transition:.18s}
.chip:hover{border-color:#2f6bff;color:#1d46b8}
.chip.on{background:linear-gradient(135deg,#2f6bff,#0fb5c9);color:#fff;border-color:transparent;
  box-shadow:0 12px 26px -16px rgba(47,107,255,.8)}
.search{flex:1;min-width:200px;font-family:inherit;font-size:13.5px;color:#0e1b2e;background:#fff;
  border:1px solid #e0e9fb;border-radius:999px;padding:9px 16px;outline:none}
.search:focus{border-color:#2f6bff;box-shadow:0 0 0 3px rgba(47,107,255,.12)}
.resume{margin-left:auto;font-size:12.5px;color:#5a6c85}
.resume a{color:#1d46b8;font-weight:700;text-decoration:none;border-bottom:1px dashed #9db9ff}
.stage-head{display:flex;align-items:baseline;gap:12px;margin:40px 0 0;padding:13px 20px;border-radius:15px;
  background:linear-gradient(135deg,#edf4ff,#f6faff);border:1px solid #dde9fb}
.stage-head b{font-size:15.5px;font-weight:900;color:#1d46b8;letter-spacing:.02em}
.stage-head span{font-size:12.5px;color:#5a6c85}
.lv-head{display:flex;align-items:baseline;gap:12px;margin:34px 0 14px}
.lv-head h2{font-size:21px;font-weight:900}
.lv-head .d{font-size:12.5px;color:#5a6c85}
.lv-pill{font-size:12px;font-weight:800;border-radius:999px;padding:4px 11px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px}
.uc{display:flex;flex-direction:column;text-decoration:none;color:inherit;background:#fff;border:1px solid #e1e8f4;border-radius:16px;
  padding:20px 20px 18px;position:relative;overflow:hidden;transition:.22s;
  box-shadow:0 14px 32px -24px rgba(20,40,90,.55)}
.uc::before{content:"";position:absolute;left:0;top:0;width:4px;height:100%;background:linear-gradient(180deg,#2f6bff,#0fb5c9)}
.uc:hover{transform:translateY(-4px);border-color:rgba(47,107,255,.4);box-shadow:0 24px 44px -24px rgba(47,107,255,.55)}
.uc .id{font-family:ui-monospace,Menlo,monospace;font-size:11.5px;font-weight:800;color:#2f6bff;letter-spacing:.08em}
.uc .t{font-size:17px;font-weight:800;margin-top:6px;line-height:1.45}
.uc .s{font-size:12.5px;color:#5a6c85;line-height:1.65;margin-top:8px;min-height:42px}
.uc .m{display:flex;gap:10px;align-items:center;margin-top:12px;margin-bottom:13px;font-size:11.5px;color:#8a99b1;
  font-family:ui-monospace,Menlo,monospace}
.uc .m b{color:#0e1b2e}
.uc-hit{position:absolute;inset:0;z-index:1;border-radius:inherit}
.uc-lab{position:relative;z-index:2;display:inline-flex;align-items:center;gap:6px;max-width:100%;
  align-self:flex-start;margin-top:auto;padding:5px 11px 5px 8px;border-radius:999px;text-decoration:none;
  font-size:11.5px;font-weight:700;line-height:1.4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  color:#0A6E52;background:rgba(16,163,110,.10);border:1px solid rgba(16,163,110,.26);transition:.18s}
.uc-lab:hover{background:rgba(16,163,110,.20);border-color:rgba(16,163,110,.48);color:#075540}
.uc-lab .k{flex:none;font-weight:900;letter-spacing:.02em;color:#0A6E52;
  background:#fff;border-radius:999px;padding:1px 7px;font-size:10.5px;border:1px solid rgba(16,163,110,.24)}
.uc-lab .n{overflow:hidden;text-overflow:ellipsis}
.uc-lab.empty{color:#5a6c85;background:#f2f5fb;border-color:#e1e8f4}
.uc-lab.empty:hover{background:#e8eefa;border-color:#cdd9ee;color:#2f4a72}
.uc-lab.empty .k{color:#5a6c85;border-color:#dde5f2}
.foot{margin-top:44px;font-size:12px;color:#8a99b1;line-height:1.9;text-align:center}
.foot a{color:#2f6bff}
@media (max-width:640px){
  .page{padding:18px 14px 50px}.hero{padding:26px 22px;border-radius:20px}.hero h1{font-size:27px}
  .hero .sub{font-size:13px}.cards{grid-template-columns:1fr}
}
"""
    groups = {}
    for u in units:
        groups.setdefault(u.get("level", 1), []).append(u)
    STAGE_TXT = {
        "基础奠基": "一至四级 · 从语法到模块化，打牢编程基本功",
        "进阶跃升": "五至八级 · 数论、数据结构、图论与效率优化",
    }
    sections = []
    last_stage = None
    for lv in range(1, 9):
        arr = groups.get(lv, [])
        if not arr:
            continue
        st = LEVEL_STAGE[lv]
        if st != last_stage:
            sections.append(f'<div class="stage-head"><b>{st}</b><span>{STAGE_TXT[st]}</span></div>')
            last_stage = st
        c, bg, bd = LEVEL_COLOR[lv]
        cards = []
        for u in arr:
            lhref, ltag, lname, lempty = lab_link(u["id"], lv)
            cards.append(f'''<div class="uc" data-lv="{lv}" data-text="{urllib.parse.quote(u["title"] + u.get("subtitle", "") + lname)}">
        <a class="uc-hit" href="decks/{urllib.parse.quote(file_name(u))}" aria-label="打开课件 {u["id"]} {u["title"]}"></a>
        <div class="id">{u["id"]} · Python {lv} 级</div>
        <div class="t">{u["title"]}</div>
        <div class="s">{u.get("subtitle","")}</div>
        <div class="m"><span><b>{len(u.get("slides",[]))+2+(1 if u.get("ideology") else 0)+(1 if u.get("outline") else 0)+2}</b> 页</span><span>·</span><span><b>{u.get("minutes",40)}</b> 分钟</span><span>·</span><span><b>{sum(len(x.get("items",[])) for x in u.get("slides",[]) if x.get("kind")=="quiz")}</b> 道随堂题</span></div>
        <a class="uc-lab{' empty' if lempty else ''}" href="{urllib.parse.quote(lhref, safe="/")}" title="配套实训：{ltag} {lname}"><span class="k">{ltag}</span><span class="n">{lname}</span></a>
      </div>''')
        sections.append(f'''<div class="lv-head" data-lv="{lv}">
      <span class="lv-pill" style="color:{c};background:{bg};border:1px solid {bd}">Python {lv} 级</span>
      <h2>{LEVEL_NAME[lv]} · {len(arr)} 讲</h2>
      <span class="d">{LEVEL_DESC[lv]}</span>
    </div>
    <div class="cards" data-lv="{lv}">{''.join(cards)}</div>''')

    body = f'''<div class="page">
  <div class="hero">
    <h1>Python 编程 · GESP 一至八级课件</h1>
    <p class="sub">{len(units)} 个 40 分钟教学单元，逐条对齐 CCF GESP Python 认证标准一至八级考纲。每讲含：学习目标 → 知识讲解 → 代码执行追踪 → 动手任务 → 随堂检测 → 小结作业 → 权威出处。</p>
    <div class="tags"><span>单选 15×2=30 分</span><span>判断 10×2=20 分</span><span>编程 2×25=50 分</span><span>60 分通过 · 90 分可跳级</span><span>一至四级 120 分钟 · 五至八级 180 分钟</span></div>
    <div class="tags" style="margin-top:10px"><span>← → 翻页</span><span>C 点击翻页开关</span><span>O 目录</span><span>F 全屏</span><span>P 打印</span></div>
  </div>
  <div class="bar">
    <button type="button" class="chip on" data-f="0">全部 {len(units)} 讲</button>
    {''.join(f'<button type="button" class="chip" data-f="{lv}">{LEVEL_NAME[lv]}</button>' for lv in range(1, 9) if groups.get(lv))}
    <input class="search" id="q" placeholder="搜索知识点，如：排序、gcd、二分、DFS、背包、最短路…">
    <span class="resume" id="resume"></span>
  </div>
  {''.join(sections)}
  <p class="foot">考点口径：CCF《编程能力等级认证 C++&amp;Python 认证标准》一级～八级 | 语言参考：Python 官方文档 docs.python.org、菜鸟教程 runoob.com<br>
  编撰：郑哲 · 2026 年 12 月 · 建议配合《<a href="labs/index.html">Python 编程实训手册（GESP 一至八级）</a>》边学边练</p>
</div>
<script>
(function(){{
  var chips=[].slice.call(document.querySelectorAll('.chip'));
  var q=document.getElementById('q');
  var lvFilter=0;
  function apply(){{
    var kw=(q.value||'').trim().toLowerCase();
    document.querySelectorAll('.uc').forEach(function(c){{
      var lv=+c.dataset.lv;
      var txt=decodeURIComponent(c.dataset.text||'').toLowerCase()+c.textContent.toLowerCase();
      var ok=(!lvFilter||lv===lvFilter) && (!kw||txt.indexOf(kw)>=0);
      c.style.display=ok?'':'none';
    }});
    document.querySelectorAll('.lv-head').forEach(function(h){{
      var lv=+h.dataset.lv, any=false;
      document.querySelectorAll('.uc[data-lv="'+lv+'"]').forEach(function(c){{ if(c.style.display!=='none') any=true; }});
      h.style.display=any?'':'none';
      var box=document.querySelector('.cards[data-lv="'+lv+'"]');
      if(box) box.style.display=any?'':'none';
    }});
  }}
  chips.forEach(function(b){{ b.addEventListener('click',function(){{
    chips.forEach(function(x){{x.classList.remove('on');}}); b.classList.add('on');
    lvFilter=+b.dataset.f; apply();
  }});}});
  q.addEventListener('input',apply);
  var last=null; try{{ last=localStorage.getItem('gesp_last'); }}catch(e){{}}
  if(last){{ var p=last.split('|'); var el=document.getElementById('resume');
    el.innerHTML='继续上次：<a href="decks/'+encodeURIComponent(p[0])+'">'+p[1]+'</a>'; }}
}})();
</script>'''
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Python 编程 · GESP 一至八级课件 · 总目录</title>
<style>{css}{extra}</style>
</head>
<body>
{body}
</body>
</html>'''
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("OK  index.html  %d 讲" % len(units))


if __name__ == "__main__":
    only = set(sys.argv[1:]) or None
    units = build(only)
    if not only:
        build_index(units)
