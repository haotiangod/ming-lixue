#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从补充汉化包 1999055990 导入汉文化名字池到本 mod 的 zz_lixue_cultures.txt。

为什么需要：
    截图实测顾问/随机继承人姓名显示成 `Kekuan Bai`/`GoogCat` 等罗马字——
    根因是本 mod 的 `src/religion/common/cultures/zz_lixue_cultures.txt`
    里 14 个汉文化的 male_names/female_names 是原版罗马字。
    补充汉化包 1999055990 的 `common/cultures/00_cultures.txt` 已把这些名字
    编成 EU4 双字节补丁中文（如 `Zhanji` -> 瞻基），但整份覆盖 1.9MB 风险大。

做法：
    1. 从补充包只读提取 14 个汉文化的 male_names/female_names 名字，
       用 tools/eu4_loc.decode_char 解成中文（先例：Zhanji=瞻基，实测）。
    2. 写回本 mod 源文件对应段，中文用 `«…»` 标记，由构建期
       tools/eu4_bytes.encode_marked 编成同款字节（与补充包逐字节一致）。
    3. 不动 dynasty_names / primary / graphical_culture 等非名字字段。

用法：
    python tools/import_culture_names.py --check   # 只报告差异，不写
    python tools/import_culture_names.py           # 写回源文件
"""

import argparse
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)
import eu4_loc  # noqa: E402

SUPPLEMENT = os.path.join(
    os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
    "Steam", "steamapps", "workshop", "content", "236850", "1999055990",
    "common", "cultures", "00_cultures.txt",
)
TARGET = os.path.join(ROOT, "src", "religion", "common", "cultures", "zz_lixue_cultures.txt")

HAN_CULTURES = [
    "chihan", "cantonese", "jin", "wu", "chimin", "hakka", "gan", "xiang",
    "sichuanese", "jianghuai", "xibei", "hubei", "zhongyuan", "shandong_culture",
]
MARK_OPEN, MARK_CLOSE = "«", "»"


def decode_eu4_bytes(raw: bytes) -> str:
    """把一段 EU4 双字节补丁编码还原成明文。"""
    out = []
    i = 0
    while i < len(raw):
        c = raw[i]
        if c in (0x10, 0x11, 0x12, 0x13) and i + 2 < len(raw):
            out.append(eu4_loc.decode_char(c, chr(raw[i + 1]), chr(raw[i + 2])))
            i += 3
        else:
            out.append(chr(c))
            i += 1
    return "".join(out)


def extract_block(data: bytes, culture: str, key: str):
    """从补充包 bytes 里取某文化某名字块，返回明文中文名列表。"""
    # 先定位文化段（缩进 2 空格 + 名 + ' = {'）
    pat = re.compile(rb"(?m)^  " + re.escape(culture.encode()) + rb"\s*=\s*\{")
    m = pat.search(data)
    if not m:
        raise RuntimeError("补充包缺少文化段: %s" % culture)
    start = m.end()
    # 文化段结束 = 下一个同级 '  xxx = {' 或 '}' 顶层闭合（近似：到下一个 2 空格块）
    nxt = re.search(rb"(?m)^  [a-z_]+\s*=\s*\{", data[start:])
    seg = data[start:start + nxt.start()] if nxt else data[start:]

    km = re.search(re.escape(key.encode()) + rb"\s*=\s*\{", seg)
    if not km:
        raise RuntimeError("补充包 %s 缺少 %s" % (culture, key))
    ks = km.end()
    ke = seg.find(b"}", ks)
    if ke < 0:
        raise RuntimeError("补充包 %s/%s 块未闭合" % (culture, key))
    body = seg[ks:ke]
    names = re.findall(rb'"([^"]*)"', body)
    return [decode_eu4_bytes(n) for n in names]


def replace_names_in_source(text: str, culture: str, key: str, names) -> str:
    """替换本 mod 源文件里某文化某名字块的内容。"""
    pat = re.compile(r"(?m)^(\s*)" + re.escape(culture) + r"\s*=\s*\{")
    m = pat.search(text)
    if not m:
        raise RuntimeError("源文件缺少文化段: %s" % culture)
    indent = m.group(1)
    cstart = m.end()
    # 文化段结束：下一个同级 '<indent>xxx = {'（indent 为 1 tab）
    nxt = re.search(r"(?m)^\t[a-z_]+\s*=\s*\{", text[cstart:])
    cend = cstart + nxt.start() if nxt else len(text)
    seg = text[cstart:cend]

    kpat = re.compile(r"(\t\t" + re.escape(key) + r"\s*=\s*\{)(.*?)(\n\t\t\})", re.S)
    km = kpat.search(seg)
    if not km:
        raise RuntimeError("源文件 %s 缺少 %s" % (culture, key))

    # 每行 4~6 个名字，保持可读性
    lines = []
    line = "\t\t\t"
    for n in names:
        # [2026-11-28] 引号必需：补充包与天朝日不落的编码名都是 `"\x10.."` 带引号。
        # 我们此前写裸 `«瞻基»`，构建编码后是无引号裸字节，游戏里仍显示罗马字。
        tok = '"' + MARK_OPEN + n + MARK_CLOSE + '" '
        if len(line) + len(tok) > 110:
            lines.append(line.rstrip())
            line = "\t\t\t" + tok
        else:
            line += tok
    if line.strip():
        lines.append(line.rstrip())
    new_block = km.group(1) + "\n" + "\n".join(lines) + km.group(3)
    new_seg = seg[:km.start()] + new_block + seg[km.end():]
    return text[:cstart] + new_seg + text[cend:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只检查差异，不写文件")
    args = ap.parse_args()

    if not os.path.isfile(SUPPLEMENT):
        print("补充汉化包不存在:", SUPPLEMENT)
        return 2
    data = open(SUPPLEMENT, "rb").read()
    # ref/notes/ENGINE-FACTS.md:98：cultures 文件是 CP1252/Latin-1 + 特殊转码
    # 中文混合，整体 UTF-8 解码会失败——用 latin-1 无损读入。
    raw = open(TARGET, "rb").read()
    # 历史遗留：文件里 29 个 Latin-1 变音字母（ê/ö/ü/Ö 等，码位与 CP1252 同），
    # 使整份不是合法 UTF-8；而构建期 encode_marked 要求 UTF-8（见
    # tools/eu4_bytes.py 的 text = data.decode('utf-8')）。这里 Latin-1 解码后
    # 重编 UTF-8——显示字符不变（Lê/Dön-yön/Phüntso…），只修编码合法性。
    text = raw.decode("latin-1")

    src = text
    total = 0
    for culture in HAN_CULTURES:
        for key in ("male_names", "female_names"):
            names = extract_block(data, culture, key)
            src = replace_names_in_source(src, culture, key, names)
            total += len(names)
            print("%-18s %-12s %4d 个名字，样例: %s" % (
                culture, key, len(names), "、".join(names[:3])))

    if args.check:
        print("--check：%d 个名字待导入；源文件内容未改。" % total)
        return 0 if src != text else 1

    open(TARGET, "w", encoding="utf-8", newline="\n").write(src)
    print("已写入 %s（共 %d 个名字）" % (TARGET, total))
    return 0


if __name__ == "__main__":
    sys.exit(main())
