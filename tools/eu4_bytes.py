#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 UTF-8 文本里的 `«…»` 标记编成 EU4 双字节补丁的原始字节。

为什么需要：
    EU4 的 `history/countries` 与 `define_ruler` / `define_heir` 里的 `name` / `dynasty`
    **不走 localisation**，写 loc 键只会原样显示键名（2026-11-27 实测：
    `name = "lixue_summon_name"` 在宫廷面板显示为 `lixue_summon_name`）。
    要显示中文，只能像补充汉化包 1999055990 那样直接写双字节补丁编码字节。
    先例：该包 `history/countries/MNG - Ming.txt` 的 `name = "元璋"`（字节 10 43 51 10 8b 74）。

编码规则与 `tools/rebuild_han.py:cap_bytes` 同源（EU4 1.26+ special escape）：
    cp >= 0x100 拆成 low/high；escape ∈ {0x10,0x11,0x12,0x13} 由 internalChars 决定；
    0x11 → low += 14；0x12 → high += -9；0x13 → 两者都加。

用法：
    from eu4_bytes import encode_marked
    out = encode_marked(data)   # data: bytes（UTF-8 源文件）；返回 bytes
"""

import importlib.util
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("eu4_loc", os.path.join(_HERE, "eu4_loc.py"))
eu4_loc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(eu4_loc)

OPEN = "«"
CLOSE = "»"


def encode_text(text):
    """把一个字符串编成 EU4 双字节补丁的原始字节。"""
    out = bytearray()
    for ch in text:
        cp = ord(ch)
        if cp < 0x100:
            out.append(cp)
            continue
        low, high = cp & 0xFF, (cp >> 8) & 0xFF
        esc = 0x10
        if high in eu4_loc.INTERNAL_CHARS_UTF8:
            esc += 2
        if low in eu4_loc.INTERNAL_CHARS_UTF8:
            esc += 1
        if esc == 0x11:
            low += eu4_loc.LOW_BYTE_OFFSET
        elif esc == 0x12:
            high += eu4_loc.HIGH_BYTE_OFFSET
        elif esc == 0x13:
            low += eu4_loc.LOW_BYTE_OFFSET
            high += eu4_loc.HIGH_BYTE_OFFSET
        out += bytes([esc, low & 0xFF, high & 0xFF])
    return bytes(out)


def encode_marked(data):
    """把 bytes 里所有 `«中文»` 替换成编码字节；没有标记时原样返回。

    `dynasty = "«…»"` 会在编码字节前加 `0xBF`：这是双字节补丁的「姓在前」标记。
    先例：天朝日不落（1728520255）与风云世纪两千年（2935149060）的
    `history/countries/MNG - Ming.txt`，dynasty 字节为 `bf 10 31 67`（朱），
    name 只写名（`10 43 51 10 8b 74` 元璋），游戏内显示「朱元璋」。
    基础汉化包 1999055990 的 dynasty 不带 bf，显示为「元璋 朱」——差别即在此字节。
    """
    if OPEN.encode("utf-8") not in data:
        return data
    text = data.decode("utf-8")
    out = bytearray()
    i = 0
    n = len(text)
    while i < n:
        if text[i] == OPEN:
            j = text.find(CLOSE, i + 1)
            if j == -1:
                out += text[i].encode("utf-8")
                i += 1
                continue
            look = text[max(0, i - 32):i]
            if re.search(r'dynasty\s*=\s*"\s*$', look):
                out += b"\xbf"
            out += encode_text(text[i + 1:j])
            i = j + 1
        else:
            out += text[i].encode("utf-8")
            i += 1
    return bytes(out)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(encode_text(sys.argv[1]).hex())
    else:
        print("用法: python tools/eu4_bytes.py 中文")
