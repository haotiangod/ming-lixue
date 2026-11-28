# -*- coding: utf-8 -*-
"""给本 mod 的 14 个汉文化补 dynasty_names（姓氏，带 0xBF 姓前标记）。

依据：风云世纪两千年（工坊 2935149060）common/cultures/02_cultures.txt 的
chihan/jianghuai 等汉文化都只有 dynasty_names，且每条姓氏前是 0xBF
（`"¿李"` 原始字节 `22 bf <李的补丁编码> 22`），游戏内随机顾问/配偶即显示
「姓 名」。本 mod 的汉文化此前没有 dynasty_names，姓氏回退到 leader_names，
而 leader_names 的 0xBF 在生成姓名时被剥掉，故显示「名 姓」。

做法：只读提取风云 14 汉文化的 dynasty_names，按原文件的
「2 空格缩进 + 6 空格名字」格式，用补丁原始字节写回
src/religion/common/cultures/00_cultures.txt 各文化段，姓氏前加单字节 0xBF。
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import eu4_loc                       # noqa: E402
from eu4_bytes import encode_text    # noqa: E402

FY = os.path.join(
    os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
    "Steam", "steamapps", "workshop", "content", "236850", "2935149060",
    "common", "cultures",
)
TARGET = os.path.join(ROOT, "src", "religion", "common", "cultures", "00_cultures.txt")
HANS = ["chihan", "cantonese", "jin", "wu", "chimin", "hakka", "gan", "xiang",
        "sichuanese", "jianghuai", "xibei", "hubei", "zhongyuan", "shandong_culture"]


def decode_eu4(raw):
    return eu4_loc.decode_text(raw.decode("latin-1"))


def culture_block(raw, cult):
    m = re.search(rb"(?m)^[ \t]*" + re.escape(cult.encode()) + rb"\s*=\s*\{", raw)
    if not m:
        return None, None
    i = m.end()
    depth = 1
    start = i
    while i < len(raw) and depth > 0:
        c = raw[i:i + 1]
        if c == b"{":
            depth += 1
        elif c == b"}":
            depth -= 1
        i += 1
    return m.end(), i - 1  # body start, body end (before closing brace)


def names_in(body, key):
    m = re.search(re.escape(key.encode()) + rb"\s*=\s*\{", body)
    if not m:
        return None
    i = m.end()
    depth = 1
    start = i
    while i < len(body) and depth > 0:
        c = body[i:i + 1]
        if c == b"{":
            depth += 1
        elif c == b"}":
            depth -= 1
        i += 1
    return [decode_eu4(x).lstrip("\u00bf") for x in re.findall(rb'"([^"]*)"', body[start:i - 1])]


def load_fy():
    out = {}
    for fn in sorted(os.listdir(FY)):
        fp = os.path.join(FY, fn)
        if not os.path.isfile(fp):
            continue
        raw = open(fp, "rb").read()
        for c in HANS:
            if c in out:
                continue
            start, end = culture_block(raw, c)
            if start is None:
                continue
            body = raw[start:end]
            ns = names_in(body, "dynasty_names")
            if ns:
                out[c] = ns
    return out


def block_bytes(surnames):
    lines = []
    line = "      "
    for s in surnames:
        tok = b'"\xbf' + encode_text(s) + b'" '
        if len(line) + len(tok) > 110:
            lines.append(line.rstrip())
            line = "      " + tok.decode("latin-1")
        else:
            line += tok.decode("latin-1")
    if line.strip():
        lines.append(line.rstrip())
    text = "    dynasty_names = {\n" + "\n".join(lines) + "\n    }\n"
    return text.encode("latin-1")


def main():
    fy = load_fy()
    fallback = fy.get("chihan") or fy.get("zhongyuan")
    raw = open(TARGET, "rb").read()
    total = 0
    for c in HANS:
        start, end = culture_block(raw, c)
        if start is None:
            print("跳过（找不到文化段）:", c)
            continue
        body = raw[start:end]
        if re.search(rb"dynasty_names\s*=\s*\{", body):
            print("已存在 dynasty_names，跳过:", c)
            continue
        surnames = fy.get(c) or fallback
        # 在 primary = ... 行之后插入；没有 primary 就插在段首
        m = re.search(rb"(?m)^[ \t]*primary\s*=\s*\S+[^\n]*\n", body)
        pos = start + (m.end() if m else 0)
        raw = raw[:pos] + block_bytes(surnames) + raw[pos:]
        # 重新定位后续文化（字节已变）
        total += 1
        print("%-18s 写入 %3d 个姓氏，样例: %s" % (c, len(surnames), "、".join(surnames[:5])))
    open(TARGET, "wb").write(raw)
    print("完成：%d 个文化已补 dynasty_names（含 0xBF 姓前标记）" % total)


if __name__ == "__main__":
    main()
