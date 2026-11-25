#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""给地图名字体补字形（就地补，不改图集尺寸）。

背景：
    汉化包 2976470733 的 `gfx/fonts/zh-hans-map.fnt`（方正盛世楷书简体_大，88px）缺「鄜」(U+911C)
    与「澂」(U+6F82)。缺字时引擎会整条省名标签不画。

历史教训：
    1) 早期版本把 DDS 由 6400×7663 扩到 8192 再写新行，进单机在 Start RestoreDeviceObjects 崩。
    2) 用系统楷体 simkai 现场渲染，字形与图集不是同一字体，地图上看着发白、笔画不一致。

现在的做法：
    - 字形**从已安装的另一张同族地图图集搬像素**（2935149060，方正公文楷体，DXT5，90px，base=71
      与本图集一致），按 4×4 DXT5 块整块拷贝，只补 xoffset/yoffset 的块内偏移差；搬不到才退回 simkai 渲染。
    - 位置写进**原图集内部**的空白块（按 fnt 已有矩形做 4×4 占用扫描），DDS 头与文件大小保持与汉化包
      逐字节一致。
    - fnt char 行按 id 升序插入。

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
DONOR = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\236850\2935149060\gfx\fonts"
SRC_FNT = os.path.join(HANZI, "zh-hans-map.fnt")
SRC_DDS = os.path.join(HANZI, "zh-hans-map.dds")
TTF = r"C:\Windows\Fonts\simkai.ttf"
OUT_DIR = os.path.join(HERE, "mod", "gfx", "fonts")

# 需要补的字：省名里出现、但地图字体没有的
EXTRA = "鄜澂"

COLOR = (131, 129, 131)      # 原图集主色 0x8410
ADVANCE = 78                 # 原字体 CJK 字距


def parse_fnt(text):
    info = {}
    m = re.search(r"info face=.*?size=(-?\d+)", text)
    info["size"] = abs(int(m.group(1)))
    m = re.search(r"common lineHeight=(\d+) base=(\d+) scaleW=(\d+) scaleH=(\d+)", text)
    info["base"] = int(m.group(2))
    info["W"] = int(m.group(3))
    info["H"] = int(m.group(4))
    info["chars"] = {}
    for m in re.finditer(r"char id=(\d+)\s+x=(\d+)\s+y=(\d+)\s+width=(\d+)\s+height=(\d+)\s+"
                         r"xoffset=(-?\d+)\s+yoffset=(-?\d+)\s+xadvance=(-?\d+)", text):
        info["chars"][int(m.group(1))] = tuple(int(g) for g in m.groups()[1:])
    return info


def rgb565(r, g, b):
    return (((r * 31 + 127) // 255) << 11) | (((g * 63 + 127) // 255) << 5) | ((b * 31 + 127) // 255)


def bc3_block(alphas, color):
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


class Occupancy:
    def __init__(self, W, H, chars):
        self.bx = W // 4
        self.by = H // 4
        self.g = bytearray(self.bx * self.by)
        for x, y, w, h, *_ in chars:
            x0, x1 = max(0, x // 4), min(self.bx, (x + max(w, 1) + 3) // 4)
            y0, y1 = max(0, y // 4), min(self.by, (y + max(h, 1) + 3) // 4)
            for by in range(y0, y1):
                row = by * self.bx
                for bxx in range(x0, x1):
                    self.g[row + bxx] = 1

    def find(self, need_w, need_h):
        for by in range(self.by - need_h + 1):
            row = by * self.bx
            for bxx in range(self.bx - need_w + 1):
                ok = True
                for dy in range(need_h):
                    base = row + dy * self.bx + bxx
                    if any(self.g[base:base + need_w]):
                        ok = False
                        break
                if ok:
                    return bxx, by
        return None

    def mark(self, bxx, by, need_w, need_h):
        for dy in range(need_h):
            base = by * self.bx + bxx
            for dx in range(need_w):
                self.g[base + dx] = 1


def main():
    check = "--check" in sys.argv
    text = open(SRC_FNT, "rb").read().decode("latin-1")
    info = parse_fnt(text)
    missing = [c for c in EXTRA if ord(c) not in info["chars"]]
    if check:
        print("字体 %dx%d，字形 %d 个" % (info["W"], info["H"], len(info["chars"])))
        print("缺字：%s" % ("".join(missing) or "无"))
        return 0
    if not missing:
        print("字体已含 %s，无需补" % EXTRA)
        return 0

    src = open(SRC_DDS, "rb").read()
    head = src[:128]
    W, H = info["W"], info["H"]
    data = bytearray(src[128:])
    bx = W // 4
    occ = Occupancy(W, H, info["chars"].values())

    # 供体图集（DXT5、base 相同）
    donor_ok = os.path.exists(os.path.join(DONOR, "zh-hans-map.fnt"))
    if donor_ok:
        dtext = open(os.path.join(DONOR, "zh-hans-map.fnt"), "rb").read().decode("latin-1")
        dinfo = parse_fnt(dtext)
        ddata = open(os.path.join(DONOR, "zh-hans-map.dds"), "rb").read()
        dbx = dinfo["W"] // 4
    font = ImageFont.truetype(TTF, info["size"])
    base = info["base"]

    added, new_lines = [], []
    for ch in missing:
        cid = ord(ch)
        if donor_ok and cid in dinfo["chars"]:
            dx0, dy0, w, h, xoff, yoff, _adv = dinfo["chars"][cid]
            need_w, need_h = (w + 3) // 4, (h + 3) // 4
            hole = occ.find(need_w, need_h)
            if hole is None:
                print("!! 图集没有 %dx%d 的空块，放弃补 %s" % (w, h, ch)); return 3
            px, py = hole[0] * 4, hole[1] * 4
            occ.mark(hole[0], hole[1], need_w, need_h)
            for byi in range(need_h):
                for bxi in range(need_w):
                    soff = 128 + (((dy0 // 4) + byi) * dbx + (dx0 // 4) + bxi) * 16
                    doff = (((py // 4) + byi) * bx + (px // 4) + bxi) * 16
                    data[doff:doff + 16] = ddata[soff:soff + 16]
            ox = xoff + (dx0 % 4)
            oy = yoff + (dy0 % 4) + (base - dinfo["base"])
            new_lines.append((cid, "char id=%d x=%d y=%d width=%d height=%d xoffset=%d yoffset=%d "
                                   "xadvance=%d page=0" % (cid, px, py, w, h, ox, oy, ADVANCE)))
            added.append((ch, "搬自供体", px, py, w, h, ox, oy))
        else:
            x0, y0, x1, y1 = font.getbbox(ch, anchor="ls")
            w, h = x1 - x0, y1 - y0
            need_w, need_h = (w + 3) // 4, (h + 3) // 4
            hole = occ.find(need_w, need_h)
            if hole is None:
                print("!! 图集没有 %dx%d 的空块，放弃补 %s" % (w, h, ch)); return 3
            px, py = hole[0] * 4, hole[1] * 4
            occ.mark(hole[0], hole[1], need_w, need_h)
            img = Image.new("L", (w, h), 0)
            ImageDraw.Draw(img).text((-x0, -y0), ch, font=font, fill=255, anchor="ls")
            pxl = img.load()
            for byi in range(need_h):
                for bxi in range(need_w):
                    alphas = []
                    for dy in range(4):
                        for dx in range(4):
                            xx, yy = bxi * 4 + dx, byi * 4 + dy
                            alphas.append(pxl[xx, yy] if xx < w and yy < h else 0)
                    doff = (((py // 4) + byi) * bx + (px // 4) + bxi) * 16
                    data[doff:doff + 16] = bc3_block(alphas, COLOR)
            new_lines.append((cid, "char id=%d x=%d y=%d width=%d height=%d xoffset=%d yoffset=%d "
                                   "xadvance=%d page=0" % (cid, px, py, w, h, x0, base + y0, ADVANCE)))
            added.append((ch, "simkai 渲染", px, py, w, h, x0, base + y0))

    lines = text.split("\n")
    for cid, cline in sorted(new_lines):
        insert_at = None
        for i, line in enumerate(lines):
            m = re.match(r"char id=(\d+)", line)
            if m and int(m.group(1)) > cid:
                insert_at = i
                break
        if insert_at is None:
            idx = [i for i, line in enumerate(lines) if re.match(r"char id=(\d+)", line)]
            insert_at = idx[-1] + 1 if idx else len(lines)
        lines.insert(insert_at, cline)
    text = "\n".join(lines)

    os.makedirs(OUT_DIR, exist_ok=True)
    open(os.path.join(OUT_DIR, "zh-hans-map.fnt"), "wb").write(text.encode("latin-1"))
    open(os.path.join(OUT_DIR, "zh-hans-map.dds"), "wb").write(head + bytes(data))
    for a in added:
        print("补字 %s（%s）→ x=%d y=%d %dx%d xoff=%d yoff=%d" % a)
    print("图集尺寸不变：%dx%d，DDS %d 字节" % (W, H, len(head) + len(data)))
    print("输出：%s/zh-hans-map.{fnt,dds}" % OUT_DIR)
    return 0


if __name__ == "__main__":
    sys.exit(main())
