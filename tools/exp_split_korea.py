#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""实验：把朝鲜一省切成 5 块，单独组成一个新 area。

目的（只做这一件事）
    实测「新切出来的省，开局是不是直属州」。做法是让 5 块新省组成一个**全新 area**，
    把它从原 area 里摘出来 —— 这样进游戏点开其中一块，面板上写「直属州」还是「领地」，
    答案就是直接的，不受已有州的状态干扰。

为什么用朝鲜
    朝鲜是原版内容，本 mod 没有动过，切它不碰大明线的任何产物；
    它也不在 rebuild_han 的重建范围里，所以重跑 tools/build.sh 会自动把这个实验抹掉。

回滚
    bash tools/build.sh     # rebuild_han 用原版 bmp 整张重画，新 id / 新 area 全消失
    再删掉 _local/zzzz_lixue_exp_l_english.yml 与 mod/localisation/replace/ 同名产物

用法
    python tools/exp_split_korea.py --dry-run
    python tools/exp_split_korea.py
"""

import os
import re
import sys
import json
import importlib.util

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools"))
import rebuild_han as R                                        # noqa: E402

G = R.G
MOD = R.MOD
DATA = os.path.join(HERE, "data", "exp_korea_units.json")
PROV_DIR = os.path.join(MOD, "history", "provinces")
LOC_SRC = os.path.join(HERE, "_local", "zzzz_lixue_exp_l_english.yml")
LOC_DST = os.path.join(MOD, "localisation", "replace", "zzzz_lixue_exp_l_english.yml")


def eu4loc():
    spec = importlib.util.spec_from_file_location(
        "eu4loc", os.path.join(HERE, "tools", "eu4_loc.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_def(path):
    by_id, by_rgb = {}, {}
    for line in open(path, encoding="latin-1"):
        p = line.rstrip("\n").split(";")
        if len(p) < 5 or not p[0].isdigit():
            continue
        pid, rgb = int(p[0]), (int(p[1]), int(p[2]), int(p[3]))
        by_id[pid] = (rgb, p[4])
        by_rgb[rgb] = pid
    return by_id, by_rgb


def block_span(text, name):
    m = re.search(r"(?m)^%s\s*=\s*\{" % re.escape(name), text)
    if not m:
        return None
    i = m.end() - 1
    depth, j = 0, i
    while j < len(text):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    return m.start(), j + 1


def set_area_members(text, name, ids):
    sp = block_span(text, name)
    if not sp:
        raise KeyError("area.txt 里找不到 %s" % name)
    a, b = sp
    body = "%s = { #%d\n\t%s\n}" % (name, len(ids), " ".join(str(i) for i in ids))
    return text[:a] + body + text[b:]


def area_members(text, name):
    sp = block_span(text, name)
    if not sp:
        raise KeyError("area.txt 里找不到 %s" % name)
    body = text[sp[0]:sp[1]]
    head = body.index("{")
    return [int(x) for x in re.findall(r"\b(\d{1,4})\b", body[head:])]


def region_areas(text, region):
    sp = block_span(text, region)
    if not sp:
        raise KeyError("region.txt 里找不到 %s" % region)
    body = text[sp[0]:sp[1]]
    return [x for x in re.findall(r"(?m)^\s*([a-z_0-9]+_area)\s*$", body)]


def main():
    dry = "--dry-run" in sys.argv
    spec = json.load(open(DATA, encoding="utf-8"))
    src = int(spec["source"])
    parts = spec["parts"]
    new_area = spec["area_new"]
    region = spec["region"]

    def_path = os.path.join(MOD, "map", "definition.csv")
    bmp_path = os.path.join(MOD, "map", "provinces.bmp")
    for p in (def_path, bmp_path):
        if not os.path.exists(p):
            raise SystemExit("找不到 %s —— 先跑 tools/build.sh" % p)

    by_id, by_rgb = load_def(def_path)
    if src not in by_id:
        raise SystemExit("definition.csv 里没有源省 %d" % src)
    id_start = max(by_id) + 1
    used = set(by_rgb)

    arr = np.array(Image.open(bmp_path).convert("RGB"))
    H, W = arr.shape[:2]
    rgb = by_id[src][0]
    mask = ((arr[:, :, 0] == rgb[0]) & (arr[:, :, 1] == rgb[1])
            & (arr[:, :, 2] == rgb[2]))
    n_px = int(mask.sum())
    if n_px < 300:
        raise SystemExit("源省 %d 只剩 %d px，像是已经切过一轮；先跑 tools/build.sh"
                         % (src, n_px))

    rng = np.random.default_rng(20261113)
    pieces = G.split_mask(mask, len(parts), rng, wobble=0.0, axis="ns",
                          cuts_at=None, min_pixels=60)
    if len(pieces) != len(parts):
        raise SystemExit("只切出 %d 块（要 %d）" % (len(pieces), len(parts)))

    new_rows, new_ids, hist_jobs, report = [], {}, [], []
    next_new = id_start
    for part, pm in zip(parts, pieces):
        if part.get("keep"):
            pid = src
        else:
            pid = next_new
            next_new += 1
            nrgb = G.pick_rgb(used, rng)
            arr[pm] = np.array(nrgb, np.uint8)
            new_rows.append((pid, nrgb, part["name_en"]))
        new_ids[pid] = part["name_zh"]
        hist_jobs.append((pid, part["name_en"], part["dev"]))
        ys, xs = np.nonzero(pm)
        report.append((pid, part["name_zh"], part["name_en"], int(pm.sum()),
                       float(xs.mean()), float(ys.mean()),
                       "%d/%d/%d" % tuple(part["dev"])))

    print("源省 %d：%d px，切 %d 块；新 id 从 %d 起" % (src, n_px, len(parts), id_start))
    for r in report:
        print("  %-5d %-6s %-10s %4dpx  (%.0f,%.0f)  dev %s" % r)
    if dry:
        print("\n[dry-run] 不写任何文件。")
        return

    # ---- provinces.bmp ----
    Image.fromarray(arr).save(bmp_path)
    print("provinces.bmp：切出 %d 块" % len(new_rows))

    # ---- definition.csv ----
    text = open(def_path, encoding="latin-1").read()
    if not text.endswith("\n"):
        text += "\n"
    for pid, rgbf, nm in new_rows:
        text += "%d;%d;%d;%d;%s;x\n" % (pid, rgbf[0], rgbf[1], rgbf[2], nm)
    open(def_path, "w", encoding="latin-1", newline="\n").write(text)

    # ---- default.map ----
    dmap = open(os.path.join(MOD, "map", "default.map"), encoding="utf-8-sig").read()
    dmap = re.sub(r"max_provinces\s*=\s*\d+",
                  "max_provinces = %d" % (max(new_ids) + 1), dmap)
    open(os.path.join(MOD, "map", "default.map"), "w",
         encoding="utf-8", newline="\n").write(dmap)

    all_ids = [r[0] for r in report]

    # ---- area.txt：源省从原 area 摘出，5 块组新 area ----
    area_path = os.path.join(MOD, "map", "area.txt")
    atext = open(area_path, encoding="utf-8-sig").read()
    old_area = None
    for m in re.finditer(r"(?m)^([a-z_0-9]+)\s*=\s*\{", atext):
        name = m.group(1)
        if src in area_members(atext, name):
            old_area = name
            break
    if not old_area:
        raise SystemExit("在 area.txt 里找不到含 %d 的 area" % src)
    rest = [i for i in area_members(atext, old_area) if i != src]
    atext = set_area_members(atext, old_area, rest)
    atext = atext.rstrip("\n") + "\n\n%s = { #%d\n\t%s\n}\n" % (
        new_area, len(all_ids), " ".join(str(i) for i in all_ids))
    open(area_path, "w", encoding="utf-8", newline="\n").write(atext)
    print("area：%s 去掉 %d → %s（%d 省）" % (old_area, src, new_area, len(all_ids)))

    # ---- region.txt ----
    reg_path = os.path.join(MOD, "map", "region.txt")
    rtext = open(reg_path, encoding="utf-8-sig").read()
    areas = region_areas(rtext, region)
    if new_area not in areas:
        areas.append(new_area)
        rtext = R.rewrite_region_areas(rtext, region, areas)
        open(reg_path, "w", encoding="utf-8", newline="\n").write(rtext)
        print("region %s += %s" % (region, new_area))

    # ---- positions / climate / continent / terrain ----
    pos_path = os.path.join(MOD, "map", "positions.txt")
    ptext = open(pos_path, encoding="utf-8-sig", errors="ignore").read()
    for pid, _, en, _, cx, cy, _ in report:
        if pid == src:
            continue
        ptext, ok = R.set_position(ptext, pid, cx, H - cy)
        if not ok:
            ptext += ("\n#%s\n%d={\n\tposition={ %s }\n\trotation={ %s }\n\theight={ %s }\n}\n"
                      % (en, pid,
                         " ".join("%.1f %.1f" % (cx, H - cy) for _ in range(7)),
                         " ".join("0.000" for _ in range(7)),
                         " ".join("0.000" for _ in range(7))))
    open(pos_path, "w", encoding="utf-8", newline="\n").write(ptext)

    add_ids = [i for i in all_ids if i != src]
    for fname in ("climate.txt", "continent.txt"):
        fpath = os.path.join(MOD, "map", fname)
        t = open(fpath, encoding="utf-8-sig").read()
        blk = None
        for m in re.finditer(r"(?m)^([a-z_0-9]+)\s*=\s*\{", t):
            body = t[m.start():block_span(t, m.group(1))[1]]
            if re.search(r"\b%d\b" % src, body):
                blk = m.group(1)
                break
        if blk:
            t = G.append_ids_to_block(t, blk, add_ids)
            open(fpath, "w", encoding="utf-8", newline="\n").write(t)
            print("%s：%s += %s" % (fname, blk, add_ids))
        else:
            print("  警告：%s 找不到 %d 所属块，新省按默认" % (fname, src))

    tpath = os.path.join(MOD, "map", "terrain.txt")
    t = open(tpath, encoding="utf-8-sig").read()
    tname = G.terrain_assignments(t).get(src)
    if tname:
        t = G.append_terrain_ids(t, tname, add_ids)
        open(tpath, "w", encoding="utf-8", newline="\n").write(t)
        print("terrain：%s += %s" % (tname, add_ids))
    else:
        print("  警告：%d 没有地形记录" % src)

    # ---- history ----
    os.makedirs(PROV_DIR, exist_ok=True)
    sf = R.find_history(src, [PROV_DIR, R.SRC_PROV])
    if not sf:
        raise SystemExit("找不到源省 %d 历史文件" % src)
    base = open(sf, encoding="utf-8-sig").read()
    for pid, en, dev in hist_jobs:
        h = base
        for key, val in (("base_tax", dev[0]), ("base_production", dev[1]),
                         ("base_manpower", dev[2])):
            h = re.sub(r"(?m)^%s\s*=\s*\d+" % key, "%s = %d" % (key, val), h, count=1)
        h = re.sub(r"(?m)^#\s*\d+\s*-\s*.*$",
                   "# %d - %s（实验切分：源 %d，测开局是否直属州）" % (pid, en, src),
                   h, count=1)
        h = re.sub(r'(?m)^capital\s*=.*$', 'capital = "%s"' % en, h, count=1)
        if not re.search(r"(?m)^capital\s*=", h):
            h = h.replace("\nis_city", '\ncapital = "%s"\nis_city' % en, 1)
        open(os.path.join(PROV_DIR, "%d - %s.txt" % (pid, en)), "w",
             encoding="utf-8", newline="\n").write(h)
    # 源省旧文件名保留：id 没变，只换了名字（732 原名 South Hamgyeong 仍存在于 mod 外）
    print("history：写 %d 份" % len(hist_jobs))

    # ---- localisation（独立文件，回滚直接删） ----
    m = eu4loc()
    lines = ["l_english:",
             " # [实验] 朝鲜 732 切 5 块 + 新 area，测开局是否直属州。",
             " # 回滚：bash tools/build.sh，再删本文件与 mod/localisation/replace/ 同名产物。"]
    for pid, zh in new_ids.items():
        lines.append(' PROV%d:0 "%s"' % (pid, zh))
    lines.append(' %s:0 "%s"' % (new_area, spec["area_zh"]))
    lines.append(' %s_name:0 "%s"' % (new_area, spec["area_zh"]))
    lines.append(' %s_adj:0 "%s的"' % (new_area, spec["area_zh"]))
    src_text = "\n".join(lines) + "\n"
    open(LOC_SRC, "wb").write(b"\xef\xbb\xbf" + src_text.encode("utf-8"))
    open(LOC_DST, "wb").write(b"\xef\xbb\xbf" + m.encode_text(src_text).encode("utf-8"))
    print("loc：%s / %s" % (LOC_SRC, LOC_DST))
    print("完成。进游戏看 %s（%s）里任意一块的面板写「直属州」还是「领地」。"
          % (new_area, spec["area_zh"]))


if __name__ == "__main__":
    main()
