#!/usr/bin/env python3
"""把原版三条通用任务（slot 2/3/4）对大明关掉——让大明只剩我们自己的任务书。

为什么
    MNG 的任务书现在只有 `lixue_southwest_missions`（slot 1）。原版通用任务占
    slot 2/3/4，`generic = yes` 的 series 只要 potential 为真就显示，于是大明面板上
    除了我们的 4 个任务，还有一整片「建立军队 / 扩张国家 / 发展首都」——
    用户 2026-11-11：「还有通用任务数，我要完全用我们的任务书。」

做法
    整份复制原版 `missions/00_Generic_missions.txt`，给三条 series 的 potential 各加
    一条 `NOT = { tag = MNG }`。mod 里同名文件是**整份替换**原版（不是追加），
    所以必须整份复制，不能只写三条 series。

为什么另起一支、不并进 make_missions_blank.py
    那个脚本是从原版**重新生成** `DOM_Chinese_Missions.txt` / `Chinese_Missions.txt`，
    而这两个文件里已经有手写的 `lixue_southwest_missions`——整份重跑会把它抹掉。
    所以通用任务单独一个脚本、只写自己那一个文件。

输出
    src/missions/missions/00_Generic_missions.txt（源码；mod/ 下的由 build_module 同步）

用法
    python tools/make_generic_missions_blank.py
    EU4_DIR="D:/Steam/.../Europa Universalis IV" python tools/make_generic_missions_blank.py
"""
import io
import os
import sys
import importlib.util

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 复用 make_missions_blank 的 inject()：多行 potential 块的定位逻辑已经过 7480 行验证
_spec = importlib.util.spec_from_file_location(
    "mmb", os.path.join(HERE, "tools", "make_missions_blank.py"))
mb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mb)

REL = "missions/00_Generic_missions.txt"
# 原版三条通用系列，slot 分别是 2 / 3 / 4（见 00_Generic_missions.txt 行 5/193/430 附近）
TARGETS = ("military_missions", "diplomatic_missions", "administrative_missions")

HEADER = """# =====================================================================
# 原版通用任务（military / diplomatic / administrative，slot 2/3/4）
# 已对大明（MNG）关闭：potential 里各加一条 NOT = { tag = MNG }。
# 本文件由 tools/make_generic_missions_blank.py 从原版整份复制生成，
# 原版更新后重跑脚本即可 —— **不要手改**。
# =====================================================================
"""


def main():
    gd = mb.game_dir()
    src = os.path.join(gd, REL)
    if not os.path.isfile(src):
        sys.exit(f"找不到原版文件：{src}\n可用 EU4_DIR 环境变量指定游戏目录。")

    with io.open(src, encoding="utf-8", errors="replace") as f:
        lines = f.read().split("\n")
    if any(mb.MARK in ln for ln in lines):
        sys.exit(f"原版 {REL} 里已经含 {mb.MARK}，先确认是不是被别的 mod 动过。")

    out, hits = mb.inject(lines, TARGETS)
    missing = [t for t in TARGETS if t not in hits]
    if missing:
        sys.exit("这些 series 没命中（原版改名了？）：%s" % "、".join(missing))

    dst = os.path.join(HERE, "src", "missions", REL)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with io.open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(HEADER + "\n".join(out))

    print(f"[写出] {dst}")
    print(f"        共 {len(out)} 行，关闭 {len(hits)} 条通用系列：{'、'.join(hits)}")
    print("        接着跑 python tools/build_module.py --module=missions 同步到 mod/。")


if __name__ == "__main__":
    main()
