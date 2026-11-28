#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""以原版 common/countries/Ming.txt 为底，替换两个随机名池为天朝日不落的方向。

用户 2026-11-28 指令：「先只做大明」「不要学补充包，补充包的姓有问题，姓在名后，
天朝日不落和风云 2000 年才是我们的方向」，并选定来源为天朝日不落（1728520255）。

做法（机械替换，不手写字节）：
  1. 读原版 Ming.txt 全部字节做底，保留除 monarch_names / leader_names 之外的所有字段；
  2. 从天朝 1728520255 的 Ming.txt 抽出 monarch_names 与 leader_names 两个完整块
     （monarch_names 370 条中文纯名；leader_names 245 条带 0xBF 姓在前）；
  3. 用天朝块替换原版同名块，写出 src/state/common/countries/Ming.txt。

不夹带天朝特有的 army_names / fleet_names，也不改 revolutionary_colors 等原版字段。
产物是已编码字节文件（含 0x10..0x13/0xBF），build_module.py 的 encode_marked
见到没有 «» 标记会原样复制到 mod/。
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EU4 = "C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis IV"
TIANCHAO = "C:/Program Files (x86)/Steam/steamapps/workshop/content/236850/1728520255"
SRC_OUT = os.path.join(ROOT, "src", "state", "common", "countries", "Ming.txt")
POOLS = (b"monarch_names", b"leader_names")


def read(path):
    with open(path, "rb") as f:
        return f.read()


def pool_span(data, key):
    """返回 (start, end) 覆盖 `key = { ... }` 整块（含 key 起始到匹配的右花括号）。"""
    s = data.find(key)
    if s < 0:
        raise SystemExit("找不到池: %r" % key)
    b = data.find(b"{", s)
    depth = 0
    for k in range(b, len(data)):
        c = data[k:k + 1]
        if c == b"{":
            depth += 1
        elif c == b"}":
            depth -= 1
            if depth == 0:
                return s, k + 1
    raise SystemExit("池未闭合: %r" % key)


def block(data, key):
    s, e = pool_span(data, key)
    return data[s:e]


def count_entries(blk):
    return len(re.findall(rb'"([^"]*)"', blk))


def main():
    base = read(os.path.join(EU4, "common", "countries", "Ming.txt"))
    tc = read(os.path.join(TIANCHAO, "common", "countries", "Ming.txt"))

    out = base
    report = []
    for key in POOLS:
        old_blk = block(base, key)
        new_blk = block(tc, key)
        # 从后往前替换，避免偏移变化；两个池在原版里顺序固定且互不重叠
        s, e = pool_span(out, key)
        out = out[:s] + new_blk + out[e:]
        n_old, n_new = count_entries(old_blk), count_entries(new_blk)
        n_bf = sum(1 for x in re.findall(rb'"([^"]*)"', new_blk) if x.startswith(b"\xbf"))
        report.append("%s: 原版 %d 条 -> 天朝 %d 条 (0xBF %d 条)" %
                      (key.decode(), n_old, n_new, n_bf))

    # 自检：不出现天朝特有字段
    for forbidden in (b"army_names", b"fleet_names"):
        if forbidden in out:
            raise SystemExit("产物混入天朝特有字段: %r" % forbidden)

    os.makedirs(os.path.dirname(SRC_OUT), exist_ok=True)
    with open(SRC_OUT, "wb") as f:
        f.write(out)

    print("已写:", SRC_OUT)
    print("大小:", len(out), "字节")
    for line in report:
        print("  " + line)


if __name__ == "__main__":
    main()
