#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""点名参考源守卫（AGENTS.md §18，2026-11-27 用户命令）。

用法：
    python tools/ref_guard.py record --asked "天朝日不落" [--read "<路径或URL>"] [--alias "天朝日不落=1728520255"]
    python tools/ref_guard.py check        # 提交前调用：有未读的点名源则 exit 2
    python tools/ref_guard.py clear        # 新一轮开始时清空

状态文件：.git/ref_asked.json（本地、不进仓）。
机制：用户点名的源必须先记录「已读」才算覆盖；可登记别名把点名词
映射到实际文件路径/工坊 id（如 天朝日不落 -> 1728520255）。
记录真伪由当轮 TRACE 的「核查①（先例）」承担，命令可复跑。
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, ".git", "ref_asked.json")


def load():
    if not os.path.exists(STATE):
        return {"asked": [], "read": [], "aliases": {}}
    try:
        with open(STATE, encoding="utf-8") as f:
            d = json.load(f)
        d.setdefault("asked", [])
        d.setdefault("read", [])
        d.setdefault("aliases", {})
        return d
    except Exception:
        return {"asked": [], "read": [], "aliases": {}}


def save(d):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def terms_for(asked, aliases):
    """把点名词展开成它自身 + 别名关键词。"""
    ts = [asked]
    a = aliases.get(asked)
    if a:
        ts.extend(x for x in a.split(",") if x)
    return ts


def main(argv):
    if not argv:
        print(__doc__)
        return 0
    cmd = argv[0]
    d = load()
    if cmd == "record":
        opts = {}
        for i in range(1, len(argv) - 1):
            if argv[i].startswith("--"):
                opts[argv[i][2:]] = argv[i + 1]
        changed = False
        asked = opts.get("asked")
        if asked and asked not in d["asked"]:
            d["asked"].append(asked)
            changed = True
        read = opts.get("read")
        if read and read not in d["read"]:
            d["read"].append(read)
            changed = True
        alias = opts.get("alias")
        if alias and "=" in alias:
            k, v = alias.split("=", 1)
            if d["aliases"].get(k) != v:
                d["aliases"][k] = v
                changed = True
        if changed:
            save(d)
        print("点名源:", d["asked"])
        print("已读源:", d["read"])
        print("别名:", d["aliases"])
        return 0
    if cmd == "check":
        missing = []
        for asked in d["asked"]:
            keys = terms_for(asked, d["aliases"])
            if not any(any(k in r or r in k for k in keys) for r in d["read"]):
                missing.append(asked)
        if missing:
            print("拒绝：以下点名参考源本轮未记录读取：", ", ".join(missing))
            print("先读原件，再 ref_guard.py record --read <路径或URL>；"
                  "若路径不含点名词，用 --alias '点名词=路径关键词' 登记。")
            return 2
        print("参考源守卫：通过（点名 %d 项，均已登记读取）" % len(d["asked"]))
        return 0
    if cmd == "clear":
        save({"asked": [], "read": [], "aliases": {}})
        print("已清空点名源记录")
        return 0
    print("未知命令:", cmd)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
