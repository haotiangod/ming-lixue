#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""汉地省份发展度重分配生成器。

用途
    把「汉地」（明代两京十三省）现有省份的 base_tax / base_production /
    base_manpower 按统一系数放大，使汉地 dev 合计达到目标值。

为什么整份复制
    EU4 的 history/provinces/*.txt 是「整份替换」语义：mod 里放一个同名文件，
    原版那份就不再被读取。所以这里不是写补丁，是把原版文件整份复制过来、
    只改 dev 三行，其余（owner / culture / religion / 贸易品 / 历史日期块）原样保留。

口径
    汉地 = superregion china_superregion 的三个 region（north_china / south_china /
    xinan）下的全部 area，去掉 taiwan_area。原版共 107 省，dev 合计 1069。

用法
    python tools/gen_dev_rebalance.py            # 目标 2350
    python tools/gen_dev_rebalance.py 2300       # 指定目标
    python tools/gen_dev_rebalance.py --dry-run  # 只打印统计，不写文件
"""

import os
import json
import re
import sys
import glob

EU4 = r"C:\Program Files (x86)\Steam\steamapps\common\Europa Universalis IV"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(HERE, "mod", "history", "provinces")

DEFAULT_TARGET = 2350

DROP_AREAS = {"taiwan_area"}


def strip_comments(text):
    out = []
    for line in text.split("\n"):
        quote = False
        buf = []
        for ch in line:
            if ch == '"':
                quote = not quote
            if ch == "#" and not quote:
                break
            buf.append(ch)
        out.append("".join(buf))
    return "\n".join(out)


def parse_blocks(text):
    s = strip_comments(text)
    res = {}
    i = 0
    while True:
        m = re.compile(r"([A-Za-z_0-9]+)\s*=\s*\{").search(s, i)
        if not m:
            break
        k = m.end() - 1
        depth = 0
        j = k
        while j < len(s):
            if s[j] == "{":
                depth += 1
            elif s[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        res[m.group(1)] = s[k + 1:j]
        i = j + 1
    return res


def ids_of(body):
    return [int(x) for x in re.findall(r"\b(\d{1,4})\b", body)]


def handi_ids():
    """返回汉地省份 id 集合（原版地图口径）。"""
    mp = os.path.join(EU4, "map")
    areas = parse_blocks(open(os.path.join(mp, "area.txt"), encoding="utf-8-sig").read())
    regions = parse_blocks(open(os.path.join(mp, "region.txt"), encoding="utf-8-sig").read())
    supers = parse_blocks(open(os.path.join(mp, "superregion.txt"), encoding="utf-8-sig").read())
    ids = set()
    for region in re.findall(r"([A-Za-z_0-9]+_region)", supers.get("china_superregion", "")):
        for area in re.findall(r"\b([A-Za-z_0-9]+_area)\b", regions.get(region, "")):
            if area in DROP_AREAS:
                continue
            ids.update(ids_of(areas.get(area, "")))
    return ids


DEV_KEYS = ("base_tax", "base_production", "base_manpower")


def read_dev(text):
    """读无日期行的三行 dev（忽略日期块内的同名键）。"""
    vals = {}
    for key in DEV_KEYS:
        m = re.search(r"(?m)^%s\s*=\s*(\d+)" % key, text)
        vals[key] = int(m.group(1)) if m else 1
    return vals


def split_total(weights, total):
    """把 total 按权重拆成整数，最大余数法，保证每项 >= 1 且合计 == total。"""
    n = len(weights)
    if total < n:
        raise ValueError("dev 总数小于省份数，无法每省至少 1")
    base = [1] * n
    rest = total - n
    sw = sum(weights)
    if sw <= 0:
        weights = [1] * n
        sw = n
    raw = [rest * w / sw for w in weights]
    got = [int(x) for x in raw]
    left = rest - sum(got)
    order = sorted(range(n), key=lambda i: raw[i] - got[i], reverse=True)
    for i in order[:left]:
        got[i] += 1
    return [base[i] + got[i] for i in range(n)]


def scale_province(old, target):
    """把三值按比例放大到合计 target。"""
    total_old = sum(old[k] for k in DEV_KEYS)
    weights = [old[k] for k in DEV_KEYS]
    new = split_total(weights, target)
    return dict(zip(DEV_KEYS, new))


def find_files(ids):
    """id -> 原版省份文件路径。"""
    out = {}
    for path in glob.glob(os.path.join(EU4, "history", "provinces", "*.txt")):
        m = re.match(r"(\d+)", os.path.basename(path))
        if not m:
            continue
        pid = int(m.group(1))
        if pid in ids:
            out[pid] = path
    return out


def rewrite(text, newdev):
    for key in DEV_KEYS:
        text = re.sub(r"(?m)^%s\s*=\s*\d+.*$" % key, "%s = %d" % (key, newdev[key]), text, count=1)
    return text


def main():
    args = [a for a in sys.argv[1:]]
    dry = "--dry-run" in args
    args = [a for a in args if not a.startswith("--")]
    target = int(args[0]) if args else DEFAULT_TARGET

    ids = handi_ids()
    files = find_files(ids)
    missing = sorted(ids - set(files))
    if missing:
        print("警告：这些 id 找不到省份文件：%s" % " ".join(map(str, missing)))

    old_total = 0
    records = []
    for pid in sorted(files):
        text = open(files[pid], encoding="utf-8-sig").read()
        old = read_dev(text)
        old_total += sum(old.values())
        records.append((pid, files[pid], text, old))

    if not records:
        raise SystemExit("没找到任何汉地省份文件，检查 EU4 路径")

    factor = target / old_total
    # 第一步：按比例取整
    plan = []
    for pid, path, text, old in records:
        old_sum = sum(old.values())
        plan.append([pid, path, text, old, old_sum * factor])
    # 第二步：整数化并让合计正好等于 target
    ints = [int(round(p[4])) for p in plan]
    diff = target - sum(ints)
    order = sorted(range(len(plan)), key=lambda i: plan[i][4] - ints[i], reverse=True)
    idx = 0
    while diff != 0:
        i = order[idx % len(order)]
        step = 1 if diff > 0 else -1
        if ints[i] + step >= 3:          # 原版最低 3，不压到 3 以下
            ints[i] += step
            diff -= step
        idx += 1
        if idx > len(order) * 4 and diff != 0:
            # 兜底：直接平摊
            base = target // len(ints)
            ints = [base] * len(ints)
            ints[0] += target - base * len(ints)
            diff = 0

    new_total = 0
    written = 0
    targets = {}
    for (pid, path, text, old, _raw), tgt in zip(plan, ints):
        newdev = scale_province(old, tgt)
        targets[str(pid)] = [newdev["base_tax"], newdev["base_production"], newdev["base_manpower"]]
        new_total += sum(newdev.values())
        if dry:
            continue
        os.makedirs(OUT_DIR, exist_ok=True)
        out_text = rewrite(text, newdev)
        dst = os.path.join(OUT_DIR, os.path.basename(path))
        with open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write(out_text)
        written += 1

    if not dry:
        os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
        with open(os.path.join(HERE, "data", "dev_targets.json"), "w", encoding="utf-8") as f:
            json.dump(targets, f, ensure_ascii=False, indent=0, sort_keys=True)
            f.write("\n")

    print("汉地省份 %d 个，原 dev 合计 %d，目标 %d，系数 %.4f" % (len(plan), old_total, target, factor))
    print("新 dev 合计 %d，%s %d 个文件" % (new_total, "将写入" if dry else "已写入", len(plan) if dry else written))
    print("输出目录：%s" % OUT_DIR)


if __name__ == "__main__":
    main()
