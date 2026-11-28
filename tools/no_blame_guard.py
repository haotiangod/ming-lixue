#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""禁止揣测用户测试条件（AGENTS.md §19，2026-11-28 用户命令）。

用法：
    python tools/no_blame_guard.py --check <草稿文件或文本文件>
    python tools/no_blame_guard.py --check-text "待检查文本"

命中 tools/no_blame_terms.txt 任一词 -> 打印命中位置并 exit 2。
词表按行维护，一行一个词。
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TERMS = os.path.join(ROOT, "tools", "no_blame_terms.txt")


def load_terms():
    if not os.path.exists(TERMS):
        return []
    with open(TERMS, encoding="utf-8") as f:
        return [x.strip() for x in f if x.strip() and not x.startswith("#")]


def check(text):
    hits = []
    for t in load_terms():
        i = text.find(t)
        if i >= 0:
            hits.append((t, text[max(0, i - 20):i + len(t) + 20].replace("\n", " ")))
    return hits


def main(argv):
    terms = load_terms()
    if not terms:
        print("词表为空：", TERMS)
        return 1
    text = ""
    if "--check" in argv:
        p = argv[argv.index("--check") + 1]
        text = open(p, encoding="utf-8", errors="ignore").read()
    elif "--check-text" in argv:
        text = argv[argv.index("--check-text") + 1]
    else:
        print(__doc__)
        return 0
    hits = check(text)
    if hits:
        print("拒绝：命中「揣测用户测试条件」禁用句式 %d 处：" % len(hits))
        for t, ctx in hits[:10]:
            print("  [%s] …%s…" % (t, ctx))
        print("按 AGENTS.md §19：失败只查代码/文件/日志，不质疑用户测试条件。")
        return 2
    print("禁用句式检查：通过")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
