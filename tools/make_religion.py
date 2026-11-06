#!/usr/bin/env python3
"""生成宗教定义的覆盖文件（mod/common/religions/00_religion.txt）。

为什么必须整份覆盖：
  EU4 里 common/religions/ 是「同名文件整体替换」，没有「只改一个宗教」
  的机制。想动 confucianism，就得把 2600 行原版搬过来，只替换那一个块。

这个脚本做的事：
  1. 从游戏目录读原版 00_religion.txt
  2. 用 OUR_CONFUCIANISM 替换掉 confucianism 整块
  3. 其余 2599 行一字不改地写出去

以后要改儒教，只改下面的 OUR_CONFUCIANISM，重跑一次即可。

用法：
    python tools/make_religion.py
    EU4_DIR="D:/Steam/.../Europa Universalis IV" python tools/make_religion.py
"""
import io
import os
import re
import sys

DEFAULT_EU4 = r"C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis IV"
REL = "common/religions/00_religion.txt"

# ============================================================
# 我们的儒教块。当前是「练手版」：只加了一条 tolerance_own = 1，
# 用来验证「整份覆盖 + 只改宗教一个块」这条路能不能通。
#
# 数值全部是占位，待用户定。真正的内容（理学僵化、四注法等）
# 等机制确定后再往这里写。
# ============================================================
OUR_CONFUCIANISM = """\
\tconfucianism = {
\t\tcolor = { 214 229 140 }
\t\ticon = 9
\t\tcountry = {
\t\t\ttolerance_heretic = 2
\t\t\tadm_tech_cost_modifier = -0.1
\t\t\ttolerance_own = 1
\t\t}
\t\tcountry_as_secondary = {
\t\t\tadm_tech_cost_modifier = -0.1
\t\t\tstability_cost_modifier = -0.1
\t\t}
\t\theretic = { TAOIST }
\t\tuses_harmony = yes
\t}
"""


def game_dir():
    return os.environ.get("EU4_DIR", DEFAULT_EU4).rstrip("/\\")


def find_block(lines, name):
    """返回 (起始行下标, 结束行下标)，闭区间。找不到返回 None。"""
    start = None
    for i, ln in enumerate(lines):
        if re.match(rf"^\t{name}\s*=\s*\{{", ln):
            start = i
            break
    if start is None:
        return None
    depth = 0
    for j in range(start, len(lines)):
        code = re.sub(r"#.*$", "", lines[j])
        depth += code.count("{") - code.count("}")
        if depth == 0:
            return start, j
    return None


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src = os.path.join(game_dir(), REL)
    if not os.path.isfile(src):
        sys.exit(f"找不到原版文件：{src}\n可用 EU4_DIR 指定游戏目录。")

    with io.open(src, encoding="utf-8", errors="replace") as f:
        lines = f.read().split("\n")

    span = find_block(lines, "confucianism")
    if not span:
        sys.exit("在原版文件里找不到 confucianism 块，检查格式是否变了。")
    a, b = span

    old = "\n".join(lines[a:b + 1])
    out = lines[:a] + OUR_CONFUCIANISM.rstrip("\n").split("\n") + lines[b + 1:]

    dst = os.path.join(root, "mod", REL)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with io.open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))

    print(f"[原版] confucianism 块 {a + 1}–{b + 1} 行，{b - a + 1} 行")
    print(f"[替换] {len(OUR_CONFUCIANISM.rstrip().split(chr(10)))} 行")
    print(f"[写出] {REL}  共 {len(out)} 行")
    print("\n--- 原版块 ---")
    print(old)


if __name__ == "__main__":
    main()
