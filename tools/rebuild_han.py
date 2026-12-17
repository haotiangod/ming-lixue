#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""按 CHGIS 1820 府界「重建」汉地省界（取代逐块切分）。

为什么要换写法
    切分方案（gen_province_map.py）是在原版色块内部下刀，刀口只能沿着
    切线或地形生长，边界形状受原版色块限制，府界随山川的走向做不出来。
    重建方案直接拿 CHGIS 1820 府级多边形当省界：一府一省，界线就是史料上的界线。

数据
    data/ming_units.json   明代府/直隶州/卫所清单 + 每个单元由哪些 1820 单元合并 + 要切出的边镇
    _local/chgis/          CHGIS V6 1820 府级 shapefile（不进仓库，见 ref/sources/chgis-1820.md）

口径
    汉地 = 原版中国三区（north_china / south_china / xinan）里 owner = MNG 的省，共 103 个。
    只有这 103 个省的像素会被重画，蒙古、西藏、朝鲜、哈密、台湾一律不动。

id 怎么给
    213 个明代单元 > 103 个原版 id，所以：
      1 每个单元与原版省求像素重叠，按重叠从大到小贪心，把原版 id 发给重叠最大的单元；
      2 剩下的单元从 4942 起发新 id。
    这样 103 个原版 id 全部保留且落在自己原来那片地上，任务/事件里引用的 id 不会指空。

输出（全部写进 mod/）
    map/provinces.bmp definition.csv default.map area.txt region.txt positions.txt
    map/climate.txt terrain.txt continent.txt
    common/tradenodes/00_tradenodes.txt
    history/provinces/<id> - <Name>.txt
    localisation/replace/zzzz_lixue_provinces_l_english.yml
    _local/rebuild_report.tsv（核对表，不进 git）

用法
    python tools/rebuild_han.py                 # 全量重建
    python tools/rebuild_han.py --dry-run       # 只算不写
    python tools/rebuild_han.py --preview out.png
"""

import os
import re
import sys
import traceback
import json
import shutil

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import shapefile
from pyproj import Transformer

import eu4_loc              # 同一目录；city 名要按双字节补丁编码写进 history

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EU4 = r"C:\Program Files (x86)\Steam\steamapps\common\Europa Universalis IV"
SRC_MAP = os.path.join(EU4, "map")
SRC_PROV = os.path.join(EU4, "history", "provinces")
SRC_TRADE = os.path.join(EU4, "common", "tradenodes", "00_tradenodes.txt")
MOD = os.environ.get("LIXUE_MOD_DIR") or os.path.join(HERE, "mod")
UNITS = os.path.join(HERE, "data", "ming_units.json")
SHP = os.path.join(HERE, "_local", "chgis", "v6_1820_pref_pgn_utf.shp")
TRASH = os.path.join(HERE, "_local", "trash_stale")
AREA_OVERRIDES = os.path.join(HERE, "data", "area_overrides.json")
GOODS_OVERRIDES = os.path.join(HERE, "data", "trade_goods_overrides.json")
CLIMATE_OVERRIDES = os.path.join(HERE, "data", "climate_overrides.json")
STARTING_FORTS = os.path.join(HERE, "data", "starting_forts.json")
STARTING_TRADE_CENTERS = os.path.join(HERE, "data", "starting_trade_centers.json")
PINS = os.path.join(HERE, "data", "pinned_ids.json")

CRS = ("+proj=tmerc +lat_0=0 +lon_0=111 +k=1 +x_0=19500000 +y_0=0 "
       "+a=6378140 +b=6356755.2881575287 +units=m +no_defs")
TRANS = Transformer.from_crs(CRS, "EPSG:4326", always_xy=True)

MIN_ISLET = 12          # 小于这个像素的孤立碎块并给最近的单元（崇明、舟山比这大得多）
CHINA_REGIONS = ("north_china_region", "south_china_region", "xinan_region")
PROV_REGION = {"北直隶": "north_china_region", "山东": "north_china_region",
               "山西": "north_china_region", "河南": "north_china_region",
               "陕西": "north_china_region",
               "南直隶": "south_china_region", "浙江": "south_china_region",
               "江西": "south_china_region", "湖广": "south_china_region",
               "广东": "south_china_region", "广西": "south_china_region",
               "福建": "south_china_region",
               "四川": "xinan_region", "云南": "xinan_region", "贵州": "xinan_region"}


def load_helper():
    # 切分方案（gen_province_map.py）已删除；这里只取它留下的纯解析函数。
    import map_utils
    return map_utils


def load_area_overrides():
    """名单外边省（如 703 大宁卫）的 area 归属覆盖；不改 id，只改 area.txt。"""
    if not os.path.exists(AREA_OVERRIDES):
        return {}
    with open(AREA_OVERRIDES, encoding="utf-8") as f:
        return {int(k): v for k, v in json.load(f).items()}


def load_unit_overrides(path):
    """按单元键（type|prov|en）覆盖生成字段，避免重建后按 id 漂移。"""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return {k: v for k, v in json.load(f).items() if not k.startswith("_")}


def pin_key(u):
    # type 也进键：carve 出来的卫所与母府常同名（大同府/大同卫 都是 Datong、同属山西），
    # 只用 prov|en 会撞键，两个单元被钉到同一个 id。
    return "%s|%s|%s" % (u["type"], u["prov"], u["en"])


def load_pins():
    """钉住既有单元的 id（data/pinned_ids.json），加新单元时不重排旧 id。

    2026-11-22 立：optimal_ids 是按「像素重叠 + 英文同名」重算匈牙利指派的，
    往清单里加任何单元都会改变指派结果——carve 出来的南京卫会抢走应天府的原版
    id 1821，4942–5052 跟着整体漂移，任务/事件/loc 全断。所以先占住既有 id，
    新单元从 id_start 顺排（跳过 meta.reserved_ids）。
    """
    if not os.path.exists(PINS):
        return {}
    with open(PINS, encoding="utf-8") as f:
        return {k: int(v) for k, v in json.load(f).get("pins", {}).items()}


G = load_helper()


def to_px(lon, lat):
    return (lon + 173.5307) / 0.062700, (80.6470 - lat) / 0.056072


# --------------------------------------------------------------------------
# 产物出口：所有写文件都走这里
#
# 目的（用户 2026-11-10 22:55「地图代码考虑隔离，不会一地方崩溃别的也崩溃」）：
#   1. 单个产物写失败不中断整轮，失败清单在最后一起报，退出码非 0；
#   2. 先写 .tmp 再改名，中途崩不会留下半个 provinces.bmp；
#   3. --only / --skip 可以单跑某一组（比如只重出 history，不重算 bmp）。
# --------------------------------------------------------------------------
ONLY = set()
SKIP = set()
FAILED = []
WRITTEN = {}

# 产物清单：group → (相对 mod/ 的路径, 说明)。--list-groups 打印它，
# 维护时按 group 名就能判断「这条线现在归谁写、只重跑它会动哪些文件」。
GROUPS = [
    ("provinces.bmp", "map/provinces.bmp", "底图色块，一个省一块颜色"),
    ("definition.csv", "map/definition.csv", "省份颜色 ↔ id 表"),
    ("default.map", "map/default.map", "max_provinces 等地图主表"),
    ("area.txt", "map/area.txt", "area 与成员省"),
    ("region.txt", "map/region.txt", "region 挂哪些 area"),
    ("positions.txt", "map/positions.txt", "单位 / 城市坐标"),
    ("climate.txt", "map/climate.txt", "气候归属"),
    ("continent.txt", "map/continent.txt", "洲归属"),
    ("terrain.txt", "map/terrain.txt", "地形归属（terrain_override）"),
    ("00_tradenodes.txt", "common/tradenodes/00_tradenodes.txt", "贸易节点成员"),
    ("history", "history/provinces/", "每省一个历史文件"),
    ("loc", "localisation/replace/", "省份中文本地化"),
]


def _group_of(path):
    return os.path.basename(path)


def emit(path, data, encoding="utf-8", group=None):
    """把 data（str / bytes / PIL.Image）写到 path。失败只记一笔，不抛。"""
    g = group or _group_of(path)
    if ONLY and g not in ONLY:
        return 0
    if g in SKIP:
        return 0
    tmp = path + ".tmp"
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        if hasattr(data, "save"):          # PIL.Image
            data.save(tmp, "BMP")
        elif isinstance(data, bytes):
            with open(tmp, "wb") as f:
                f.write(data)
        else:
            with open(tmp, "w", encoding=encoding, newline="\n") as f:
                f.write(data)
        os.replace(tmp, path)
        WRITTEN[g] = WRITTEN.get(g, 0) + 1
        return 1
    except Exception as e:                 # noqa: BLE001 - 故意兜住，隔离用
        FAILED.append((g, path, repr(e)))
        print("  [失败] %s：%s（跳过，继续后面的步骤）" % (g, e))
        try:
            os.remove(tmp)
        except OSError:
            pass
        return -1


def spans(text):
    return G.block_spans(text)


def strip_ids(text, pids):
    """把一批省份 id 从文件里抹掉（不动注释），用于「先清后按新归属重挂」。

    复用的原版 id 默认保留原版的气候/地形/贸易归属，但重建后的省已经换了地方，
    不先抹掉会出现「省在云南、气候按原版广州算」。整份重挂最省事也最不容易漏。
    """
    ps = set(int(x) for x in pids)
    out = []
    for line in text.split("\n"):
        h = line.find("#")
        code, com = (line, "") if h < 0 else (line[:h], line[h:])
        toks = re.split(r"(\s+)", code)
        keep = []
        for t in toks:
            if t.strip().isdigit() and int(t) in ps:
                continue
            keep.append(t)
        out.append("".join(keep).rstrip() + com)
    return "\n".join(out)


# --------------------------------------------------------------------------
# 原版地图 / 汉地范围
# --------------------------------------------------------------------------
def load_vanilla():
    by_id, by_rgb = G.read_definition()
    img = Image.open(os.path.join(SRC_MAP, "provinces.bmp")).convert("RGB")
    arr = np.array(img)
    lut = {}
    for (r, g, b), pid in by_rgb.items():
        lut[(r << 16) | (g << 8) | b] = pid
    flat = ((arr[:, :, 0].astype(np.int32) << 16)
            | (arr[:, :, 1].astype(np.int32) << 8) | arr[:, :, 2].astype(np.int32))
    uniq, inv = np.unique(flat, return_inverse=True)
    # 颜色种类只有几千，先做成查找表再整张映射；逐色比较 3000 次会跑几分钟
    table = np.array([lut.get(int(v), 0) for v in uniq], np.int32)
    ids = table[inv.reshape(flat.shape)]
    return by_id, by_rgb, arr, ids


def blocks_of(text):
    """顶层 name = { ... } → {name: body}（花括号配平）。"""
    out = {}
    for name, a, b in spans(text):
        out[name] = text[a:b]
    return out


def area_ids(body):
    return [int(x) for x in re.findall(r"\b(\d{1,4})\b", re.sub(r"#.*", "", body))]


def han_ids(ids, by_id):
    """汉地 = 中国三区里 owner = MNG 的原版省。"""
    area_text = open(os.path.join(SRC_MAP, "area.txt"), encoding="utf-8-sig").read()
    reg_text = open(os.path.join(SRC_MAP, "region.txt"), encoding="utf-8-sig").read()
    areas = blocks_of(area_text)
    regions = blocks_of(reg_text)
    owned = set()
    for rname in CHINA_REGIONS:
        for aname in re.findall(r"([a-z_0-9]+)", regions.get(rname, "")):
            if aname not in areas:
                continue
            for pid in area_ids(areas[aname]):
                if aname == "taiwan_area":
                    continue
                owned.add(pid)
    keep = set()
    for pid in sorted(owned):
        f = find_history(pid, [SRC_PROV])
        if not f:
            continue
        m = re.search(r"(?m)^\s*owner\s*=\s*(\w+)",
                      open(f, encoding="utf-8-sig", errors="ignore").read())
        if m and m.group(1) == "MNG":
            keep.add(pid)
    return keep


def find_history(pid, dirs):
    for d in dirs:
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            if f.startswith("%d " % pid) or f.startswith("%d -" % pid):
                return os.path.join(d, f)
    return None


CAP_TOKEN = "@@LIXUE_CITY@@"


CITY_NAME_OVERRIDES = {
    # [用户 2026-11-25 00:54]「顺天」写「北京」，「应天」写南京，更符合历史代入
    "顺天府": "北京",
    "应天府": "南京",
}


def city_from(nm):
    """城市名：去掉消歧括号，府/卫/所/司去尾字；州保留（绛州、商州的城市名就是州名）。"""
    nm = re.sub(r"[（(].*?[）)]", "", nm).strip()
    if nm in CITY_NAME_OVERRIDES:
        return CITY_NAME_OVERRIDES[nm]
    if len(nm) >= 3 and nm[-1] in "府卫所司":
        nm = nm[:-1]
    return nm


def city_name(u):
    return city_from(u["name"])


def cap_bytes(zh):
    """按 EU4 双字节补丁格式把中文编成**原始字节**，写进 history 的 capital。

    先例：工坊 1999055990 的 history/provinces/*.txt 就是 capital = "<原始编码字节>"。
    `capital` 不走 localisation（PROGRESS §13 实测），只能这样写。
    注意不能复用 eu4_loc.encode_char 的返回值：它把 0x80-0x9F 映射成 CP1252 码位
    （给 UTF-8 文件用），二进制写回会变成非 latin-1 字符。
    """
    out = bytearray()
    for ch in zh:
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


# --------------------------------------------------------------------------
# 栅格化
# --------------------------------------------------------------------------
def rasterize(units, H, W):
    """每个单元画成一个标号；同一单元的多个 1820 多边形取并集。"""
    r = shapefile.Reader(SHP, encoding="utf-8")
    fnames = [f[0] for f in r.fields[1:]]
    recs = []
    for sr in r.iterShapeRecords():
        rec = dict(zip(fnames, list(sr.record)))
        pts = np.array(sr.shape.points)
        if not len(pts):
            continue
        lon, lat = TRANS.transform(pts[:, 0], pts[:, 1])
        px, py = to_px(lon, lat)
        rec["_px"], rec["_py"] = px, py
        rec["_parts"] = list(sr.shape.parts) + [len(px)]
        recs.append(rec)

    lab = np.zeros((H, W), np.int16)
    for i, u in enumerate(units, 1):
        want = u["chgis"]
        hit = 0
        for rec in recs:
            if rec["NAME_CH"] not in want:
                continue
            if "lon_range" in u:
                lo, hi = u["lon_range"]
                if not (lo <= rec["X_COORD"] <= hi):
                    continue
            px, py = rec["_px"], rec["_py"]
            x0 = max(0, int(np.floor(px.min())) - 1)
            x1 = min(W, int(np.ceil(px.max())) + 2)
            y0 = max(0, int(np.floor(py.min())) - 1)
            y1 = min(H, int(np.ceil(py.max())) + 2)
            if x1 - x0 < 3 or y1 - y0 < 3:
                continue
            im = Image.new("L", (x1 - x0, y1 - y0), 0)
            d = ImageDraw.Draw(im)
            parts = rec["_parts"]
            for k in range(len(parts) - 1):
                sl = slice(parts[k], parts[k + 1])
                poly = list(zip(px[sl] - x0, py[sl] - y0))
                if len(poly) >= 3:
                    d.polygon(poly, fill=1)
            a = np.array(im, dtype=bool)
            if a.any():
                lab[y0:y1, x0:x1][a] = i
                hit += 1
        if hit == 0:
            print("  警告：%s 一个 1820 多边形都没画上（不在汉地？）" % u["name"])
        u["_drawn"] = hit
    return lab


def keep_seat_component(lab, units, H, W):
    """声明了 seat 的单元只保留「含治所像素」的那块连通区，其余块清零。

    背景：1820 府界多边形跨到非汉地，被 lab[~land]=0 裁掉后可能碎成多块
    （雅州府裁成 3 块，治所在嘉定旁那块，另两块是打箭炉/丽江方向的飞地）。
    MIN_ISLET 按面积并碎块救不了——三块都大于阈值。这里按 seat 明确取含治所的一块，
    其余清零交给随后的 fill_gaps 归给最近邻省。只对写了 seat 的单元生效，
    未声明 seat 的单元行为完全不变。
    """
    moved = 0
    dropped = []
    for i, u in enumerate(units, 1):
        if "seat" not in u:
            continue
        sx, sy = to_px(*u["seat"])
        x, y = int(round(sx)), int(round(sy))
        piece = lab == i
        if not piece[y, x]:
            print("  警告：%s 的治所像素 (%d,%d) 不在本单位内，跳过保块" %
                  (u["name"], x, y))
            continue
        cc, n = ndimage.label(piece)
        if n <= 1:
            continue
        seat_label = cc[y, x]
        drop = piece & (cc != seat_label)
        cnt = int(drop.sum())
        lab[drop] = 0
        moved += cnt
        dropped.append((u["name"], n, cnt))
    for name, n, cnt in dropped:
        print("  保块：%s 原 %d 块，清掉 %d px 飞地交给邻省" % (name, n, cnt))
    return lab, moved


def fill_gaps(lab, land):
    """汉地陆地上没被府界盖到的像素归「最近的已有单元」。

    注意不能对 miss 做距离变换：离岛四周全是海（也是 0），最近的非 miss 像素
    往往是个海像素，取回来还是 0，离岛就永远填不上。要取「最近的已标号像素」。
    """
    miss = land & (lab == 0)
    n = int(miss.sum())
    if n:
        _, idx = ndimage.distance_transform_edt(lab == 0, return_indices=True)
        near = lab[tuple(idx)]
        lab = np.where(miss, near, lab)
    return lab, n


def prune_islets(lab, k):
    """小于 MIN_ISLET 的碎块并给最近的其它单元；大块（岛屿）保留。

    只在各单元的包围盒里算，整张图逐单元求连通块太慢。
    """
    moved = 0
    for i in range(1, k + 1):
        ys, xs = np.nonzero(lab == i)
        if not len(ys):
            continue
        y0, y1 = ys.min(), ys.max() + 1
        x0, x1 = xs.min(), xs.max() + 1
        sub = lab[y0:y1, x0:x1]
        m = sub == i
        cc, n = ndimage.label(m)
        if n <= 1:
            continue
        sizes = ndimage.sum(m, cc, range(1, n + 1))
        for j in range(1, n + 1):
            if sizes[j - 1] >= MIN_ISLET:
                continue
            piece = cc == j
            grown = ndimage.binary_dilation(piece, iterations=1) & ~piece
            nb = sub[grown]
            nb = nb[(nb > 0) & (nb != i)]
            sub[piece] = np.bincount(nb).argmax() if len(nb) else 0
            moved += int(piece.sum())
    return lab, moved


def sea_pixels(ids):
    """原版 default.map 的 sea_starts → 每像素是否海域。判断碎块是岛还是内陆飞地。"""
    text = open(os.path.join(SRC_MAP, "default.map"), encoding="utf-8-sig").read()
    m = re.search(r"sea_starts\s*=\s*\{(.*?)\}", text, re.S)
    sea = [int(x) for x in re.findall(r"\d+", m.group(1))] if m else []
    return np.isin(ids, sea)


def dissolve_fragments(lab, units, sea_mask):
    """carve 之后：把不接海的游离碎块并给相邻最多的单元。

    飞地来源：carve 以治所为中心画圆切走母单元一块，母单元若被切成两半，
    留下的那块就是地图上可见的飞地（carve 只打印警告，不改图）。
    处理口径：接海的碎块（岛屿、沿海小岛）保留；内陆碎块并回共享边最长的邻单元。
    """
    moved = 0
    log = []
    for i in range(1, len(units) + 1):
        ys, xs = np.nonzero(lab == i)
        if not len(ys):
            continue
        y0, y1 = ys.min(), ys.max() + 1
        x0, x1 = xs.min(), xs.max() + 1
        sub = lab[y0:y1, x0:x1]
        sea_sub = sea_mask[y0:y1, x0:x1]
        m = sub == i
        cc, n = ndimage.label(m)
        if n <= 1:
            continue
        sizes = ndimage.sum(m, cc, range(1, n + 1))
        main = int(np.argmax(sizes)) + 1
        for j in range(1, n + 1):
            if j == main:
                continue
            piece = cc == j
            grown = ndimage.binary_dilation(piece) & ~piece
            if (grown & sea_sub).any():
                continue          # 接海＝岛屿/沿海碎块，保留
            nb = sub[grown]
            nb = nb[(nb > 0) & (nb != i)]
            if not len(nb):
                continue
            best = int(np.bincount(nb).argmax())
            sub[piece] = best
            moved += int(piece.sum())
            log.append((units[i - 1]["name"], int(piece.sum()), units[best - 1]["name"]))
    for a, px, b in log:
        print("  飞地：%s 的 %d px 并给 %s" % (a, px, b))
    return lab, moved


def carve(lab, units, carves, H, W, land):
    """边镇/卫所：以治所为中心、半径 r 内切出母单元的一块。

    圆的半径按两个谐波抖动（r = r0·(1+0.18sin3θ+0.12sin5θ)），
    否则切出来是个正圆，在地图上一眼就看得出是画的。相位由名字派生，可复现。
    """
    added = []
    yy, xx = np.ogrid[:H, :W]
    for c in carves:
        x, y = to_px(*c["seat"])
        th = np.arctan2(yy - y, xx - x)
        ph = (sum(ord(ch) for ch in c["name"]) % 360) * np.pi / 180.0
        rad = c["radius"] * (1 + 0.18 * np.sin(3 * th + ph)
                             + 0.12 * np.sin(5 * th + 2 * ph))
        disc = np.hypot(xx - x, yy - y) <= rad
        parent = None
        for i, u in enumerate(units, 1):
            if u["name"] == c["parent"]:
                parent = i
                break
        if parent is None:
            print("  警告：切开 %s 找不到母单元 %s" % (c["name"], c["parent"]))
            continue
        m = disc & land & (lab == parent)
        if m.sum() < 25:
            print("  警告：%s 只切到 %d px，半径调大或放弃" % (c["name"], int(m.sum())))
            continue
        # 切完母府若从 1 块裂成 2 块，就是「挖心」把母府切成了飞地，地图上很难看。
        # 2026-11-22 实测：南京/杭州/福州/广州/南昌/云南六个治所按原半径会把母府切断，
        # 落在这里提示，改 seat/radius 而不是事后手改产物。
        before = lab == parent
        lb, nb = ndimage.label(before)
        rb, nr = ndimage.label(before & ~m)
        nb_big = sum(1 for s in ndimage.sum(before, lb, range(1, nb + 1)) if s >= MIN_ISLET)
        nr_big = sum(1 for s in ndimage.sum(before & ~m, rb, range(1, nr + 1))
                     if s >= MIN_ISLET)
        if nr_big > nb_big:
            print("  警告：切出 %s 后母单元 %s 裂成 %d 块（原 %d 块）——治所或半径要调"
                  % (c["name"], c["parent"], nr_big, nb_big))
        units.append({"name": c["name"], "en": c["en"], "type": c["type"],
                      "prov": c["prov"], "area": c["area"], "chgis": [],
                      "_carve": True, "_parent": c["parent"]})
        lab[m] = len(units)
        added.append((c["name"], int(m.sum())))
    return units, added


# --------------------------------------------------------------------------
# id 分配
# --------------------------------------------------------------------------
def overlap_matrix(lab, units, ids, han):
    """一次扫完：返回 [(unit_idx, vid, count)]，保留全部组合（用于最优指派）。"""
    sel = np.isin(ids, list(han)) & (lab > 0)
    lab_sel = lab[sel].astype(np.int64)
    id_sel = ids[sel].astype(np.int64)
    key = lab_sel * 100000 + id_sel
    u, c = np.unique(key, return_counts=True)
    out = []
    for kk, n in zip(u, c):
        out.append((int(kk // 100000), int(kk % 100000), int(n)))
    return out


def norm_name(x):
    return re.sub(r"[^a-z]", "", x.lower())


def optimal_ids(pairs, n_units, han, id_start, units, by_id, pins=None, reserved=()):
    """匈牙利指派：保证 103 个原版 id 全部落到某个单元上，且重叠总量最大。

    贪心会让两个原版 id 抢同一个单元，输的那个变成没有像素的死省。
    指派能保证「每个原版 id 都有主」，同时把 213 个单元里最像它的那些留给它。

    另外给「同名」加一个大额奖励：原版 684 叫 Hangzhou，重建后应该还是杭州府，
    否则任务里引用 684 会指到严州府去（真踩过）。重叠量最多一千多像素，
    奖励取 10000 足以压过重叠差，只在有重叠时才给。

    2026-11-22：pins（data/pinned_ids.json）里的单元先占住自己的 id，不进入指派；
    只对「没被钉住」的单元分配剩下的原版 id，再给它们顺排新 id。
    不钉的话，加新单元会改变指派矩阵的列数，既有 id 整体漂移。
    """
    from scipy.optimize import linear_sum_assignment
    import difflib
    pins = pins or {}
    pin_of = {}
    for i, u in enumerate(units, 1):
        k = pin_key(u)
        if k in pins:
            pin_of[i] = pins[k]
    missing = sorted(set(pins) - {pin_key(u) for u in units})
    if missing:
        raise SystemExit("pinned_ids.json 里有对不上的单元（改名/删除后要同步改键）：%s"
                         % "、".join(missing[:5]))
    if len(set(pin_of.values())) != len(pin_of):
        raise SystemExit("pinned_ids.json 里 id 有重复")
    taken = set(pin_of.values())
    vids = [v for v in sorted(han) if v not in taken]
    cols = [i for i in range(1, n_units + 1) if i not in pin_of]
    pos = {i: k for k, i in enumerate(cols)}
    idx = {v: i for i, v in enumerate(vids)}
    M = np.zeros((len(vids), len(cols)))
    for i, vid, n in pairs:
        if vid in idx and i in pos:
            M[idx[vid], pos[i]] += n
    vname = {v: norm_name(by_id[v][1]) for v in vids}
    for i in cols:
        un = norm_name(units[i - 1]["en"])
        if not un:
            continue
        for v in vids:
            if M[idx[v], pos[i]] <= 0 or not vname[v]:
                continue
            if difflib.SequenceMatcher(None, un, vname[v]).ratio() >= 0.85:
                M[idx[v], pos[i]] += 10000
    id_of = dict(pin_of)
    if vids and cols:
        row, col = linear_sum_assignment(-M)
        for r, c in zip(row, col):
            id_of[cols[int(c)]] = vids[int(r)]
    used = set(id_of.values())
    nxt = id_start
    reserved = set(int(x) for x in reserved)
    for i in range(1, n_units + 1):
        if i in id_of:
            continue
        while nxt in used or nxt in reserved:
            nxt += 1
        id_of[i] = nxt
        used.add(nxt)
    if len(set(id_of.values())) != n_units:
        raise SystemExit("id 分配出现重复：%d 个单元只有 %d 个不同 id"
                         % (n_units, len(set(id_of.values()))))
    return id_of


# --------------------------------------------------------------------------
# 写文件
# --------------------------------------------------------------------------
def set_position(text, pid, x, y):
    m = re.search(r"(?m)^%d\s*=\s*\{" % pid, text)
    if not m:
        return text, False
    i = m.end() - 1
    depth = 0
    j = i
    while j < len(text):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    block = text[i:j]
    pm = re.search(r"position\s*=\s*\{[^}]*\}", block)
    if not pm:
        return text, False
    vals = " ".join("%.1f %.1f" % (x, y) for _ in range(7))
    new = block[:pm.start()] + "position={ %s }" % vals + block[pm.end():]
    return text[:i] + new + text[j:], True


def rewrite_region_areas(text, region, area_names):
    """把 region 块内 areas 子块的成员整份换掉（region.txt 是两层嵌套）。"""
    tree = G.parse_tree(text)
    rstart = rend = None
    for name, a, b, d in tree:
        if name == region and d == 0:
            rstart, rend = a, b
            break
    if rstart is None:
        raise KeyError("找不到 region %s" % region)
    for name, a, b, d in tree:
        if name == "areas" and d == 1 and rstart <= a < rend:
            body = "\n\t\t" + "\n\t\t".join(area_names) + "\n\t"
            return text[:a] + body + text[b:]
    raise KeyError("region %s 里没有 areas 子块" % region)


def rewrite_area_block(text, name, ids):
    return G.rewrite_area_block(text, name, ids)


def main():
    argv = sys.argv[1:]
    dry = "--dry-run" in argv
    global ONLY, SKIP
    if "--list-groups" in argv:
        for g, path, desc in GROUPS:
            print("%-18s %-42s %s" % (g, path, desc))
        return
    # 支持 `--only history` 与 `--only=history` 两种写法（后者之前被漏掉，导致白跑一轮）
    def _arg(name):
        for i, a in enumerate(argv):
            if a == name and i + 1 < len(argv):
                return argv[i + 1]
            if a.startswith(name + "="):
                return a.split("=", 1)[1]
        return None

    if _arg("--only"):
        ONLY = set(x.strip() for x in _arg("--only").split(",") if x.strip())
    if _arg("--skip"):
        SKIP = set(x.strip() for x in _arg("--skip").split(",") if x.strip())
    preview = argv[argv.index("--preview") + 1] if "--preview" in argv else None

    spec = json.load(open(UNITS, encoding="utf-8"))
    units = [dict(u) for u in spec["units"]]
    carves = spec["carves"]
    id_start = int(spec["meta"].get("id_start", 4942))
    reserved = [int(x) for x in spec["meta"].get("reserved_ids", [])]
    dev_total = int(spec["meta"].get("dev_total", 2366))

    by_id, by_rgb, arr, ids = load_vanilla()
    H, W = ids.shape
    han = han_ids(ids, by_id)
    land = np.isin(ids, list(han))
    print("汉地原版省 %d 个，陆地像素 %d；明代单元 %d 个"
          % (len(han), int(land.sum()), len(units) + len(carves)))

    lab = rasterize(units, H, W)
    lab[~land] = 0
    lab, nseat = keep_seat_component(lab, units, H, W)
    print("府界覆盖汉地 %d px（%.2f%%）"
          % (int((lab > 0).sum()), 100.0 * (lab > 0).sum() / land.sum()))
    lab, nfill = fill_gaps(lab, land)
    print("补缝 %d px" % nfill)
    lab, nmoved = prune_islets(lab, len(units))
    print("碎块并回邻居 %d px" % nmoved)
    lab, nfill2 = fill_gaps(lab, land)
    if nfill2:
        print("碎块留下的空洞再补 %d px" % nfill2)
    units, added = carve(lab, units, carves, H, W, land)
    for nm, px in added:
        print("  切出 %s %d px" % (nm, px))
    lab, nfrag = dissolve_fragments(lab, units, sea_pixels(ids))
    print("切开后的内陆飞地并回邻居 %d px" % nfrag)
    lab[~land] = 0

    # 空单元（多边形不在汉地）剔掉，否则会生成 0 像素的死省
    alive = [(i, u) for i, u in enumerate(units, 1) if (lab == i).any()]
    remap = {}
    for new_i, (old_i, u) in enumerate(alive, 1):
        remap[old_i] = new_i
    lab2 = np.zeros_like(lab)
    for old_i, new_i in remap.items():
        lab2[lab == old_i] = new_i
    drop = [units[o - 1]["name"] for o in range(1, len(units) + 1) if o not in remap]
    if drop:
        print("丢弃 0 像素单元：%s" % "、".join(drop))
    units = [u for _, u in alive]
    lab = lab2
    K = len(units)
    print("最终 %d 个单元，陆地覆盖 %d / %d px"
          % (K, int((lab > 0).sum()), int(land.sum())))
    miss = land & (lab == 0)
    if miss.any():
        v, c = np.unique(ids[miss], return_counts=True)
        print("  未落块的汉地像素按原版省：%s"
              % ", ".join("%d:%d" % (a, b) for a, b in list(zip(v.tolist(), c.tolist()))[:12]))

    # ---- id ----
    pairs = overlap_matrix(lab, units, ids, han)
    pins = load_pins()
    id_of = optimal_ids(pairs, K, han, id_start, units, by_id, pins, reserved)
    n_pin = sum(1 for u in units if pin_key(u) in pins)
    print("钉住既有 id %d 个（新单元从 %d 起顺排，跳过 reserved %s）"
          % (n_pin, id_start, reserved or "无"))
    used = set(id_of.values())
    n_new = sum(1 for v in used if v >= id_start)
    rng = np.random.default_rng(20261110)
    rgb_of = {}
    for i in range(1, K + 1):
        pid = id_of[i]
        if pid < id_start and pid in by_id:
            rgb_of[i] = by_id[pid][0]
        else:
            rgb_of[i] = G.pick_rgb(set(by_rgb.keys()) | {rgb_of[j] for j in rgb_of}, rng)
    print("复用原版 id %d 个，新 id %d 个（%d–%d）"
          % (K - n_new, n_new, min(used), max(used)))

    # ---- dev ----
    targets = {}
    tp = os.path.join(HERE, "data", "dev_targets.json")
    if os.path.exists(tp):
        targets = {int(k): v for k, v in json.load(open(tp, encoding="utf-8")).items()}
    raw = np.zeros((K, 3))
    dom = {}
    tops = {}
    for i in range(1, K + 1):
        cnt = {}
        m = lab == i
        v, c = np.unique(ids[m], return_counts=True)
        for a, b in zip(v, c):
            if int(a) in han:
                cnt[int(a)] = int(b)
        tot = sum(cnt.values()) or 1
        for vid, n in cnt.items():
            d = targets.get(vid) or [1, 1, 1]
            raw[i - 1] += np.array(d, float) * (n / tot)
        dom[i] = max(cnt, key=cnt.get) if cnt else None
        tops[i] = [vid for vid, _ in sorted(cnt.items(), key=lambda t: -t[1])]
    if raw.sum() > 0:
        raw *= dev_total / raw.sum()
    dev = np.maximum(1, np.round(raw)).astype(int)

    # ---- 手工发展度表（data/dev_table.json）覆盖上面「按像素重叠摊」的结果 ----
    # [用户 2026-11-11 00:38] 原逻辑只看像素重叠，和府的地位无关，出来的结果：
    # 滁州 34、商州 18、石砫司 22、严州府 26，而顺天只有 29、太原 8、真定 7。
    # 改为按明代府/州/卫所的实际地位逐省定值。
    #
    # 总量 2415 的依据（全部实测，不是估的；2415 = data/dev_table.json 逐省定值之和）：
    #   原版中国三区 110 省合计 1091 / 均值 9.9
    #   原版印度     265 省合计 2041 / 均值 7.7
    #   原版西欧     413 省合计 4169 / 均值 10.1
    #   天朝日不落   261 省合计 1853 / 均值 7.1
    # 用户口径「至少不低于印度，历史上更高」→ 2415 是印度的 1.18 倍。
    used_table = 0
    dt = os.path.join(HERE, "data", "dev_table.json")
    if os.path.exists(dt):
        table = json.load(open(dt, encoding="utf-8"))
        for i in range(1, K + 1):
            u = units[i - 1]
            v = table.get("%s|%s" % (u["prov"], u["name"]))
            if v is None:
                continue
            v = int(v)
            tax = max(1, int(round(v * 0.45)))
            prod = max(1, int(round(v * 0.40)))
            man = max(1, v - tax - prod)
            dev[i - 1] = [tax, prod, man]
            used_table += 1
        print("手工发展度表命中 %d / %d 个单元" % (used_table, K))

    if used_table < K:
        # 只有表没覆盖全部单元时才补差，否则会把手工值又拉回 dev_total
        diff = dev_total - int(dev.sum())
        order = list(np.argsort(-dev.sum(1)))
        kk = 0
        while diff != 0 and kk < 100000:
            i = order[kk % len(order)]
            if diff > 0:
                dev[i][0] += 1
                diff -= 1
            elif dev[i][0] > 1:
                dev[i][0] -= 1
                diff += 1
            kk += 1
    else:
        print("手工表 dev 合计 %d" % int(dev.sum()))

    # ---- 报告 ----
    ensure = os.makedirs
    ensure(os.path.join(HERE, "_local"), exist_ok=True)
    rep = os.path.join(HERE, "_local", "rebuild_report.tsv")
    with open(rep, "w", encoding="utf-8", newline="\n") as f:
        f.write("id\tname\ten\ttype\tprov\tarea\tpx\tcx\tcy\tsrc_vid\tdev\n")
        for i in range(1, K + 1):
            m = lab == i
            ys, xs = np.nonzero(m)
            u = units[i - 1]
            f.write("%d\t%s\t%s\t%s\t%s\t%s\t%d\t%.0f\t%.0f\t%s\t%d/%d/%d\n"
                    % (id_of[i], u["name"], u["en"], u["type"], u["prov"], u["area"],
                       int(m.sum()), xs.mean(), ys.mean(), dom[i],
                       dev[i - 1][0], dev[i - 1][1], dev[i - 1][2]))
    print("核对表 → %s" % rep)

    # 原版省 → 继承它的单元。任务/事件里引用老 id 时，用它判断应该改指哪个新省。
    succ = os.path.join(HERE, "_local", "id_successor.tsv")
    best = {}
    for i, vid, n in pairs:
        if n > best.get(vid, (0, None))[0]:
            best[vid] = (n, i)
    with open(succ, "w", encoding="utf-8", newline="\n") as f:
        f.write("old_vid\tnew_id\tunit\tpx\tvanilla_name\n")
        for vid in sorted(best):
            n, i = best[vid]
            f.write("%d\t%d\t%s\t%d\t%s\n"
                    % (vid, id_of[i], units[i - 1]["name"], n, by_id.get(vid, (0, "?"))[1]))
    print("老 id 继承表 → %s" % succ)

    if preview:
        render_preview(lab, units, id_of, arr, preview)
        if "--zoom" in argv:
            x0, y0, x1, y1, sc = [int(v) for v in argv[argv.index("--zoom") + 1].split(",")]
            zoom = render_zoom(lab, arr, (x0, y0, x1, y1), sc)
            out = preview.replace(".png", "_zoom.png")
            zoom.save(out)
            print("放大 → %s %s" % (out, zoom.size))

    if dry:
        return

    try:
        write_all(lab, units, id_of, rgb_of, dev, dom, tops, arr, ids, han, by_id,
                  by_rgb, land, id_start)
    except Exception:
        # 上面任何一步抛出来，都只记一笔，不吞掉已经写好的产物
        traceback.print_exc()
        FAILED.append(("write_all", "", "中途异常，后续产物未生成"))

    if WRITTEN:
        print("\n产物分组写入：" + "、".join("%s×%d" % (g, n) for g, n in sorted(WRITTEN.items())))
    if FAILED:
        print("\n有 %d 处产物没写成功（其余已正常写入）：" % len(FAILED))
        for g, path, err in FAILED:
            print("  - %s  %s  %s" % (g, path, err))
        sys.exit(2)


def render_preview(lab, units, id_of, arr, path):
    rng = np.random.default_rng(7)
    img = (arr.astype(np.float32) * 0.15 + 255 * 0.85)
    pal = {i: np.array([int(x) for x in rng.integers(150, 235, 3)], np.float32)
           for i in range(1, len(units) + 1)}
    for i in pal:
        m = lab == i
        img[m] = img[m] * 0.15 + pal[i] * 0.85
    ed = np.zeros(lab.shape, bool)
    ed[:, 1:] |= lab[:, 1:] != lab[:, :-1]
    ed[1:, :] |= lab[1:, :] != lab[:-1, :]
    ed &= lab > 0
    img[ed] = np.array([40, 40, 40], np.float32)
    ys, xs = np.nonzero(lab > 0)
    pad = 20
    y0, y1 = max(0, ys.min() - pad), min(lab.shape[0], ys.max() + pad)
    x0, x1 = max(0, xs.min() - pad), min(lab.shape[1], xs.max() + pad)
    # 分片输出，避免一张图太大
    mid = (x0 + x1) // 2
    for tag, a, b in (("w", x0, mid), ("e", mid, x1)):
        crop = img[y0:y1, a:b]
        im = Image.fromarray(crop.astype(np.uint8))
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        out = path.replace(".png", "_%s.png" % tag)
        im.save(out)
        print("预览 → %s %s" % (out, im.size))


def render_zoom(lab, arr, box, scale):
    """局部放大：只画块边界和编号，用来核对府界形状。"""
    x0, y0, x1, y1 = box
    sub = lab[y0:y1, x0:x1]
    base = (arr[y0:y1, x0:x1].astype(np.float32) * 0.12 + 255 * 0.88)
    rng = np.random.default_rng(11)
    pal = {i: np.array([int(x) for x in rng.integers(150, 235, 3)], np.float32)
           for i in range(1, int(lab.max()) + 1)}
    img = base.copy()
    for i in range(1, int(sub.max()) + 1):
        m = sub == i
        if m.any():
            img[m] = img[m] * 0.12 + pal[i] * 0.88
    ed = np.zeros(sub.shape, bool)
    ed[:, 1:] |= sub[:, 1:] != sub[:, :-1]
    ed[1:, :] |= sub[1:, :] != sub[:-1, :]
    ed &= sub > 0
    img[ed] = np.array([30, 30, 30], np.float32)
    im = Image.fromarray(img.astype(np.uint8))
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def write_all(lab, units, id_of, rgb_of, dev, dom, tops, arr, ids, han, by_id,
              by_rgb, land, id_start):
    K = len(units)
    goods_override = load_unit_overrides(GOODS_OVERRIDES)
    climate_override = load_unit_overrides(CLIMATE_OVERRIDES)
    starting_forts = load_unit_overrides(STARTING_FORTS)
    starting_trade_centers = load_unit_overrides(STARTING_TRADE_CENTERS)
    unknown_sites = (starting_forts.keys() | starting_trade_centers.keys()) - {
        pin_key(unit) for unit in units
    }
    if unknown_sites:
        raise ValueError("开局设施未匹配地图单元：" + ", ".join(sorted(unknown_sites)))
    for site, level in starting_trade_centers.items():
        if type(level) is not int or level not in (1, 2, 3):
            raise ValueError(f"开局贸易中心等级无效：{site} = {level!r}")
    out = arr.copy()
    for i in range(1, K + 1):
        out[lab == i] = np.array(rgb_of[i], np.uint8)
    emit(os.path.join(MOD, "map", "provinces.bmp"), Image.fromarray(out), group="provinces.bmp")
    print("写入 provinces.bmp")

    new_rows = []
    for i in range(1, K + 1):
        pid = id_of[i]
        if pid >= id_start:
            new_rows.append((pid, rgb_of[i], units[i - 1]["en"]))
    src_def = open(os.path.join(SRC_MAP, "definition.csv"), encoding="latin-1").read()
    if not src_def.endswith("\n"):
        src_def += "\n"
    for pid, rgb, nm in new_rows:
        src_def += "%d;%d;%d;%d;%s;x\n" % (pid, rgb[0], rgb[1], rgb[2], nm)
    emit(os.path.join(MOD, "map", "definition.csv"), src_def, encoding="latin-1")

    max_id = max(id_of.values())
    dmap = open(os.path.join(SRC_MAP, "default.map"), encoding="utf-8-sig").read()
    dmap = re.sub(r"max_provinces\s*=\s*\d+", "max_provinces = %d" % (max_id + 1), dmap)
    emit(os.path.join(MOD, "map", "default.map"), dmap)

    # ---- area ----
    area_text = open(os.path.join(SRC_MAP, "area.txt"), encoding="utf-8-sig").read()
    orig_areas = {n: area_ids(b) for n, b in blocks_of(area_text).items()}
    final = {n: [x for x in v if x not in han] for n, v in orig_areas.items()}
    mine = {}
    for i in range(1, K + 1):
        mine.setdefault(units[i - 1]["area"], []).append(id_of[i])
    # 沿用的老 area 名（本次只用到 gansu_area）里可能还有非汉地省（707 玉门，哈密属），
    # 不能整块覆盖，否则那个省会掉出 area。
    for k, ids in mine.items():
        keep = [x for x in orig_areas.get(k, []) if x not in han]
        final[k] = keep + ids

    # 名单外边省的 area 覆盖：从原 area 移除，挂到指定 area。
    # 例：703 大宁卫原在 hebei_area（单省空悬），按用户 2026-11-22 指令归 xuanfu_area。
    for pid, area_name in load_area_overrides().items():
        for ids in final.values():
            if pid in ids:
                ids.remove(pid)
        final.setdefault(area_name, []).append(pid)

    # 【2026-11-11 改】不再删空 area，改成保留成空块。
    #
    # 原因：原版 missions / events 里大量用「区域作用域」写法 `XXX_area = { ... }`
    # （Japanese / Korean / DH_Mughal / MND_Vietnamese / MND_Khmer / 99_EMP_Austrian
    #  + disaster_ming_crisis / flavorMNG）。area 一旦从 area.txt 消失，引擎会报
    # `Unknown trigger type` / `Unknown effect type`，然后**解析器失步**：
    #   1. 该文件后面的 mission / event 被当成垃圾丢掉；
    #   2. 整个 mission 系统的 series 互相重叠（实测 11641 条
    #      `Non-generic mission series } overlapping`），大明任务面板会显示成
    #      原版/别国的任务。
    #
    # 空块本身是合法的：原版就有 netherlands_area 等空块并仍被 region.txt 引用。
    # 保留后作用域能正常解析，代价是里面的 trigger 恒真、effect 空转。
    # 逐处改成新 area / region 是后续任务，见 docs/AI-ERRORS.md P27。
    empty = [n for n, v in final.items() if not v and orig_areas.get(n)]
    if empty:
        print("保留空 area %d 个（供原版脚本的区域作用域解析）：%s"
              % (len(empty), " ".join(sorted(empty))))

    for name in sorted(final):
        if not final[name] and name not in orig_areas:
            continue
        if name in orig_areas and orig_areas[name] == final[name]:
            continue
        if name in orig_areas:
            area_text = rewrite_area_block(area_text, name, final[name])
        else:
            area_text = area_text.rstrip() + "\n\n%s = { #%d\n\t%s\n}\n" % (
                name, len(final[name]), " ".join(str(x) for x in final[name]))
    emit(os.path.join(MOD, "map", "area.txt"), area_text)

    # ---- region ----
    reg_text = open(os.path.join(SRC_MAP, "region.txt"), encoding="utf-8-sig").read()
    valid = {n for n, v in final.items() if v}
    for rname in CHINA_REGIONS:
        body = blocks_of(reg_text)[rname]
        old = [a for a in re.findall(r"([a-z_0-9]+)", body) if a in orig_areas]
        keep = [a for a in old if a in valid]
        add = sorted({units[i - 1]["area"] for i in range(1, K + 1)
                      if PROV_REGION[units[i - 1]["prov"]] == rname})
        merged = keep + [a for a in add if a not in keep]
        reg_text = rewrite_region_areas(reg_text, rname, merged)
    emit(os.path.join(MOD, "map", "region.txt"), reg_text)

    # ---- positions ----
    pos = open(os.path.join(SRC_MAP, "positions.txt"), encoding="utf-8-sig",
               errors="ignore").read()
    miss = 0
    # positions.txt 的 Y 轴与 provinces.bmp 相反：y_pos = 地图高 - y_像素。
    # 2026-11-11 用户报「兵种漂到海上」就是这里直接写了像素 y，整体垂直翻了一圈
    # （顺天府 725 被当成 1323，落到北纬 13° 的南海）。原版可验证：
    # 1816 是 1319、1821 是 1180、684 是 1151，与「2048 - 像素 y」逐一吻合。
    MAP_H = float(arr.shape[0])
    for i in range(1, K + 1):
        m = lab == i
        ys, xs = np.nonzero(m)
        cx, cy = float(xs.mean()), MAP_H - float(ys.mean())
        pos, ok = set_position(pos, id_of[i], cx, cy)
        if not ok:
            miss += 1
            # height 的第 3 位原版一律是 1.000（其余 0）；写成全 0 时省名贴在地表，
            # 山地省（如 4961 鄜州）会被地形挡住看不见名字。
            pos += "\n#%s\n%d={\n\tposition={ %s }\n\trotation={ %s }\n\theight={ %s }\n}\n" % (
                units[i - 1]["en"], id_of[i],
                " ".join("%.1f %.1f" % (cx, cy) for _ in range(7)),
                " ".join("0.000" for _ in range(7)),
                "0.000 0.000 1.000 0.000 0.000 0.000 0.000")
    emit(os.path.join(MOD, "map", "positions.txt"), pos)
    print("positions 补写 %d 个" % miss)

    # ---- climate / terrain / continent ----
    # 新省继承「重叠最大的源省」的归属；源省不在该文件里（气候有大量省没写，
    # 按温带默认）就往下试第二、第三重叠的源省。
    def block_of_id(fname):
        text = open(os.path.join(SRC_MAP, fname), encoding="utf-8-sig").read()
        out = {}
        for name, a, b in spans(text):
            for x in re.findall(r"\b(\d{1,4})\b", text[a:b]):
                out.setdefault(int(x), name)
        return out

    all_ids = list(id_of.values())
    # 切出来的卫所落在母单元内部，气候/洲必须跟母单元一致。按 tops 找源省会漏：
    # 桂林府是 tropical，但它的主导原版省 1840 不在原版 climate.txt 里（那一条是重建时
    # 补进去的），照 tops 找就会让桂林卫掉成「无气候」，在气候图上是个洞。
    idx_by_name = {u["name"]: i for i, u in enumerate(units, 1)}
    for fname in ("climate.txt", "continent.txt"):
        text = strip_ids(open(os.path.join(SRC_MAP, fname), encoding="utf-8-sig").read(), all_ids)
        where = block_of_id(fname)
        by_block = {}
        lost = []
        blk_of = {}
        for i in range(1, K + 1):
            pid = id_of[i]
            u = units[i - 1]
            blk = None
            if u.get("_carve") and u.get("_parent") in idx_by_name:
                # 母单元没有这一条（如开封府/云南府/贵阳府都不在 climate.txt），
                # 卫所也照旧不写，不能回头去 tops 里捡一个邻省的气候。
                blk = blk_of.get(idx_by_name[u["_parent"]])
            else:
                blk = next((where[v] for v in tops[i][:6] if v in where), None)
            ck = pin_key(u)
            if fname == "climate.txt" and ck in climate_override:
                blk = climate_override[ck]
            blk_of[i] = blk
            if not blk:
                lost.append("%d(%s)" % (pid, u["name"]))
                continue
            by_block.setdefault(blk, []).append(pid)
        for blk, pp in by_block.items():
            try:
                text = G.append_ids_to_block(text, blk, pp)
            except KeyError:
                print("  警告：%s 找不到块 %s" % (fname, blk))
        if lost:
            print("  %s 未写归属 %d 个（按该文件默认处理）：%s"
                  % (fname, len(lost), " ".join(lost[:6])))
        emit(os.path.join(MOD, "map", fname), text)

    # terrain 走 terrain_override；同样先抹掉再按新归属挂
    ttext = open(os.path.join(SRC_MAP, "terrain.txt"), encoding="utf-8-sig").read()
    tmap = G.terrain_assignments(ttext)
    ttext = strip_ids(ttext, all_ids)
    tby = {}
    for i in range(1, K + 1):
        pid = id_of[i]
        tname = next((tmap[v] for v in tops[i][:6] if v in tmap), None)
        if not tname:
            print("  警告：%s 的源省都查不到地形，按 farmlands 处理" % units[i - 1]["name"])
            tname = "farmlands"
        tby.setdefault(tname, []).append(pid)
    for blk, pp in tby.items():
        try:
            ttext = G.append_terrain_ids(ttext, blk, pp)
        except KeyError as e:
            print("  警告：terrain.txt %s" % e)
    emit(os.path.join(MOD, "map", "terrain.txt"), ttext, group="terrain.txt")

    # ---- 贸易节点：先摘掉再按新归属挂 ----
    ttext = open(SRC_TRADE, encoding="utf-8-sig").read()
    nodes = blocks_of(ttext)
    node_of = {}
    for nm, body in nodes.items():
        mm = re.search(r"members\s*=\s*\{([^}]*)\}", body)
        if not mm:
            continue
        for x in re.findall(r"\d+", mm.group(1)):
            node_of[int(x)] = nm
    add = {}
    for i in range(1, K + 1):
        pid = id_of[i]
        node = next((node_of[v] for v in tops[i][:6] if v in node_of), None)
        if not node:
            print("  警告：%s 的源省都不在贸易节点里" % units[i - 1]["name"])
            continue
        add.setdefault(node, []).append(pid)
    ours = set(id_of.values())
    edits = []
    for nm, a, b in spans(ttext):
        body = ttext[a:b]
        mm = re.search(r"members\s*=\s*\{([^}]*)\}", body)
        if not mm:
            continue
        cur = [int(x) for x in re.findall(r"\d+", mm.group(1))]
        kept = [x for x in cur if x not in ours]
        newc = " ".join(str(x) for x in kept + add.get(nm, []))
        edits.append((a + mm.start(1), a + mm.end(1), newc))
    for s0, s1, newc in sorted(edits, reverse=True):
        ttext = ttext[:s0] + newc + ttext[s1:]
    os.makedirs(os.path.join(MOD, "common", "tradenodes"), exist_ok=True)
    emit(os.path.join(MOD, "common", "tradenodes", "00_tradenodes.txt"), ttext,
         group="00_tradenodes.txt")
    print("贸易节点：%s" % ", ".join("%s +%d" % (k, len(v)) for k, v in add.items()))

    # ---- 历史 ----
    pdir = os.path.join(MOD, "history", "provinces")
    os.makedirs(pdir, exist_ok=True)
    expected = {}
    for i in range(1, K + 1):
        pid = id_of[i]
        u = units[i - 1]
        fname = "%d - %s.txt" % (pid, u["en"])
        # 复用原版 id 时必须与原版文件同名：不同名会两份并存，游戏按文件名顺序读，
        # 原版那份排在后面就会压过我们（2169 - Baoning vs 原版 2169 - Langzhong：
        # 实测游戏里显示 Langzhong + grain + 原版 dev）。同名 = 覆盖原版，只留一份。
        vsrc = find_history(pid, [SRC_PROV])
        if vsrc:
            fname = os.path.basename(vsrc)
        expected[pid] = fname
        src = find_history(dom[i], [SRC_PROV])
        if not src:
            print("  警告：找不到源省 %s 的历史文件" % dom[i])
            continue
        text = open(src, encoding="utf-8-sig").read()
        gk = pin_key(u)
        if gk in goods_override:
            text = re.sub(r"(?m)^trade_goods\s*=.*$",
                          "trade_goods = %s" % goods_override[gk], text, count=1)
        for key, val in (("base_tax", dev[i - 1][0]), ("base_production", dev[i - 1][1]),
                         ("base_manpower", dev[i - 1][2])):
            text = re.sub(r"(?m)^%s\s*=\s*\d+" % key, "%s = %d" % (key, val), text, count=1)
        text = re.sub(r"(?m)^center_of_trade\s*=.*\n", "", text)
        text = re.sub(r"(?m)^add_fort\s*=.*\n", "", text)
        text = re.sub(r"(?m)^fort_\w+\s*=.*\n", "", text)
        # 原版模板可能由多个新省共用，设施按府卫显式落点。
        buildings = []
        if gk in starting_forts:
            buildings.append("fort_15th = yes")
        if gk in starting_trade_centers:
            buildings.append(f"center_of_trade = {starting_trade_centers[gk]}")
        if buildings:
            text, city_found = re.subn(
                r"(?m)^is_city[ \t]*=[ \t]*yes\b[^\n]*$",
                lambda match: "\n".join([match[0], *buildings]),
                text,
                count=1,
            )
            if not city_found:
                raise ValueError(f"开局设施缺少城市记录：{gk}")
        # 首行注释沿用源省的旧名（`#1816 - Beijing`），改成这个省自己的名字
        text = re.sub(r"(?m)^#\s*%d\s*-\s*.*$" % dom[i],
                      "# %d - %s" % (pid, u["en"]), text, count=1)
        if re.search(r"(?m)^capital\s*=", text):
            text = re.sub(r'(?m)^capital\s*=.*$', 'capital = "%s"' % CAP_TOKEN, text, count=1)
        # capital 写原始编码字节（不走 localisation），其余仍是 UTF-8
        data = text.encode("utf-8").replace(CAP_TOKEN.encode(), cap_bytes(city_name(u)))
        emit(os.path.join(pdir, fname), data, group="history")

    # ---- 清理旧文件（移到 _local/trash_stale，不直接删）----
    os.makedirs(TRASH, exist_ok=True)
    moved = 0
    for f in sorted(os.listdir(pdir)):
        m = re.match(r"(\d+)", f)
        if not m:
            continue
        pid = int(m.group(1))
        if expected.get(pid) == f:
            continue
        if pid in expected or pid >= id_start:
            shutil.move(os.path.join(pdir, f), os.path.join(TRASH, f))
            moved += 1
    print("旧历史文件移入 %s：%d 个" % (TRASH, moved))

    # ---- 本地化 ----
    write_loc(units, id_of, id_start)
    print("完成")


def write_loc(units, id_of, id_start):
    """先写明文源 `_local/*.yml`，再由它编码出游戏用的产物。

    2026-11-13 改（D-0033）：以前直接写 `mod/localisation/` 的编码产物，`_local` 从不更新，
    结果明文源缺省名、还留着旧名字，谁按 AGENTS.md §8.1 改 `_local` 就会把省名改坏。
    现在 `_local` 是唯一源，产物只是它的编码副本。
    """
    import importlib.util as iu
    spec = iu.spec_from_file_location("eu4loc", os.path.join(HERE, "tools", "eu4_loc.py"))
    m = iu.module_from_spec(spec)
    spec.loader.exec_module(m)
    src = os.path.join(HERE, "_local", "zzzz_lixue_provinces_l_english.yml")
    dst = os.path.join(MOD, "localisation", "replace",
                       "zzzz_lixue_provinces_l_english.yml")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    os.makedirs(os.path.dirname(src), exist_ok=True)
    text = open(src, encoding="utf-8-sig").read() if os.path.exists(src) else "l_english:\n"
    managed = set(id_of.values())
    kept = []
    for line in text.split("\n"):
        pm = re.match(r"\s*PROV(\d+):", line)
        if pm and (int(pm.group(1)) in managed or int(pm.group(1)) >= id_start):
            continue
        s = line.strip()
        # 自己的旧段注释一并清掉，否则每跑一次多一行
        if s.startswith("# 明代府州（tools/rebuild_han.py 生成）") \
                or s.startswith("# 新省份（tools/gen_province_map.py 生成）"):
            continue
        kept.append(line)
    lines = [' PROV%d:0 "%s"' % (id_of[i], units[i - 1]["name"]) for i in range(1, len(units) + 1)]
    out = "\n".join(kept).rstrip("\n") + "\n # 明代府州（tools/rebuild_han.py 生成）\n" \
        + "\n".join(lines) + "\n"
    # 明文源：UTF-8 + BOM，可以直接手改
    with open(src, "wb") as f:
        f.write(b"\xef\xbb\xbf" + out.encode("utf-8"))
    # 产物：同一份明文编码，走同一个出口
    emit(dst, b"\xef\xbb\xbf" + m.encode_text(out).encode("utf-8"), group="loc")


if __name__ == "__main__":
    main()
