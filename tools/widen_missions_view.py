#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把任务面板加宽（1024 → 1544），让任务树横向铺开。

做法：**从原版文件生成**，只改数字，不引入任何第三方文件。
（上一版是整份拷贝 Mission Forge 的导出文件，来源不清晰，已废弃。）

改两处：
1. `interface/countrymissionsview.gui`
   - `size = { x=1024 ... }` → 1544
   - `hide_position = { x=-600 ... }` → -1120
   - 右侧所有控件 `position = { x = N ... }`（N ≥ 500）→ N + 520
   左侧是任务卡片区，x < 500 的一律不动。
2. `interface/countrymissionsview.gfx`
   - 三张背景图 `spriteType` → `corneredTileSpriteType`，并补 size / borderSize，
     否则背景图是固定尺寸位图，面板加宽后会露出空白。

size / borderSize 的数值取自 Mission Forge 导出包（它基于 1.37.5，与本机版本一致），
只用于背景九宫格拉伸。

用法：
    python tools/widen_missions_view.py            # 生成到 src/missions/interface/
    python tools/widen_missions_view.py --dry-run
"""

import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "src", "missions", "interface")

OLD_W, NEW_W = 1024, 1544
SHIFT = NEW_W - OLD_W          # 520
RIGHT_EDGE = 500               # x ≥ 500 视为右侧控件

GUI = "interface/countrymissionsview.gui"
GFX = "interface/countrymissionsview.gfx"

GUI_HEADER = """\
# =====================================================================
# 任务面板加宽：1024 → 1544（由 tools/widen_missions_view.py 生成，勿手改）
#
# 改的只有数字：windowType 的 size.x、hide_position.x，以及右侧所有控件
# 的 position.x（≥500 的整体 +520）。左侧任务卡片区不动。
# gfx 里三张背景图改成 corneredTileSpriteType + size/borderSize，才能拉伸。
#
# 这是**全局**改动：所有国家的任务面板都会变宽，不只大明。
# 原版更新后重跑本脚本即可重新生成。
# =====================================================================

"""

GFX_HEADER = """\
# =====================================================================
# 任务面板加宽（配套 countrymissionsview.gui）
# 由 tools/widen_missions_view.py 生成，勿手改。
# 三张背景图 spriteType → corneredTileSpriteType，补 size/borderSize 以支持拉伸；
# 数值取自 Mission Forge 导出包（基于 1.37.5，与本机 launcher v1.37.5.0 一致）。
# =====================================================================

"""

# 背景图九宫格参数（名字 -> (size_x, size_y)），border 统一 40
BG_SIZES = {
    "GFX_country_mission_view_bg": (1096, 590),
    "GFX_country_mission_view_bg_large": (1103, 743),
    "GFX_country_mission_view_bg_huge": (1130, 928),
}


def game_dir():
    gd = os.environ.get("EU4_DIR")
    if gd and os.path.isdir(gd):
        return gd
    for p in (r"C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis IV",
              r"D:/Steam/steamapps/common/Europa Universalis IV",
              r"E:/Steam/steamapps/common/Europa Universalis IV"):
        if os.path.isdir(p):
            return p
    sys.exit("找不到游戏目录，用 EU4_DIR 环境变量指定。")


def widen_gui(text):
    changed = []

    # positionType 块里的是「分辨率缩放档位阈值」（900 / 1080 那种），不是控件坐标，
    # 不能跟着偏移。先整块挖出来保护，处理完再放回。
    guard = []

    def stash(m):
        guard.append(m.group(0))
        return "@@POSITIONTYPE_%d@@" % (len(guard) - 1)

    text = re.sub(r"positionType\s*=\s*\{[^{}]*\{[^{}]*\}[^{}]*\}", stash, text)

    def shift(m):
        n = int(m.group(2))
        if n < RIGHT_EDGE:
            return m.group(0)
        changed.append((n, n + SHIFT))
        return "%s%d%s" % (m.group(1), n + SHIFT, m.group(3))

    # position = { x = N  ... }  （只改 x，y 不动）
    text = re.sub(r"(position = \{\s*x\s*=\s*)(-?\d+)(\s)", shift, text)

    def size(m):
        return "size = { x = %d y = %s }" % (NEW_W, m.group(1))

    text = re.sub(r"size = \{ x\s*=\s*%d y\s*=\s*(\d+) \}" % OLD_W, size, text, count=1)

    text = re.sub(r"(hide_position = \{\s*x\s*=\s*)-?\d+", r"\g<1>-%d" % (SHIFT + 600),
                  text, count=1)

    # 任务列表容器与标题文字的宽度。这两处不改，面板虽变宽，任务还是被塞在
    # 518 宽的列表里，只能排一列 —— 这是「铺不开」的直接原因。
    text = re.sub(r"size = \{ x\s*=\s*518 y\s*=\s*402 \}",
                  "size = { x = %d y = 402 }" % (518 + SHIFT), text, count=1)
    text = re.sub(r"maxWidth = 512", "maxWidth = %d" % (512 + SHIFT), text, count=1)

    # 任务网格容器
    text = re.sub(r"size = \{ x\s*=\s*530 y\s*=\s*500 \}",
                  "size = { x = %d y = 500 }" % (530 + SHIFT), text, count=1)
    text = re.sub(r"size = \{ width = 400 height = 400 \}",
                  "size = { width = %d height = 400 }" % (400 + SHIFT + 120), text, count=1)

    # 每行最多放几个任务槽 = 最多几列。原版 5（对应 slot 1-5），放到 10。
    text = re.sub(r"max_slots_horizontal = 5", "max_slots_horizontal = 10", text, count=1)

    for i, blk in enumerate(guard):
        text = text.replace("@@POSITIONTYPE_%d@@" % i, blk)
    return text, changed


def widen_gfx(text):
    def conv(m):
        name = m.group(1)
        if name not in BG_SIZES:
            return m.group(0)
        sx, sy = BG_SIZES[name]
        body = m.group(0).replace("spriteType = {", "corneredTileSpriteType = {", 1)
        body = re.sub(r"(?m)^[ \t]*transparencecheck[ \t]*=.*\n", "", body)
        body = body.rstrip()
        assert body.endswith("}")
        body = body[:-1].rstrip()
        body += "\n\t\tsize = { x = %d y = %d }\n\t\tborderSize = { x = 40 y = 40 }\n\t}" % (sx, sy)
        return body

    text = re.sub(
        r'spriteType = \{\s*\n\s*name = "([^"]+)"[^}]*?\n\t\}',
        conv, text)
    return text


def main():
    dry = "--dry-run" in sys.argv
    gd = game_dir()
    os.makedirs(OUT_DIR, exist_ok=True)

    src_gui = os.path.join(gd, GUI)
    src_gfx = os.path.join(gd, GFX)
    for p in (src_gui, src_gfx):
        if not os.path.isfile(p):
            sys.exit("找不到原版文件：%s" % p)

    with io.open(src_gui, encoding="utf-8-sig") as f:
        gui = f.read()
    gui2, changed = widen_gui(gui)
    if not changed:
        sys.exit("gui 里没有命中任何右侧控件，规则可能过期了，先核对原版。")

    with io.open(src_gfx, encoding="utf-8-sig") as f:
        gfx = f.read()
    gfx2 = widen_gfx(gfx)
    if "corneredTileSpriteType" not in gfx2:
        sys.exit("gfx 背景图没命中，规则可能过期了。")

    for name, data, hdr in (("countrymissionsview.gui", gui2, GUI_HEADER),
                            ("countrymissionsview.gfx", gfx2, GFX_HEADER)):
        dst = os.path.join(OUT_DIR, name)
        if dry:
            print("[dry] 会写 %s（%d 行）" % (os.path.relpath(dst, ROOT), data.count("\n")))
            continue
        with io.open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write(hdr + data)
        print("[写出] %s" % os.path.relpath(dst, ROOT))

    print("\n窗口宽度 %d → %d，右侧控件整体右移 %d（共 %d 处）："
          % (OLD_W, NEW_W, SHIFT, len(changed)))
    for old, new in changed[:6]:
        print("  x %d → %d" % (old, new))
    if len(changed) > 6:
        print("  … 其余 %d 处" % (len(changed) - 6))
    print("\n接着跑：python tools/build_module.py --module=missions")


if __name__ == "__main__":
    main()
