#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成 mod 缩略图 mod/thumbnail.png（1024x1024）。

EU4 启动器读 .mod 文件里的 picture="thumbnail.png"，图放在 mod 根目录。
参考样本（大明·经纬万邦）：1024x1024 RGB PNG。

纯程序绘制，不依赖外部素材，重跑结果一致（固定随机种子）。
用法：python tools/make_thumbnail.py
"""

import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SIZE = 1024
SEED = 7
CENTER_Y = 468  # 环心略高于画布中心，给底部标签留白

# 色板：暗褐黑底 + 金
BG_INNER = np.array([52, 39, 28], dtype=np.float32)
BG_OUTER = np.array([9, 7, 6], dtype=np.float32)
GOLD = (198, 158, 74)
GOLD_LIGHT = (240, 215, 145)
INK_RED = (74, 24, 16)

FONT_SONG = r"C:/Windows/Fonts/STZHONGS.TTF"   # 华文中宋
FONT_LATIN = r"C:/Windows/Fonts/Deng.ttf"      # 等线


def radial_background():
    """中心亮、边缘暗的径向渐变，叠低频纸纹与高频噪点。"""
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    c = SIZE / 2.0
    dist = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / (SIZE * 0.70)
    t = np.clip(dist, 0.0, 1.0) ** 1.35

    img = BG_INNER[None, None, :] * (1 - t[..., None]) + BG_OUTER[None, None, :] * t[..., None]

    rng = np.random.default_rng(SEED)
    # 高频颗粒
    img += rng.normal(0.0, 4.2, (SIZE, SIZE, 1))
    # 低频纸纹：小图放大后高斯模糊
    low = rng.normal(0.0, 1.0, (16, 16)).astype(np.float32)
    low = (low - low.min()) / (low.max() - low.min() + 1e-6)
    low = np.array(
        Image.fromarray((low * 255).astype(np.uint8)).resize((SIZE, SIZE), Image.BICUBIC),
        dtype=np.float32,
    )
    low = low / 255.0 - 0.5
    img += (low * 9.0)[..., None]

    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def add_center_glow(img, radius=300, color=INK_RED, alpha=150):
    """中心暗红晕，让金字压得住底。"""
    layer = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = SIZE / 2
    cy = CENTER_Y
    d.ellipse([c - radius, cy - radius, c + radius, cy + radius], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius * 0.42))
    return Image.alpha_composite(img.convert("RGBA"), layer)


def draw_frame_and_rings(img):
    layer = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = SIZE / 2

    cy = CENTER_Y

    # 外框双线
    d.rectangle([44, 44, SIZE - 44, SIZE - 44], outline=GOLD + (78,), width=2)
    d.rectangle([53, 53, SIZE - 53, SIZE - 53], outline=GOLD + (38,), width=1)

    # 中央三环
    for r, w, a in ((292, 3, 150), (281, 1, 85), (247, 1, 40)):
        d.ellipse([c - r, cy - r, c + r, cy + r], outline=GOLD + (a,), width=w)

    # 环上四个方位短刻线
    for ang in (0, 90, 180, 270):
        rad = np.deg2rad(ang)
        x1 = c + np.cos(rad) * 281
        y1 = cy + np.sin(rad) * 281
        x2 = c + np.cos(rad) * 310
        y2 = cy + np.sin(rad) * 310
        d.line([x1, y1, x2, y2], fill=GOLD_LIGHT + (170,), width=3)

    return Image.alpha_composite(img, layer)


def draw_glyph(img):
    """中央「理」字，金色，带轻微发光。"""
    layer = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = SIZE / 2
    cy = CENTER_Y

    font = ImageFont.truetype(FONT_SONG, 344)
    ch = "理"
    box = d.textbbox((0, 0), ch, font=font)
    w = box[2] - box[0]
    h = box[3] - box[1]
    # 用实际墨迹边界做视觉居中（略上移，给底部标签留位）
    pos = (c - w / 2 - box[0], cy - h / 2 - box[1])
    d.text(pos, ch, font=font, fill=GOLD_LIGHT + (255,))

    # 发光：同样内容模糊后按透明度衰减叠加
    glow = layer.filter(ImageFilter.GaussianBlur(9))
    glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.60)))
    img = Image.alpha_composite(img, glow)
    return Image.alpha_composite(img, layer)


def draw_label(img):
    """底部装饰线与拉丁字母标签（字距拉开）。"""
    layer = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = SIZE / 2

    y = 838
    d.line([c - 118, y, c + 118, y], fill=GOLD + (120,), width=2)
    d.ellipse([c - 4, y - 4, c + 4, y + 4], fill=GOLD_LIGHT + (200,))

    text = "MING LIXUE"
    font = ImageFont.truetype(FONT_LATIN, 27)
    tracking = 10.0
    widths = [d.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = c - total / 2
    for ch, w in zip(text, widths):
        if ch != " ":
            d.text((x, y + 22), ch, font=font, fill=GOLD + (195,))
        x += w + tracking

    return Image.alpha_composite(img, layer)


def add_vignette(img, strength=0.85):
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    c = SIZE / 2
    dist = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / (SIZE * 0.62)
    v = np.clip(dist - 0.35, 0, 1) ** 1.6
    arr = np.array(img.convert("RGB"), dtype=np.float32)
    arr *= (1.0 - v[..., None] * strength)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def main():
    img = radial_background()
    img = add_center_glow(img)
    img = draw_frame_and_rings(img)
    img = draw_glyph(img)
    img = draw_label(img)
    img = add_vignette(img)

    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mod", "thumbnail.png")
    img.convert("RGB").save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
