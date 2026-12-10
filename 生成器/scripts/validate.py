#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 content/*.json 的结构与容量，防止溢出与错题。"""
import json, os, re, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = {"section", "bullets", "cards", "table", "compare", "codebullets", "code",
         "codetrace", "task", "steps", "flow", "ai", "quiz", "summary", "homework"}
REQ = ["id", "level", "title", "kicker", "subtitle", "pills", "objectives", "outline", "slides", "refs"]
LIMIT = {"bullets": 8, "table": 9, "compare": 5, "cards": 6, "task": 7, "steps": 5, "flow": 5}


def plain(s):
    return re.sub(r"<[^>]+>", "", str(s))


def check(path):
    errs, warns = [], []
    try:
        u = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        return ["JSON 解析失败: %s" % e], []
    for k in REQ:
        if k not in u:
            errs.append("缺少字段 %s" % k)
    if errs:
        return errs, warns
    if not re.match(r"^U\d\d$", u["id"]):
        errs.append("id 应为 U01 形式")
    n = len(u.get("slides", []))
    if not (18 <= n <= 32):
        errs.append("slide 数量 %d 不在 18~32" % n)
    for sl in u["slides"]:
        k = sl.get("kind")
        if k not in KINDS:
            errs.append("未知 kind: %s" % k)
            continue
        if k == "quiz":
            for q in sl.get("items", []):
                t = q.get("type", "single")
                a = q.get("answer", "")
                opts = q.get("opts") or (["正确", "错误"] if t == "judge" else [])
                if t == "judge" and a not in ("A", "B"):
                    errs.append("判断题答案须为 A/B：%s" % plain(q.get("q", ""))[:24])
                if t == "single" and (len(a) != 1 or "ABCDE".index(a[0]) >= len(opts)):
                    errs.append("单选答案越界：%s" % plain(q.get("q", ""))[:24])
                if t == "multi":
                    if len(a) < 2 or any(c not in "ABCDE"[:len(opts)] for c in a):
                        errs.append("多选答案越界：%s" % plain(q.get("q", ""))[:24])
                if len(opts) not in (2, 4):
                    errs.append("选项数量应为 2 或 4：%s" % plain(q.get("q", ""))[:24])
                if not q.get("tip"):
                    warns.append("题目缺少解析：%s" % plain(q.get("q", ""))[:24])
        if k == "codetrace":
            code_lines = len(str(sl.get("code", "")).split("\n"))
            for t in sl.get("trace", []):
                if not (1 <= t.get("line", 0) <= code_lines):
                    errs.append("trace.line 越界：%s" % t)
        for key, lim in LIMIT.items():
            if k == key:
                field = {"bullets": "items", "table": "rows", "compare": None}.get(key)
                if key == "compare":
                    for side in ("a", "b"):
                        if len(sl.get(side, {}).get("items", [])) > lim:
                            warns.append("compare.%s 条目超过 %d" % (side, lim))
                elif key == "cards":
                    if len(sl.get("cards", [])) > lim:
                        warns.append("cards 超过 %d 张" % lim)
                elif key == "task":
                    if len(sl.get("steps", [])) > lim:
                        warns.append("task 步骤超过 %d 步" % lim)
                elif key == "steps":
                    if len(sl.get("steps", [])) > lim:
                        warns.append("steps 超过 %d 步" % lim)
                elif key == "flow":
                    if len(sl.get("flows", [])) > lim:
                        warns.append("flow 超过 %d 个" % lim)
                elif field and len(sl.get(field, [])) > lim:
                    warns.append("%s.%s 超过 %d" % (key, field, lim))
        # 文字容量粗估
        for key in ("title", "sub", "goal", "text"):
            v = plain(sl.get(key, ""))
            if len(v) > (34 if key in ("title",) else 60 if key == "sub" else 110):
                warns.append("[%s] %s 偏长(%d字)：%s" % (k, key, len(v), v[:20]))
    ids = [s.get("kind") for s in u["slides"]]
    for must in ("quiz", "summary", "homework", "ai"):
        if must not in ids:
            warns.append("缺少 %s 页" % must)
    return errs, warns


if __name__ == "__main__":
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, "content", "*.json")))
    bad = 0
    for f in files:
        errs, warns = check(f)
        name = os.path.basename(f)
        if errs:
            bad += 1
            print("✗ %s" % name)
            for e in errs:
                print("   - " + e)
        else:
            print("✓ %s  (%d 页, %d 条提示)" % (name, len(json.load(open(f, encoding='utf-8'))["slides"]), len(warns)))
        for w in warns[:8]:
            print("   · " + w)
    sys.exit(1 if bad else 0)
