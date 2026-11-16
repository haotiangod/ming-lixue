#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从原版 common/state_edicts 的 13 条法令生成整份覆盖文件。

用途（2026-11-16，[用户 20:38]「允许A州法令效果翻倍（确保不是开局替换）」）：
    每条原版法令生成一份同名产物，内含两块：
      1. 原键 + 原版数值，potential 增 NOT = { has_country_flag = lixue_oir_jingying_huaxia }
      2. lixue_oir_<原键> + modifier 数值翻倍，potential 增 has_country_flag = ...
    因此开局（未置 flag）看到的仍是原版数值；选定「经营华夏」置 flag 后，
    原条目隐去，翻倍条目出现——不是开局替换。

为什么用生成脚本：这些文件是原版同名文件的整份覆盖（项目 AGENTS §8.3），
手改会在下次同步时被覆盖，且 13 份文件逐条改数值无法复核。
登记见 ref/notes/eu4-interfaces.md 与 docs/DECISIONS.md。

用法：
    python tools/build_state_edicts.py            # 生成到 src/state/common/state_edicts/
    python tools/build_state_edicts.py --check    # 只比对，产物不一致退出码 1
"""

import os
import re
import sys
from decimal import Decimal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VANILLA = os.path.join(
    os.environ.get("EU4_PATH", r"C:\Program Files (x86)\Steam\steamapps\common\Europa Universalis IV"),
    "common", "state_edicts",
)
OUT = os.path.join(ROOT, "src", "state", "common", "state_edicts")

FILES = [
    "advancement_effort.txt",
    "centralisation_edict.txt",
    "defensive_edict.txt",
    "edict_of_absolutism.txt",
    "edict_of_governance.txt",
    "encourage_development.txt",
    "feudal_de_jure_law.txt",
    "french_road_network.txt",
    "promote_military_recruitment.txt",
    "protect_trade.txt",
    "protect_trade_empowered.txt",
    "religion_enforced_edict.txt",
    "religious_unity.txt",
]
FLAG = "lixue_oir_jingying_huaxia"
NUM_RE = re.compile(r"^(\s*)([a-z_][a-z0-9_]*)\s*=\s*(-?\d+(?:\.\d+)?)\s*(#.*)?$")

HEADER = """# 由 tools/build_state_edicts.py 从原版同名文件生成，勿手改（项目 AGENTS §8.3）。
# 原键在 %s 未置时保持原版数值；置位后由下方的翻倍条目替代。
# 翻倍条目键名 lixue_oir_<原键>，仅 modifier 内数值翻倍，其余字段照抄原版。
""" % FLAG


def strip_noise(text):
    """把注释与字符串内容替换成等长空格，便于花括号配对。"""
    out = list(text)
    i, n = 0, len(text)
    in_str = False
    while i < n:
        c = text[i]
        if in_str:
            if c == '"':
                in_str = False
            out[i] = " "
        elif c == '"':
            in_str = True
            out[i] = " "
        elif c == "#":
            while i < n and text[i] != "\n":
                out[i] = " "
                i += 1
            continue
        i += 1
    return "".join(out)


def matching_brace(text, open_pos):
    """open_pos 处必须是 {，返回配对 } 的下标。"""
    clean = strip_noise(text)
    depth = 0
    for i in range(open_pos, len(text)):
        if clean[i] == "{":
            depth += 1
        elif clean[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise ValueError("花括号未闭合，起始 %d" % open_pos)


def direct_block(text, name):
    """找到顶层块 text 中直接子块 name = { ... }，返回 (起始, 结束含})。"""
    clean = strip_noise(text)
    m = re.search(r"^\s*%s\s*=\s*\{" % re.escape(name), clean, re.M)
    if not m:
        raise ValueError("找不到子块 " + name)
    open_pos = clean.index("{", m.start())
    return m.start(), matching_brace(text, open_pos)


def double_values(block):
    def repl(m):
        raw = m.group(3)
        val = Decimal(raw) * 2
        if "." in raw:
            places = len(raw.split(".")[1])
            s = format(val, ".%df" % places)
        else:
            s = str(int(val))
        return "%s%s = %s%s" % (m.group(1), m.group(2), s, m.group(4) or "")

    return "\n".join(NUM_RE.sub(repl, line) for line in block.split("\n"))


def build_one(src_text):
    # 顶层键：原版每份文件只有一个顶层块
    m = re.search(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\{", src_text, re.M)
    if not m:
        raise ValueError("找不到顶层键")
    key = m.group(1)
    open_pos = src_text.index("{", m.start())
    block = src_text[m.start():matching_brace(src_text, open_pos) + 1]

    # potential：在原条件之外并列加 flag 判定（EU4 顶层多条件默认 AND）
    ps, pe = direct_block(block, "potential")
    pbody = block[ps:pe + 1]
    popen = pbody.index("{")
    pinsert = pbody[:popen + 1] + "\n\t\tNOT = { has_country_flag = %s }" % FLAG + pbody[popen + 1:]
    original = block[:ps] + pinsert + block[pe + 1:]

    # 翻倍条目：同结构，flag 取正；只把直接子块 modifier 的数值乘 2
    # 注意不能在 original 上用未调整的 pe 切片——插入的 flag 行会改变后续下标。
    doubled = original.replace(
        "NOT = { has_country_flag = %s }" % FLAG,
        "has_country_flag = %s" % FLAG,
        1,
    )
    ms, me = direct_block(doubled, "modifier")
    doubled = doubled[:ms] + double_values(doubled[ms:me + 1]) + doubled[me + 1:]
    doubled = doubled.replace(
        "%s = {" % key, "lixue_oir_%s = {" % key, 1
    )

    return HEADER + original.rstrip("\n") + "\n\n\n" + doubled.rstrip("\n") + "\n"


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("", "--check"):
        print("用法: build_state_edicts.py [--check]")
        return 2
    bad, wrote = [], 0
    for name in FILES:
        src = open(os.path.join(VANILLA, name), "r", encoding="utf-8-sig").read()
        want = build_one(src)
        dst = os.path.join(OUT, name)
        if mode == "--check":
            got = open(dst, "r", encoding="utf-8").read() if os.path.exists(dst) else ""
            ok = got == want
            print(("  OK   " if ok else "  过期 ") + name)
            if not ok:
                bad.append(name)
        else:
            os.makedirs(OUT, exist_ok=True)
            with open(dst, "w", encoding="utf-8", newline="\n") as f:
                f.write(want)
            print("  写入 " + name)
            wrote += 1
    if bad:
        print("产物不一致: " + ", ".join(bad))
        return 1
    print(("比对通过 " if mode == "--check" else "写入完成 ") + str(len(FILES)) + " 份")
    return 0


if __name__ == "__main__":
    sys.exit(main())
