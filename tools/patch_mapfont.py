#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""给地图名字体补字形。

背景（2026-11-25 用户「鄜州地图上没有名字」）：
    汉化包 2976470733 的 `gfx/fonts/zh-hans-map.fnt` 只有 7955 个字形，缺「鄜」（U+911C）
    和「澂」（U+6F82）。面板用的是 UI 字体（有这两个字），地图标签用的是这张图集，
    所以面板能显示、地图上整条标签画不出来。引擎遇到缺字不是画方块，是整条跳过。

做法：
    读汉化包的 fnt/dds，把图集从 6400×7663 补到 fnt 里写的 6400×8192（原图比 fnt 矮，
    下方 569 行是空的），用系统楷体（simkai.ttf）渲染缺的字，按 DXT5（BC3）编码写进空行，
    再把 char 行追加到 fnt，输出到本 mod 的 `mod/gfx/fonts/`（本 mod 在汉化之后加载，
    同路径覆盖）。

用法：
    python tools/patch_mapfont.py            # 生成/覆盖 mod/gfx/fonts/zh-hans-map.*
    python tools/patch_mapfont.py --check    # 只检查现有字体是否已含这些字
"""

import os
import re
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HANZI = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\236850\2976470733\gfx\fonts"
SRC_FNT = os.path.join(HANZI, "zh-hans-map.fnt")
SRC_DDS = os.path.join(HANZI, "zh-hans-map.dds")
TTF = r"C:\Windows\Fonts\simkai.ttf"
OUT_DIR = os.path.join(HERE, "mod", "gfx", "fonts")

# 需要补的字：省名里出现、但地图字体没有的（扫描脚本见 TRACE）
EXTRA = "鄜澂"


def parse_fnt(text):
    info = {}
    m = re.search(r"info face=.*?size=(\d+).*?padding=(\d+),(\d+),(\d+),(\d+)", text)
    info["size"] = int(m.group(1))
    info["padx"] = int(m.group(2))
    info["pady"] = int(m.group(3))
    m = re.search(r"common lineHeight=(\d+) base=(\d+) scaleW=(\d+) scaleH=(\d+)", text)
    info["line"] = int(m.group(1))
    info["base"] = int(m.group(2))
    info["W"] = int(m.group(3))
    info["H"] = int(m.group(4))
    info["chars"] = {}
    for m in re.finditer(r"char id=(\d+) x=(\d+) y=(\d+) width=(\d+) height=(\d+) "
                         r"xoffset=(-?\d+) yoffset=(-?\d+) xadvance=(-?\d+)", text):
        info["chars"][int(m.group(1))] = tuple(int(g) for g in m.groups()[1:])
    return info


def rgb565(r, g, b):
    return (((r * 31 + 127) // 255) << 11) | (((g * 63 + 127) // 255) << 5) | ((b * 31 + 127) // 255)


def bc3_block(alphas, color):
    """16 个 0-255 的 alpha → 16 字节 DXT5 块（8 字节 alpha + 8 字节颜色）。"""
    a0, a1 = max(alphas), min(alphas)
    if a0 == a1:
        ab = bytes([a0, a1, 0, 0, 0, 0, 0, 0])
    else:
        pal = [a0, a1] + [((7 - i) * a0 + i * a1) // 7 for i in range(1, 7)]
        bits = 0
        for i, a in enumerate(alphas):
            k = min(range(8), key=lambda j: abs(pal[j] - a))
            bits |= k << (3 * i)
        ab = bytes([a0, a1]) + bits.to_bytes(6, "little")
    c = rgb565(*color)
    return ab + struct.pack("<HH", c, c) + b"\x00\x00\x00\x00"


def patch_dds(src_bytes, new_h):
    head = bytearray(src_bytes[:128])
    size, flags, h, w, pitch, depth, mips = struct.unpack("<IIIIIII", head[4:32])
    bx = (w + 3) // 4
    by_old = (h + 3) // 4
    data = src_bytes[128:]
    assert len(data) == bx * by_old * 16, (len(data), bx, by_old)
    by_new = (new_h + 3) // 4
    buf = bytearray(bx * by_new * 16)
    buf[:len(data)] = data
    # 改头：高、线性大小
    struct.pack_into("<I", head, 12, new_h)          # height 在 +4 之后第 8 字节
    struct.pack_into("<I", head, 20, bx * by_new * 16)  # pitchOrLinearSize
    return bytes(head), buf, bx


def main():
    check = "--check" in sys.argv
    fnt_bytes = open(SRC_FNT, "rb").read()
    text = fnt_bytes.decode("latin-1")
    info = parse_fnt(text)

    missing = [c for c in EXTRA if ord(c) not in info["chars"]]
    if check:
        print("字体 %dx%d，字形 %d 个" % (info["W"], info["H"], len(info["chars"])))
        print("缺字：%s" % ("".join(missing) or "无"))
        return 0
    if not missing:
        print("字体已含 %s，无需补" % EXTRA)
        return 0

    head, buf, bx = patch_dds(open(SRC_DDS, "rb").read(), info["H"])
    font = ImageFont.truetype(TTF, info["size"])
    base = info["base"]
    color = (131, 129, 131)      # 原图集主色 0x8410
    y = max(v[1] + v[3] for v in info["chars"].values()) + 8
    y = ((y + 3) // 4) * 4        # DXT5 块对齐：y 必须是 4 的倍数
    x = 8
    added = []
    new_char_lines = []
    for ch in missing:
        x0, y0, x1, y1 = font.getbbox(ch, anchor="ls")
        w, h = x1 - x0, y1 - y0
        img = Image.new("L", (w, h), 0)
        ImageDraw.Draw(img).text((-x0, -y0), ch, font=font, fill=255, anchor="ls")
        px = img.load()
        # 逐 4x4 块写入图集
        for byi in range((h + 3) // 4):
            for bxi in range((w + 3) // 4):
                alphas = []
                for dy in range(4):
                    for dx in range(4):
                        xx, yy = bxi * 4 + dx, byi * 4 + dy
                        alphas.append(px[xx, yy] if xx < w and yy < h else 0)
                off = ((y + byi * 4) // 4 * bx + (x + bxi * 4) // 4) * 16
                buf[off:off + 16] = bc3_block(alphas, color)
        adv = 78                 # 原字体 CJK 的字距，保持一致
        new_char_lines.append((
            ord(ch),
            "char id=%d x=%d y=%d width=%d height=%d xoffset=%d yoffset=%d "
            "xadvance=%d page=0" % (ord(ch), x, y, w, h, x0, base + y0, adv),
        ))
        added.append((ch, x, y, w, h, x0, base + y0))
        x += ((w + 15) // 16) * 16

    # fnt 的 char 行必须按 id 升序：汉化包原版严格升序，引擎按有序表检索。
    # 早期版本把补字追加到文件末尾造成逆序，字形虽写进 DDS 却检索不到。
    # 这里按 id 插入到正确位置，保持全文升序。
    lines = text.split("\n")
    for cid, cline in sorted(new_char_lines):
        insert_at = None
        for i, line in enumerate(lines):
            m = re.match(r"char id=(\d+)", line)
            if m and int(m.group(1)) > cid:
                insert_at = i
                break
        if insert_at is None:
            # 没有更大的 id：插在最后一个 char 行之后（而非文件末尾的非 char 内容之后）
            char_idx = [i for i, line in enumerate(lines)
                        if re.match(r"char id=(\d+)", line)]
            insert_at = char_idx[-1] + 1 if char_idx else len(lines)
        lines.insert(insert_at, cline)
    text = "\n".join(lines)
    os.makedirs(OUT_DIR, exist_ok=True)
    open(os.path.join(OUT_DIR, "zh-hans-map.fnt"), "wb").write(text.encode("latin-1"))
    open(os.path.join(OUT_DIR, "zh-hans-map.dds"), "wb").write(head + bytes(buf))
    for a in added:
        print("补字 %s → x=%d y=%d w=%d h=%d xoff=%d yoff=%d" % a)
    print("输出：%s/zh-hans-map.{fnt,dds}" % OUT_DIR)
    return 0


if __name__ == "__main__":
    sys.exit(main())
