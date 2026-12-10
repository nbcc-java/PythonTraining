#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""投影溢出体检：给每个单元注入测量脚本，用无头 Chrome 取回每页的溢出量。"""
import json, os, re, subprocess, sys, glob, shutil, tempfile, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECKS = os.path.join(ROOT, "out", "decks")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PROBE = """
<script>
window.addEventListener('load', function(){
  var out = [];
  document.querySelectorAll('.slide').forEach(function(s, i){
    var body = s.querySelector('.s-body');
    var over = s.scrollHeight - s.clientHeight;
    var bover = body ? body.scrollHeight - body.clientHeight : 0;
    var title = (s.querySelector('.s-title,.cover-title,.sec-title,.end-t')||{}).textContent||'';
    var inner = '';
    s.querySelectorAll('.quiz,.cb-code,.ct-lines,.tbl-wrap,.q-code').forEach(function(e){
      var d2 = e.scrollHeight - e.clientHeight;
      if(d2 > 2) inner += (e.className.split(' ')[0]) + ':' + d2 + ' ';
    });
    if(over > 2 || bover > 2 || inner) out.push({p:i+1, t:title.trim().slice(0,26), over:over, bover:bover, inner:inner});
  });
  var d = document.createElement('div');
  d.id = 'QAOUT';
  d.textContent = 'QA::' + JSON.stringify(out);
  document.body.appendChild(d);
});
</script>
"""


def probe(path):
    src = open(path, encoding="utf-8").read().replace("</body>", PROBE + "</body>")
    tmp = os.path.join(tempfile.gettempdir(), "qa_probe.html")
    open(tmp, "w", encoding="utf-8").write(src)
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                        "--window-size=1600,900", "--virtual-time-budget=2500", "--dump-dom",
                        "file://" + tmp], capture_output=True, text=True, timeout=90)
    m = re.search(r'QA::(\[.*?\])</div>', r.stdout, re.S)
    if not m:
        return None
    return json.loads(m.group(1).replace("&quot;", '"'))


if __name__ == "__main__":
    files = sorted(glob.glob(os.path.join(DECKS, "*.html")))
    if sys.argv[1:]:
        files = [f for f in files if any(a in os.path.basename(f) for a in sys.argv[1:])]
    total = 0
    for f in files:
        res = probe(f)
        name = os.path.basename(f).split(" ")[0]
        if res is None:
            print("?  %s 测量失败" % name)
            continue
        for r in res:
            total += 1
            print("!  %s p%-2d 溢出 %3dpx %s %s" % (name, r["p"], max(r["over"], r["bover"]), r.get("inner",""), r["t"]))
        if not res:
            print("✓  %s 全部页面无溢出" % name)
    print("---- 合计溢出页：%d" % total)
