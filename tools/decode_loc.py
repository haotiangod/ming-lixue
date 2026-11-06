"""把三字节位图编码的中文本地化还原成人能读的文本（只读，不写回）。

编码：0x10 + 低字节 + 高字节（三个字节一个字）→ Unicode 码位 = 低 | (高 << 8)
用法：
    python tools/decode_loc.py <文件> [正则] [最大行数]
"""
import sys, re

def decode(raw: bytes) -> str:
    out = []
    i = 0
    n = len(raw)
    while i < n:
        b = raw[i]
        if b == 0x10 and i + 2 < n:
            lo, hi = raw[i + 1], raw[i + 2]
            cp = lo | (hi << 8)
            # 只接受合理的 CJK / 全角范围，否则按原文输出
            if 0x4E00 <= cp <= 0x9FFF or 0x3000 <= cp <= 0x303F or 0xFF00 <= cp <= 0xFFEF:
                out.append(chr(cp))
                i += 3
                continue
        try:
            out.append(bytes([b]).decode('ascii'))
        except UnicodeDecodeError:
            out.append('?')
        i += 1
    return ''.join(out)

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    path = sys.argv[1]
    pat = sys.argv[2] if len(sys.argv) > 2 else None
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    text = decode(open(path, 'rb').read())
    rx = re.compile(pat) if pat else None
    shown = 0
    for line in text.split('\n'):
        if rx and not rx.search(line):
            continue
        if not line.strip():
            continue
        print(line.rstrip())
        shown += 1
        if shown >= limit:
            break

if __name__ == '__main__':
    main()
