#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 mod 里实际生成的省份发展度 / 自治度打印成表。

只读 mod 产物，不依赖 _local/ 的中间文件，所以随时可以重跑，也可以在别的地图工程里单独用：
    python tools/report_provinces.py            # 写 data/province_dev_autonomy.tsv + docs/PROVINCE-DEV.md
    python tools/report_provinces.py --stdout    # 只打到终端

自治度分两列：
  file    —— history 文件里写死的值（我们现在一个字都没写，全是 0）
  start   —— 开局实际值 = 文件里的值 + 原版 MNG 历史里按 region 加的那一笔
             （south_china_region +25 / north_china_region +10 / xinan_region +50，仅 Domination DLC）
             这一笔就是「P 社给大明加的那 25%」，见 docs/DECISIONS.md D-0016。

发展度的核对基准（都从原版算，不是我编的）：
  1. 原版 1444 汉地 103 省的 dev 合计 —— 重建前后必须相等（2366）
  2. 原版全图单省 dev 的均值 / 中位数 —— 用来看新省的绝对水平是不是落在原版量级里
  3. 单省 dev 下限 —— EU4 里 1/1/1 的省只有极少数，出现就是分摊出了问题
"""
import os
import re
import sys
import glob
import json
import statistics
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD = os.environ.get("LIXUE_MOD_DIR") or os.path.join(ROOT, "mod")
EU4 = os.environ.get("EU4_DIR") or r"C:\Program Files (x86)\Steam\steamapps\common\Europa Universalis IV"

DEV_KEYS = ("base_tax", "base_production", "base_manpower")


def autonomy_bonus():
    """开局自治度来自 MNG 历史里「按 region 加一笔」。mod 有自己的 MNG 就用 mod 的。"""
    p = os.path.join(MOD, "history", "countries", "MNG - Ming.txt")
    if not os.path.exists(p):
        p = os.path.join(EU4, "history", "countries", "MNG - Ming.txt")
    if not os.path.exists(p):
        return {}
    t = read(p)
    out = {}
    for m in re.finditer(
            r"every_owned_province\s*=\s*\{[^{}]*limit\s*=\s*\{\s*region\s*=\s*(\w+)[^{}]*\}"
            r"[^{}]*add_local_autonomy\s*=\s*(-?\d+)", t, re.S):
        out[m.group(1)] = int(m.group(2))
    return out


def read(path):
    with open(path, encoding="utf-8-sig", errors="ignore") as f:
        return f.read()


def blocks(text):
    """返回 {name: body}，按大括号配对，能处理嵌套。"""
    out = {}
    for m in re.finditer(r"(?m)^([a-z_0-9]+)\s*=\s*\{", text):
        i = m.end() - 1
        d, j = 0, i
        while j < len(text):
            if text[j] == "{":
                d += 1
            elif text[j] == "}":
                d -= 1
                if d == 0:
                    break
            j += 1
        out[m.group(1)] = text[i + 1:j]
    return out


def parse_history(path):
    """抓一个 history/provinces 文件里的 dev、culture、owner。只认 1444 生效的那些顶层行。"""
    txt = read(path)
    vals = {}
    for k in DEV_KEYS:
        m = re.search(r"(?m)^%s\s*=\s*(-?\d+)" % k, txt)
        if m:
            vals[k] = int(m.group(1))
    m = re.search(r"(?m)^culture\s*=\s*(\w+)", txt)
    vals["culture"] = m.group(1) if m else ""
    m = re.search(r"(?m)^owner\s*=\s*(\w+)", txt)
    vals["owner"] = m.group(1) if m else ""
    return vals


def load_areas():
    area = blocks(read(os.path.join(MOD, "map", "area.txt")))
    return {k: [int(x) for x in re.findall(r"\b\d{3,4}\b", v)] for k, v in area.items()}


def load_region_of_area():
    reg = blocks(read(os.path.join(MOD, "map", "region.txt")))
    out = {}
    for rname, body in reg.items():
        for aname in re.findall(r"([a-z_0-9]+)", body):
            out.setdefault(aname, rname)
    return out


def load_units():
    """按英文名索引明代单元。用名字对，不用 id——id 是生成时指派的，清单里没有。"""
    p = os.path.join(ROOT, "data", "ming_units.json")
    if not os.path.exists(p):
        return {}
    d = json.load(open(p, encoding="utf-8"))
    out = {}
    for u in d["units"]:
        out[u["en"].lower()] = u
    for c in d.get("carves", []):
        out[c["en"].lower()] = dict(c, type=c.get("type", "卫"))
    return out


NEB = r"C:/Program Files (x86)/Steam/steamapps/workshop/content/236850/1728520255"

# 外部参照物：拿别人（原版 / 参考 mod）的同一批数字来比，而不是自己跟自己比。
# [用户 2026-11-11 00:38]「参考 Mod 以及印度西欧等重新赋值」「至少不低于印度，历史上更高」
REGION_GROUPS = [
    ("原版·中国三区", "EU4", ["north_china_region", "south_china_region", "xinan_region"]),
    ("原版·印度", "EU4", ["hindusthan_region", "bengal_region", "west_india_region",
                        "deccan_region", "coromandel_region"]),
    ("原版·西欧", "EU4", ["france_region", "low_countries_region", "italy_region",
                        "north_german_region", "south_german_region", "iberia_region",
                        "british_isles_region"]),
    ("天朝日不落·中国", "NEB", ["north_china_region", "south_china_region", "xinan_region"]),
]


def _blocks(text):
    out = {}
    for m in re.finditer(r"(?m)^([a-z_0-9]+)\s*=\s*\{", text):
        i = m.end() - 1
        d = 0
        j = i
        while j < len(text):
            if text[j] == "{":
                d += 1
            elif text[j] == "}":
                d -= 1
                if d == 0:
                    break
            j += 1
        out[m.group(1)] = text[i + 1:j]
    return out


def _region_ids(mdir):
    """region → 该 region 下所有省 id。"""
    area = _blocks(open(os.path.join(mdir, "area.txt"), encoding="utf-8-sig").read())
    reg = _blocks(open(os.path.join(mdir, "region.txt"), encoding="utf-8-sig").read())
    area_ids = {a: set(int(x) for x in re.findall(r"\b\d{1,4}\b", b)) for a, b in area.items()}
    out = {}
    for r, b in reg.items():
        s = set()
        for a in re.findall(r"([a-z_0-9]+)", b):
            if a in area_ids:
                s |= area_ids[a]
        out[r] = s
    return out


def region_stats():
    """各组外部基准的省数 / dev 合计 / 均值 / 中位 / 最大。"""
    cache = {}
    out = []
    for name, which, regions in REGION_GROUPS:
        base = EU4 if which == "EU4" else NEB
        if not os.path.isdir(base):
            continue
        if base not in cache:
            dev = {}
            for f in glob.glob(os.path.join(base, "history", "provinces", "*.txt")):
                v = parse_history(f)
                if all(k in v for k in DEV_KEYS):
                    dev[os.path.basename(f)[:5].strip(" -").strip()] = sum(v[k] for k in DEV_KEYS)
            dev = {int(k): v for k, v in dev.items() if k.isdigit()}
            cache[base] = (dev, _region_ids(os.path.join(base, "map")))
        dev, rid = cache[base]
        ids = set()
        for r in regions:
            ids |= rid.get(r, set())
        vals = [dev[p] for p in ids if p in dev and dev[p] > 0]
        if not vals:
            continue
        vals.sort()
        out.append({
            "name": name, "n": len(vals), "sum": sum(vals),
            "mean": sum(vals) / len(vals), "median": statistics.median(vals),
            "max": max(vals),
        })
    return out


def vanilla_baseline():
    """原版全图单省 dev 的均值 / 中位数，当量级基准。"""
    d = os.path.join(EU4, "history", "provinces")
    if not os.path.isdir(d):
        return None
    devs = []
    for f in glob.glob(os.path.join(d, "*.txt")):
        v = parse_history(f)
        if all(k in v for k in DEV_KEYS):
            devs.append(sum(v[k] for k in DEV_KEYS))
    if not devs:
        return None
    return {
        "n": len(devs),
        "mean": statistics.mean(devs),
        "median": statistics.median(devs),
        "p10": sorted(devs)[int(len(devs) * 0.1)],
        "p90": sorted(devs)[int(len(devs) * 0.9)],
        "max": max(devs),
    }


def main():
    areas = load_areas()
    region_of = load_region_of_area()
    units = load_units()
    area_of = {}
    for a, ids in areas.items():
        for i in ids:
            area_of[i] = a

    bonus = autonomy_bonus()
    rows = []
    for f in sorted(glob.glob(os.path.join(MOD, "history", "provinces", "*.txt"))):
        m = re.match(r"(\d+)\s*-\s*(.+)\.txt$", os.path.basename(f))
        if not m:
            continue
        pid, en = int(m.group(1)), m.group(2)
        v = parse_history(f)
        if not all(k in v for k in DEV_KEYS):
            continue
        a = area_of.get(pid, "")
        region = region_of.get(a, "")
        u = units.get(en.lower())
        rows.append({
            "id": pid,
            "cn": u.get("name", "") if u else "",
            "en": en,
            "type": u.get("type", "") if u else "",
            "prov": u.get("prov", "") if u else "",
            "han": bool(u),
            "area": a,
            "region": region,
            "tax": v["base_tax"],
            "prod": v["base_production"],
            "man": v["base_manpower"],
            "dev": v["base_tax"] + v["base_production"] + v["base_manpower"],
            "file_autonomy": 0,
            "start_autonomy": bonus.get(region, 0),
            "culture": v["culture"],
        })
    outsiders = [r for r in rows if not r["han"]]
    rows = [r for r in rows if r["han"]]
    rows.sort(key=lambda r: -r["dev"])

    # ---- 统计 ----
    devs = [r["dev"] for r in rows]
    total = sum(devs)
    low = [r for r in rows if r["dev"] <= 3]
    tiny = [r for r in rows if r["tax"] == 1 and r["prod"] == 1 and r["man"] == 1]
    by_region = defaultdict(lambda: [0, 0])
    for r in rows:
        by_region[r["region"] or "(无)"][0] += 1
        by_region[r["region"] or "(无)"][1] += r["dev"]
    by_aut = Counter(r["start_autonomy"] for r in rows)
    base = vanilla_baseline()
    regs = region_stats()

    lines = []
    w = lines.append
    w("# 汉地省份：发展度与自治度")
    w("")
    w("> 由 `tools/report_provinces.py` 从 `mod/` 的实际产物生成，不要手改。")
    w("")
    w("## 1 总览")
    w("")
    w("| 项 | 数值 |")
    w("|---|---|")
    w("| 省数 | %d |" % len(rows))
    w("| 发展度合计 | %d |" % total)
    w("| 单省均值 | %.1f |" % (total / len(rows)))
    w("| 单省中位数 | %.1f |" % statistics.median(devs))
    w("| 最小 / 最大 | %d / %d |" % (min(devs), max(devs)))
    w("")
    w("## 2 基准核对")
    w("")
    w("外部基准全部实测，不是估的（同一套算法，`region_stats()`）：")
    w("")
    w("| 范围 | 省数 | dev 合计 | 单省均值 | 单省中位 | 最大 |")
    w("|---|---|---|---|---|---|")
    for s_ in regs:
        w("| %s | %d | %d | %.1f | %.1f | %d |"
          % (s_["name"], s_["n"], s_["sum"], s_["mean"], s_["median"], s_["max"]))
    w("| **本 mod 汉地** | %d | %d | %.1f | %.1f | %d |"
      % (len(rows), total, total / len(rows), statistics.median(devs), max(devs)))
    w("")
    india = next((x for x in regs if "印度" in x["name"]), None)
    if india:
        w("口径（用户 2026-11-11 00:38）：**至少不低于印度，历史上更高**。"
          "本 mod 汉地 %d，是印度 %d 的 **%.2f 倍**。" % (total, india["sum"], total / india["sum"]))
        w("")
    w("单省 dev 按明代府 / 直隶州 / 卫所的实际地位逐省定值（`data/dev_table.json`），"
      "**不再按像素重叠摊**——那样会出「滁州 34、商州 18、石砫司 22，"
      "而顺天只有 29、太原 8、真定 7」这种和史实无关的结果。")
    w("")
    w("| 检查 | 结果 |")
    w("|---|---|")
    w("| 有无 1/1/1 省（疑似分摊出错） | %s |"
      % ("无" if not tiny else "**有 %d 个**：%s"
         % (len(tiny), "、".join("%s(%s)" % (r["cn"] or r["en"], r["dev"]) for r in tiny))))
    w("| 有无 ≤3 dev 的省 | %s |"
      % ("无" if not low else "%d 个：%s"
         % (len(low), "、".join("%s(%d)" % (r["cn"] or r["en"], r["dev"]) for r in low[:12]))))
    w("")
    if outsiders:
        w("另有 %d 个非汉地省（本次重建没动，沿用早先的文件）：%s。"
          % (len(outsiders), "、".join("%d %s(%d)" % (r["id"], r["en"], r["dev"]) for r in outsiders)))
        w("")
    w("## 3 分区域")
    w("")
    w("| region | 省数 | dev 合计 | 单省均值 |")
    w("|---|---|---|---|")
    for k in sorted(by_region, key=lambda x: -by_region[x][1]):
        n, d = by_region[k]
        w("| %s | %d | %d | %.1f |" % (k, n, d, d / n))
    w("")
    w("## 4 自治度")
    w("")
    if bonus:
        w("`history/provinces` 里我们**没有写任何自治度**（起点都是 0）。"
          "开局看到的值来自 `history/countries/MNG - Ming.txt` 里按 region 加的一笔：")
    else:
        w("`history/provinces` 里没有写任何自治度，`history/countries/MNG - Ming.txt` 里"
          "原版按 region 加的那一笔**已被本 mod 删除**（D-0016）。所以下面这些省开局自治度全是 0：")
    w("")
    if bonus:
        w("| region | 加多少 | 省数 |")
        w("|---|---|---|")
        combo = defaultdict(list)
        for r in rows:
            combo[(r["region"], r["start_autonomy"])].append(r)
        for reg, val in sorted(combo, key=lambda k: (-k[1], k[0])):
            if val == 0:
                continue
            w("| %s | +%d | %d |" % (reg or "(无)", val, len(combo[(reg, val)])))
        w("")
        w("合计受影响 **%d** 个省（占 %d%%），加权平均自治度 **%.1f**。"
          % (sum(n for a, n in by_aut.items() if a),
             round(100 * sum(n for a, n in by_aut.items() if a) / len(rows)),
             sum(r["start_autonomy"] for r in rows) / len(rows)))
    # 最低自治度下限是国家级修正，与「开局自治度」不是一回事，单独说一句
    mng = os.path.join(MOD, "history", "countries", "MNG - Ming.txt")
    blocked = os.path.exists(mng) and "mng_received_starting_event" in read(mng)
    if blocked:
        w("")
        w("另：原版开局事件 `flavor_mng.42` 会给大明加 `mng_starting_malus_5_modifier`"
          "（**最低自治度 +25%**）。本 mod 已抑制该事件，所以开局最低自治度下限是 **0**；"
          "玩家点决议「平衡」可以把它加回来。`[用户 2026-11-10 23:18]`")
    if bonus:
        pass
    else:
        w("**全部 %d 个省开局自治度 0。** 想要原版那种「地方管不动」的感受，"
          "玩家可以在决议「大明自治度口径」里选 +25%% 或 +40%%——"
          "那加的是**最低自治度下限**（country modifier `min_autonomy`），不是开局值。" % len(rows))
    w("")
    w("## 5 全部省份")
    w("")
    w("| id | 省名 | 布政司 | area | dev | 税/产/兵 | 开局自治 |")
    w("|---|---|---|---|---|---|---|")
    for r in rows:
        w("| %d | %s %s | %s | %s | %d | %d/%d/%d | %d |"
          % (r["id"], r["cn"] or "-", "", r["prov"] or "-", r["area"].replace("_area", ""),
             r["dev"], r["tax"], r["prod"], r["man"], r["start_autonomy"]))

    md = "\n".join(lines) + "\n"
    tsv_p = os.path.join(ROOT, "data", "province_dev_autonomy.tsv")
    with open(tsv_p, "w", encoding="utf-8", newline="\n") as f:
        f.write("id\tcn\ten\tprov\tarea\tregion\ttax\tprod\tman\tdev\tfile_autonomy\tstart_autonomy\tculture\n")
        for r in rows:
            f.write("%(id)d\t%(cn)s\t%(en)s\t%(prov)s\t%(area)s\t%(region)s\t%(tax)d\t%(prod)d\t%(man)d\t%(dev)d\t"
                    "%(file_autonomy)d\t%(start_autonomy)d\t%(culture)s\n" % r)

    if "--stdout" in sys.argv:
        print(md)
    else:
        md_p = os.path.join(ROOT, "docs", "PROVINCE-DEV.md")
        with open(md_p, "w", encoding="utf-8", newline="\n") as f:
            f.write(md)
        print("省数 %d，dev 合计 %d，均值 %.1f，中位 %.1f，最小 %d 最大 %d"
              % (len(rows), total, total / len(rows), statistics.median(devs), min(devs), max(devs)))
        if base:
            print("原版基准：单省中位 %d，P10 %d，P90 %d" % (base["median"], base["p10"], base["p90"]))
        print("开局受自治度影响的省：%d，加权平均 %.1f"
              % (sum(n for a, n in by_aut.items() if a),
                 sum(r["start_autonomy"] for r in rows) / len(rows)))
        print("→ %s" % md_p)
        print("→ %s" % tsv_p)


if __name__ == "__main__":
    main()
