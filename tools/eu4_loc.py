#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EU4 双字节补丁 localisation 编码器 / 解码器。

算法来源（照抄，不是自创）：
  https://gist.github.com/bruceCzK/96ad6e054111f929ed67291552d36334
  https://github.com/matanki-saito/EU4SpecialEscape
  EU4dll (matanki-saito) 配套的 special escape。

规则（EU4 1.26+ / newVersion）：
  1. 文件层是 UTF-8 + BOM。
  2. 码点 < 0x100 的字符原样输出（本文件按 UTF-8 存，故 0x80-0xFF 会变成 2 字节）。
  3. 码点 >= 0x100 的 BMP 字符拆成 low = cp & 0xFF、high = cp >> 8，
     前面加一个标记字节 escape ∈ {0x10,0x11,0x12,0x13}：
        high 在 internalChars 里 -> escape += 2
        low  在 internalChars 里 -> escape += 1
  4. 转义后的偏移：
        0x11: low  += 14      (1.26 之前是 15)
        0x12: high += -9
        0x13: low += 14, high += -9
  5. 0x80-0x9F 的字节按 CP1252 映射成 Unicode 码位再存（否则是控制字符，文件会坏）。

用法：
  python tools/eu4_loc.py encode  <明文.yml> [输出.yml]   # 明文 -> 游戏可读
  python tools/eu4_loc.py decode  <游戏.yml> [输出.yml]   # 游戏文件 -> 明文（检查用）
  python tools/eu4_loc.py verify  <明文.yml>              # 编码再解码，自检是否无损
  python tools/eu4_loc.py check   <目录>                  # 扫描目录里所有 yml 是否存在危险字节
"""

import sys
import os
import glob

# internalChars：会被 EU4 文本语法或引擎吃掉 / 误解的字节
INTERNAL_CHARS = [
    0x00, 0x0A, 0x0D, 0x20, 0x22, 0x24, 0x40, 0x5B, 0x5C, 0x7B, 0x7D, 0x7E,
    0x80, 0xA3, 0xA4, 0xA7, 0xBD, 0x3B, 0x5D, 0x5F, 0x3D, 0x23,
]
# toUtf8 时额外加入 0x2F（'/'），否则省份名会出错
INTERNAL_CHARS_UTF8 = INTERNAL_CHARS + [0x2F]

CP1252_TO_UNICODE = {
    0x80: 0x20AC, 0x82: 0x201A, 0x83: 0x0192, 0x84: 0x201E, 0x85: 0x2026,
    0x86: 0x2020, 0x87: 0x2021, 0x88: 0x02C6, 0x89: 0x2030, 0x8A: 0x0160,
    0x8B: 0x2039, 0x8C: 0x0152, 0x8E: 0x017D, 0x91: 0x2018, 0x92: 0x2019,
    0x93: 0x201C, 0x94: 0x201D, 0x95: 0x2022, 0x96: 0x2013, 0x97: 0x2014,
    0x98: 0x02DC, 0x99: 0x2122, 0x9A: 0x0161, 0x9B: 0x203A, 0x9C: 0x0153,
    0x9E: 0x017E, 0x9F: 0x0178,
}
UNICODE_TO_CP1252 = {v: k for k, v in CP1252_TO_UNICODE.items()}

LOW_BYTE_OFFSET = 14      # EU4 1.26+；1.26 之前是 15
HIGH_BYTE_OFFSET = -9


def encode_char(ch):
    """把一个字符编码成 EU4 双字节补丁的表示（字符串，可能是 1 或 3 个码位）。"""
    cp = ord(ch)
    if cp < 0x100:
        # Latin-1 范围原样保留；文件按 UTF-8 存，所以 0x80-0xFF 自然变成 2 字节
        return ch
    if cp > 0xFFFF:
        raise ValueError('非 BMP 字符无法编码: %r (U+%04X)' % (ch, cp))

    low = cp & 0xFF
    high = (cp >> 8) & 0xFF

    escape = 0x10
    if high in INTERNAL_CHARS_UTF8:
        escape += 2
    if low in INTERNAL_CHARS_UTF8:
        escape += 1

    if escape == 0x11:
        low += LOW_BYTE_OFFSET
    elif escape == 0x12:
        high += HIGH_BYTE_OFFSET
    elif escape == 0x13:
        low += LOW_BYTE_OFFSET
        high += HIGH_BYTE_OFFSET

    low = CP1252_TO_UNICODE.get(low, low)
    high = CP1252_TO_UNICODE.get(high, high)
    return chr(escape) + chr(low) + chr(high)


def decode_char(escape, b1, b2):
    """把 (标记, 第1字节, 第2字节) 还原成一个字符。"""
    low = UNICODE_TO_CP1252.get(ord(b1), ord(b1))
    high = UNICODE_TO_CP1252.get(ord(b2), ord(b2))

    if escape == 0x11:
        low -= LOW_BYTE_OFFSET
    elif escape == 0x12:
        high -= HIGH_BYTE_OFFSET
    elif escape == 0x13:
        low -= LOW_BYTE_OFFSET
        high -= HIGH_BYTE_OFFSET

    cp = (high << 8) | low
    return chr(cp)


def encode_text(text):
    out = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        out.append(encode_char(ch))
        i += 1
    return ''.join(out)


def decode_text(text):
    out = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        cp = ord(ch)
        if 0x10 <= cp <= 0x13 and i + 2 < n:
            out.append(decode_char(cp, text[i + 1], text[i + 2]))
            i += 3
        else:
            out.append(ch)
            i += 1
    return ''.join(out)


def read_text(path):
    raw = open(path, 'rb').read()
    if raw.startswith(b'\xef\xbb\xbf'):
        raw = raw[3:]
    return raw.decode('utf-8').replace('\r\n', '\n')


def write_encoded(path, text):
    data = encode_text(text).encode('utf-8')
    open(path, 'wb').write(b'\xef\xbb\xbf' + data)


def cmd_encode(src, dst=None):
    dst = dst or src
    text = read_text(src)
    write_encoded(dst, text)
    print('encoded: %s (%d chars)' % (dst, len(text)))


def cmd_decode(src, dst=None):
    text = decode_text(read_text(src))
    if dst:
        open(dst, 'wb').write(b'\xef\xbb\xbf' + text.encode('utf-8'))
        print('decoded -> %s' % dst)
    else:
        sys.stdout.write(text)


def cmd_verify(src):
    text = read_text(src)
    enc = encode_text(text)
    back = decode_text(enc)
    ok = (back == text)
    print('%s: %s' % (src, 'OK 无损' if ok else 'FAIL 不一致'))
    if not ok:
        for i, (a, b) in enumerate(zip(text, back)):
            if a != b:
                print('  首个差异 @%d: %r -> %r' % (i, a, b))
                break
    return ok


def cmd_check(directory):
    bad = 0
    for f in glob.glob(os.path.join(directory, '**', '*.yml'), recursive=True):
        raw = open(f, 'rb').read()
        if raw.startswith(b'\xef\xbb\xbf'):
            raw = raw[3:]
        try:
            txt = raw.decode('utf-8')
        except UnicodeDecodeError as e:
            print('FAIL 非 UTF-8: %s (%s)' % (f, e))
            bad += 1
            continue
        # 检查值里是否残留裸的 0x0A/0x0D/0x00 之类
        for i, ch in enumerate(txt):
            cp = ord(ch)
            if cp in (0x00, 0x0A, 0x0D) and i > 0:
                prev = txt[i - 1]
                if ord(prev) < 0x10 or ord(prev) > 0x13:
                    print('WARN 裸控制字符 U+%04X: %s @%d' % (cp, f, i))
                    bad += 1
                    break
    print('扫描完成，问题文件 %d 个' % bad)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    if cmd == 'encode':
        cmd_encode(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == 'decode':
        cmd_decode(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == 'verify':
        for p in sys.argv[2:]:
            cmd_verify(p)
    elif cmd == 'check':
        cmd_check(sys.argv[2])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
