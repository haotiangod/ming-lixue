#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""麓川（孟卯）本土切分 + 西双版纳归明。

为什么单独一支
    tools/rebuild_han.py 只重建「原版 owner=MNG 的 103 个汉地省」。2166 德宏是
    MMA（孟卯/麓川）的，一直落在重建范围外，所以开局是一整块 1/1/1 —— 三征麓川
    打了九年、动用十五万大军，对手不该只有一个 3 dev 的省。
    1444 年思任发手上也不是一个县，是干崖/陇川/南甸/芒市一串土司（史料见
    ref/mods/notes/ 与 docs 里的麓川笔记）。

做什么（全部写进 mod/，不碰原版）
    1. 按 data/luchuan_units.json 把源省（2166）自北向南切成若干块；
       干崖司 / 陇川司 / 孟卯（南块保留原 id —— history/countries/MMA 里 capital = 2166）
    2. owner_moves：660 西双版纳改属大明（车里宣慰司本在明册封体系内）；
       4405 Katha 改属麓川、改名「杰沙」（1438「思任发略取孟养地」，杰沙在孟养宣慰司辖境内；
       孟养治所是 582 莫宁，不改名，避免两个「孟养」），原主阿瓦留核心
    3. 补齐 definition / default.map / area / positions / climate / continent /
       terrain / history / localisation

顺序（重要）
    tools/build.sh 先跑 rebuild_han.py —— 它拿原版 provinces.bmp 整张重画，
    本脚本的产物会被它抹掉。所以：rebuild_han.py → split_luchuan.py。
    单独重跑本脚本会报错退出：它检查 definition.csv 里是否已经有本脚本要用的
    id 区间（id_start 起、按 parts 数顺排），有就说明这张图已经切过，必须整张重画。
    该区间上方的 id（代表卫所）不归本脚本管，不影响检查。

用法
    python tools/split_luchuan.py --dry-run
    python tools/split_luchuan.py
"""

import os
import re
import sys
import json
import shutil
import importlib.util

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools"))
import rebuild_han as R                                        # noqa: E402

G = R.G
MOD = R.MOD
DATA = os.path.join(HERE, "data", "luchuan_units.json")
PROV_DIR = os.path.join(MOD, "history", "provinces")
LOC_PATH = os.path.join(MOD, "localisation", "replace",
                        "zzzz_lixue_provinces_l_english.yml")
MIN_PX = 300          # 源省少于这么多像素，多半是已经切过一轮了


# --------------------------------------------------------------------------
# 读
# --------------------------------------------------------------------------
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


def eu4loc():
    spec = importlib.util.spec_from_file_location(
        "eu4loc", os.path.join(HERE, "tools", "eu4_loc.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def block_with_id(text, pid):
    """area/climate/continent 里包含 pid 的那个块名。"""
    for name, a, b in G.block_spans(text):
        body = re.sub(r"#.*", "", text[a:b])
        if str(pid) in re.findall(r"\b(\d{1,4})\b", body):
            return name
    return None


# --------------------------------------------------------------------------
# 主流程
# --------------------------------------------------------------------------
def main():
    dry = "--dry-run" in sys.argv
    spec = json.load(open(DATA, encoding="utf-8"))
    id_start = int(spec["id_start"])

    def_path = os.path.join(MOD, "map", "definition.csv")
    bmp_path = os.path.join(MOD, "map", "provinces.bmp")
    for p in (def_path, bmp_path):
        if not os.path.exists(p):
            raise SystemExit("找不到 %s —— 先跑 tools/build.sh" % p)

    by_id, by_rgb = load_def(def_path)
    used = set(by_rgb)
    # 只检查本脚本要占的 id 区间（id_start 起、按非 keep 的 parts 数顺排）。
    # 2026-11-22：代表卫所的 id 会排在 5053 以上，不能再用「>= id_start」一刀切，
    # 否则 rebuild_han 一产出卫所 id，本脚本就误判「已经切过」而拒绝运行。
    need = sum(1 for sp in spec["splits"] for p in sp["parts"] if not p.get("keep"))
    reserved = set(range(id_start, id_start + need))
    clash = sorted(i for i in by_id if i in reserved)
    if clash:
        raise SystemExit(
            "definition.csv 里已经有本脚本要用的 id（%s…共 %d 个，区间 %d–%d）。\n"
            "说明这张图已经切过一轮，再切会把 2166 的残块又拆一次。\n"
            "先跑 tools/build.sh（rebuild_han.py 会用原版 bmp 整张重画），再跑本脚本。"
            % (clash[:5], len(clash), id_start, id_start + need - 1))

    arr = np.array(Image.open(bmp_path).convert("RGB"))
    H, W = arr.shape[:2]
    rng = np.random.default_rng(20261111)

    new_rows = []        # (id, rgb, name_en) → definition.csv
    new_ids = {}         # pid → name_zh（写 loc）
    hist_jobs = []       # (pid, name_en, dev, src_pid)
    area_ids = {}        # area 名 → [新 id]
    report = []

    for sp in spec["splits"]:
        src = int(sp["source"])
        if src not in by_id:
            raise SystemExit("definition.csv 里没有源省 %d" % src)
        rgb = by_id[src][0]
        mask = ((arr[:, :, 0] == rgb[0]) & (arr[:, :, 1] == rgb[1])
                & (arr[:, :, 2] == rgb[2]))
        n_px = int(mask.sum())
        if n_px < MIN_PX:
            raise SystemExit(
                "源省 %d 只剩 %d px（应 ≥%d）。多半是已经切过一轮，先跑 tools/build.sh。"
                % (src, n_px, MIN_PX))
        parts = sp["parts"]
        pieces = G.split_mask(mask, len(parts), rng,
                              wobble=float(sp.get("wobble", 2.0)),
                              axis=sp.get("axis", "ns"),
                              cuts_at=sp.get("cuts"), min_pixels=90)
        if len(pieces) != len(parts):
            raise SystemExit("源省 %d 只切出 %d 块（要求 %d），检查 cuts"
                             % (src, len(pieces), len(parts)))

        next_new = id_start
        for idx, (part, pm) in enumerate(zip(parts, pieces)):
            if part.get("keep"):
                pid = src
            else:
                pid = next_new
                next_new += 1
                nrgb = G.pick_rgb(used, rng)
                arr[pm] = np.array(nrgb, np.uint8)
                new_rows.append((pid, nrgb, part["name_en"]))
            new_ids[pid] = part["name_zh"]
            area_ids.setdefault(sp.get("area") or "dianxi_area", []).append(pid)
            hist_jobs.append((pid, part["name_en"], part["name_zh"], part["dev"], src))
            ys, xs = np.nonzero(pm)
            report.append((pid, part["name_zh"], part["name_en"], int(pm.sum()),
                           xs.mean(), ys.mean(), "%d/%d/%d" % tuple(part["dev"]),
                           "keep" if part.get("keep") else "new"))

    if dry:
        for r in report:
            print("%-5d %-6s %-10s %4dpx  (%.0f,%.0f)  dev %s  %s" % r)
        print("\n[dry-run] 不写任何文件。")
        return

    # ---- provinces.bmp ----
    R.emit(bmp_path, Image.fromarray(arr), group="provinces.bmp")
    print("provinces.bmp：切出 %d 块" % sum(1 for r in report if r[7] == "new"))

    # ---- definition.csv ----
    text = open(def_path, encoding="latin-1").read()
    if not text.endswith("\n"):
        text += "\n"
    for pid, rgb, nm in new_rows:
        text += "%d;%d;%d;%d;%s;x\n" % (pid, rgb[0], rgb[1], rgb[2], nm)
    R.emit(def_path, text, encoding="latin-1", group="definition.csv")

    # ---- default.map ----
    dmap = open(os.path.join(MOD, "map", "default.map"), encoding="utf-8-sig").read()
    max_id = max([max(new_ids)] + [max(by_id)])
    dmap = re.sub(r"max_provinces\s*=\s*\d+", "max_provinces = %d" % (max_id + 1), dmap)
    R.emit(os.path.join(MOD, "map", "default.map"), dmap, group="default.map")

    # ---- area.txt：新省跟源省同一个 area ----
    src_pid = int(spec["splits"][0]["source"])
    add_ids = [i for i in new_ids if i >= id_start]
    area_path = os.path.join(MOD, "map", "area.txt")
    atext = open(area_path, encoding="utf-8-sig").read()
    blk = block_with_id(atext, src_pid) or sorted(area_ids)[0]
    atext = G.append_ids_to_block(atext, blk, add_ids)
    R.emit(area_path, atext, group="area.txt")
    print("area %s += %s" % (blk, add_ids))

    # ---- positions.txt ----
    pos_path = os.path.join(MOD, "map", "positions.txt")
    ptext = open(pos_path, encoding="utf-8-sig", errors="ignore").read()
    miss = 0
    for pid, _, en, _, cx, cy, _, kind in report:
        # keep 省（保留源 id，如 2166 孟卯）也要按切分后的新质心重定位：
        # 它最初的位置是切分前整块的旧中心；若保留块不是中间块，旧中心会落在
        # 邻块领地内（本次 bug：2166 旧中心落进 5052 陇川司区，两省 positions
        # 仅差 5.9px，游戏内地点几乎重合）。set_position 对已有条目就地覆盖，不重复。
        ptext, ok = R.set_position(ptext, pid, cx, H - cy)
        if not ok:
            miss += 1
            ptext += "\n#%s\n%d={\n\tposition={ %s }\n\trotation={ %s }\n\theight={ %s }\n}\n" % (
                en, pid, " ".join("%.1f %.1f" % (cx, H - cy) for _ in range(7)),
                " ".join("0.000" for _ in range(7)),
                "0.000 0.000 1.000 0.000 0.000 0.000 0.000")
    R.emit(pos_path, ptext, group="positions.txt")
    print("positions：补写 %d" % miss)

    # ---- climate / continent / terrain：跟源省同块 ----
    for fname in ("climate.txt", "continent.txt"):
        fpath = os.path.join(MOD, "map", fname)
        t = open(fpath, encoding="utf-8-sig").read()
        blk = block_with_id(t, src_pid)
        add = [i for i in new_ids if i >= id_start]
        if blk:
            t = G.append_ids_to_block(t, blk, add)
        else:
            print("  警告：%s 里找不到 %d 所属块，跳过的 %d 个新省按默认处理"
                  % (fname, src_pid, len(add)))
        R.emit(fpath, t, group=fname)

    tpath = os.path.join(MOD, "map", "terrain.txt")
    t = open(tpath, encoding="utf-8-sig").read()
    tmap = G.terrain_assignments(t)
    tname = tmap.get(src_pid)
    if tname:
        t = G.append_terrain_ids(t, tname, [i for i in new_ids if i >= id_start])
    else:
        print("  警告：%d 没有地形记录，新省不写 terrain_override" % src_pid)
    R.emit(tpath, t, group="terrain.txt")

    # ---- history ----
    os.makedirs(PROV_DIR, exist_ok=True)
    os.makedirs(R.TRASH, exist_ok=True)
    kept_names = set()
    for pid, en, zh, dev, src in hist_jobs:
        sf = R.find_history(src, [PROV_DIR, R.SRC_PROV])
        if not sf:
            raise SystemExit("找不到源省 %d 的历史文件" % src)
        h = open(sf, encoding="utf-8-sig").read()
        for key, val in (("base_tax", dev[0]), ("base_production", dev[1]),
                         ("base_manpower", dev[2])):
            if re.search(r"(?m)^%s\s*=\s*\d+" % key, h):
                h = re.sub(r"(?m)^%s\s*=\s*\d+" % key, "%s = %d" % (key, val), h, count=1)
            else:
                h = h.replace("\nis_city", "\n%s = %d\nis_city" % (key, val), 1)
        h = re.sub(r"(?m)^#\s*\d+\s*-\s*.*$", "# %d - %s" % (pid, en), h, count=1)
        if re.search(r"(?m)^capital\s*=", h):
            h = re.sub(r'(?m)^capital\s*=.*$', 'capital = "%s"' % R.CAP_TOKEN, h, count=1)
        # 与原版同 id 时必须同名，否则原版那份按文件名顺序压过我们（2166 - Dehong 就是这种情况）
        fname = "%d - %s.txt" % (pid, en)
        vsrc = R.find_history(pid, [R.SRC_PROV])
        if vsrc:
            fname = os.path.basename(vsrc)
        kept_names.add(fname)
        data = h.encode("utf-8").replace(R.CAP_TOKEN.encode(), R.cap_bytes(R.city_from(zh)))
        R.emit(os.path.join(PROV_DIR, fname), data, group="history")

    # 旧文件名（源省老名字）挪走，否则同一 id 两份历史
    expected = kept_names
    for f in sorted(os.listdir(PROV_DIR)):
        m = re.match(r"(\d+) - ", f)
        if m and int(m.group(1)) == src_pid and f not in expected:
            shutil.move(os.path.join(PROV_DIR, f), os.path.join(R.TRASH, f))
            print("旧历史文件 %s → _local/trash_stale" % f)

    # ---- owner_moves（西双版纳归明 / 孟养归麓川）----
    for mv in spec.get("owner_moves", []):
        pid = int(mv["province"])
        owner = mv["owner"]
        sf = R.find_history(pid, [R.SRC_PROV])
        if not sf:
            raise SystemExit("找不到原版 %d 的历史文件" % pid)
        h = open(sf, encoding="utf-8-sig").read()
        h = re.sub(r"(?m)^owner\s*=.*$", "owner = %s" % owner, h, count=1)
        h = re.sub(r"(?m)^controller\s*=.*$", "controller = %s" % owner, h, count=1)
        core_tag = mv.get("add_core", owner)
        if mv.get("keep_old_core") and re.search(r"(?m)^add_core\s*=\s*\w+", h):
            # 原主留核心：在第一条 add_core 后面插一行，不覆盖 —— 原主会记仇、日后争这块地
            h = re.sub(r"(?m)^(add_core\s*=\s*\w+)$",
                       lambda m: "%s\nadd_core = %s" % (m.group(1), core_tag), h, count=1)
        else:
            h = re.sub(r"(?m)^add_core\s*=.*$", "add_core = %s" % core_tag, h, count=1)
        h = re.sub(r"(?m)^#\s*\d+\s*-\s*.*$",
                   "# %d - %s（%s）" % (pid, by_id[pid][1], mv.get("note", "")),
                   h, count=1)
        data = h.encode("utf-8")
        if mv.get("name_zh"):
            # 改了省名（4405 → 杰沙）就顺手把城市名写成同一个中文，否则面板写 Katha
            h2 = re.sub(r'(?m)^capital\s*=.*$', 'capital = "%s"' % R.CAP_TOKEN, h, count=1)
            data = h2.encode("utf-8").replace(R.CAP_TOKEN.encode(),
                                              R.cap_bytes(mv["name_zh"]))
        # 与原版同 id 时必须同名，否则原版那份按文件名顺序压过我们（660 的 Sibsongbanna 就是这种）
        fname = "%d - %s.txt" % (pid, by_id[pid][1])
        vsrc = R.find_history(pid, [R.SRC_PROV])
        if vsrc:
            fname = os.path.basename(vsrc)
        R.emit(os.path.join(PROV_DIR, fname), data, group="history")
        print("%d %s → %s" % (pid, mv.get("name_zh") or by_id[pid][1], owner))
        if mv.get("name_zh"):
            # 进 loc 的管辖名单：replace 层覆盖汉化 mod 的名字（4405 原版叫 Katha）
            new_ids[pid] = mv["name_zh"]
        # 同一个 id 有两份 history 时，游戏按文件名顺序读，谁后读谁生效 —— 必须只留一份。
        # 旧名字的残留（如 660 - Xishuan Banna.txt）不能手删，走 trash_stale。
        keep = fname
        for f in sorted(os.listdir(PROV_DIR)):
            if re.match(r"^%d - .*\.txt$" % pid, f) and f != keep:
                shutil.move(os.path.join(PROV_DIR, f), os.path.join(R.TRASH, f))
                print("  旧历史文件 %s → _local/trash_stale" % f)

    # ---- localisation：先改明文源，再由它编码（2026-11-13 改，见 D-0033） ----
    m = eu4loc()
    src = os.path.join(HERE, "_local", "zzzz_lixue_provinces_l_english.yml")
    text = open(src, encoding="utf-8-sig").read() if os.path.exists(src) else "l_english:\n"
    drop = set(new_ids)
    kept = []
    for ln in text.split("\n"):
        pm = re.match(r"\s*PROV(\d+):", ln)
        if pm and int(pm.group(1)) in drop:
            continue
        if ln.strip().startswith("# 麓川本土（tools/split_luchuan.py 生成）"):
            continue
        kept.append(ln)
    lines = [' PROV%d:0 "%s"' % (pid, zh) for pid, zh in new_ids.items()]
    out = "\n".join(kept).rstrip("\n") + "\n # 麓川本土（tools/split_luchuan.py 生成）\n" \
        + "\n".join(lines) + "\n"
    with open(src, "wb") as f:
        f.write(b"\xef\xbb\xbf" + out.encode("utf-8"))
    R.emit(LOC_PATH, b"\xef\xbb\xbf" + m.encode_text(out).encode("utf-8"), group="loc")

    # ---- 核对表 ----
    rep = os.path.join(HERE, "_local", "luchuan_report.tsv")
    with open(rep, "w", encoding="utf-8", newline="\n") as f:
        f.write("id\tname_zh\tname_en\tpx\tcx\tcy\tdev\tkind\n")
        for r in report:
            f.write("%d\t%s\t%s\t%d\t%.0f\t%.0f\t%s\t%s\n" % r)
    print("核对表 → %s" % rep)
    for r in report:
        print("  %-5d %-6s %4dpx dev %s %s" % (r[0], r[1], r[3], r[6], r[7]))
    print("完成")


if __name__ == "__main__":
    main()
