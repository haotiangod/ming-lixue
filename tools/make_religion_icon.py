#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把宗教图标图集里 confucianism 那一帧换成理学的「理」字图标。

原版位置：common/religions/00_religion.txt  confucianism = { icon = 9 }
icon = N  ->  图集第 N-1 帧（catholic icon=1 对应第 0 帧，已核对）

要替换的三张图集（都在 gfx/interface/，横向 29 帧，未压缩 32bpp DDS）：
    icon_religion.dds          64x64/帧   宗教面板主图标
    country_icon_religion.dds  64x64/帧   国家界面
    icon_religion_small.dds    32x32/帧   列表小图标

DDS 写回时直接复用原版 128 字节头，只换像素数据，避免自己拼 header 出错。
其余 28 帧原样保留。重复运行是幂等的（每次都从游戏目录取原图）。

用法：python tools/make_religion_icon.py
"""

import os
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

GAME = r"C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis IV"
GAME_GFX = os.path.join(GAME, "gfx", "interface")
OUT_GFX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mod", "gfx", "interface")

FRAME_INDEX = 8  # confucianism: icon = 9
SS = 8           # 超采样倍数，最后缩到目标尺寸做抗锯齿

FONT_SONG = r"C:/Windows/Fonts/STZHONGS.TTF"  # 华文中宋，64px 用
FONT_HEI = r"C:/Windows/Fonts/simhei.ttf"     # 黑体，32px 用（低分辨率下笔画更分得开）

# 目标文件 -> (每帧边长, 字体, 字号占帧比)
TARGETS = {
    "icon_religion.dds": (64, FONT_SONG, 0.68),
    "country_icon_religion.dds": (64, FONT_SONG, 0.68),
    "icon_religion_small.dds": (32, FONT_HEI, 0.62),
}

DISC_CENTER = (104, 40, 25)
DISC_EDGE = (43, 17, 12)
RING = (201, 162, 74)
RING_HI = (243, 219, 158)
GLYPH = (238, 208, 138)
GLYPH_EDGE = (58, 26, 14)


def make_disc(size):
    """圆形底盘：径向渐变 + 内暗角 + 顶部柔光。"""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cx = cy = size / 2.0
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (size / 2.0)
    r = np.clip(r, 0, 1)

    t = r ** 1.15
    arr = np.zeros((size, size, 4), dtype=np.float32)
    for i in range(3):
        arr[..., i] = DISC_CENTER[i] * (1 - t) + DISC_EDGE[i] * t

    # 左上柔光，让底盘有体积感
    lx, ly = size * 0.34, size * 0.30
    lr = np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2) / (size * 0.55)
    hi = np.clip(1 - lr, 0, 1) ** 2.2
    for i in range(3):
        arr[..., i] = arr[..., i] * (1 - hi * 0.30) + 255 * (hi * 0.30)

    alpha = np.clip((1.0 - r) * size * 0.55, 0, 255)
    arr[..., 3] = alpha
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def make_frame(px, font_path, glyph_ratio):
    """生成单帧图标：底盘 + 金环 + 「理」字。"""
    s = px * SS
    img = make_disc(s)

    d = ImageDraw.Draw(img)
    pad = s * 0.035
    d.ellipse([pad, pad, s - pad, s - pad], outline=RING + (255,), width=max(1, int(s * 0.030)))
    pad2 = pad + s * 0.030
    d.ellipse([pad2, pad2, s - pad2, s - pad2], outline=RING_HI + (150,), width=max(1, int(s * 0.008)))

    # 字形：先画深色描边再压金色，保证在底色上不糊
    ch = "理"
    fsize = int(s * glyph_ratio)
    font = ImageFont.truetype(font_path, fsize)
    box = d.textbbox((0, 0), ch, font=font)
    pos = (s / 2 - (box[2] + box[0]) / 2, s / 2 - (box[3] + box[1]) / 2)

    edge = max(1, int(s * 0.010))
    for dx in range(-edge, edge + 1):
        for dy in range(-edge, edge + 1):
            if dx * dx + dy * dy <= edge * edge:
                d.text((pos[0] + dx, pos[1] + dy), ch, font=font, fill=GLYPH_EDGE + (255,))
    d.text(pos, ch, font=font, fill=GLYPH + (255,))

    # 字面柔光
    glow = img.filter(ImageFilter.GaussianBlur(s * 0.012))
    glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.5)))
    img = Image.alpha_composite(img, glow)

    return img.resize((px, px), Image.LANCZOS)


def read_dds_header(path):
    raw = open(path, "rb").read()
    return raw[:128], raw


def write_dds(path, img, template_header):
    """用原版的 128 字节头 + 新 BGRA 像素写回未压缩 32bpp DDS。"""
    img = img.convert("RGBA")
    w, h = img.size
    header = bytearray(template_header)
    struct.pack_into("<I", header, 12, h)
    struct.pack_into("<I", header, 16, w)
    struct.pack_into("<I", header, 20, w * 4)  # pitch = 每行字节数
    data = img.tobytes("raw", "BGRA")
    with open(path, "wb") as f:
        f.write(bytes(header))
        f.write(data)


def main():
    os.makedirs(OUT_GFX, exist_ok=True)

    for name, (px, font_path, ratio) in TARGETS.items():
        src = os.path.join(GAME_GFX, name)
        dst = os.path.join(OUT_GFX, name)

        header, _ = read_dds_header(src)
        atlas = Image.open(src).convert("RGBA")
        fw = atlas.width // 29
        if fw != px:
            raise SystemExit(f"{name}: 帧宽 {fw} 与预期 {px} 不符，布局可能变了")

        frame = make_frame(px, font_path, ratio)
        new_atlas = atlas.copy()
        new_atlas.paste(frame, (FRAME_INDEX * fw, 0))
        write_dds(dst, new_atlas, header)

        print(f"{name}: {atlas.width}x{atlas.height} -> frame {FRAME_INDEX} 替换, {os.path.getsize(dst)} bytes")

    # 单独导一张放大的预览图，方便肉眼验
    preview = make_frame(256, FONT_SONG, 0.68)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(os.path.join(root, "docs", "images"), exist_ok=True)
    preview.save(os.path.join(root, "docs", "images", "religion_icon_preview.png"))
    print("preview: icon_preview.png")


if __name__ == "__main__":
    main()
