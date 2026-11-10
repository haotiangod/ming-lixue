#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把原版省份切成多块，生成新省份所需的整套地图文件。

为什么需要它
    EU4 的省份是「地图上的像素色块」，不是纯文本。新增省份必须同时满足：
    provinces.bmp 有色块、definition.csv 有 RGB 行、area.txt 挂进区域、
    positions.txt 有坐标、climate/terrain/continent 有归属、
    default.map 的 max_provinces 覆盖新 id、history/provinces 有历史、loc 有名字。
    这个脚本从原版地图出发，按 data/province_plan.json 的描述切块并写齐上面全部文件。

输出（全部写进 mod/，不碰原版）
    mod/map/provinces.bmp
    mod/map/definition.csv
    mod/map/default.map
    mod/map/area.txt
    mod/map/region.txt        （只有新建 area 时才写）
    mod/map/positions.txt
    mod/map/climate.txt  terrain.txt  continent.txt
    mod/history/provinces/<id> - <Name>.txt
    mod/localisation/zz_lixue_provinces_l_english.yml

用法
    python tools/gen_province_map.py                # 全部按 plan 执行
    python tools/gen_province_map.py --only 662     # 只切这些源省份（调试）
    python tools/gen_province_map.py --preview out.png --only 662
    python tools/gen_province_map.py --dry-run
"""

import os
import re
import sys
import json
import math

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import PchipInterpolator

EU4 = r"C:\Program Files (x86)\Steam\steamapps\common\Europa Universalis IV"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# LIXUE_MOD_DIR 可把输出改到临时目录，用于「只试算、不入库」的对比。
MOD = os.environ.get("LIXUE_MOD_DIR") or os.path.join(HERE, "mod")
# LIXUE_PLAN 可指向另一份 plan（试算用），默认是仓库里那份。
PLAN = os.environ.get("LIXUE_PLAN") or os.path.join(HERE, "data", "province_plan.json")

SRC_MAP = os.path.join(EU4, "map")
SRC_PROV = os.path.join(EU4, "history", "provinces")


# --------------------------------------------------------------------------
# 文本工具
# --------------------------------------------------------------------------
def strip_comments(text):
    """把注释字符替换成空格，**保持字符串长度不变**。

    为什么必须等长
        block_spans() 返回的括号位置会被拿去切原文（text[:a] + body + text[b:]）。
        早期版本遇到 # 就 break，丢掉注释字符，得到的索引比原文位置小；
        原版 continent.txt / area.txt 里满是 `# Germany 1.30`、`4020# Comoros`
        这样的注释，索引一错位就切出重复片段——
        实际后果是 mod/map/continent.txt 里 4、232 被同时写进 europe 和 asia，
        并且 4232 掉出所有块（2026-11-10 查实）。
        等长遮罩后，索引在原文与去注释文本里通用。
    """
    out = []
    for line in text.split("\n"):
        quote = False
        in_comment = False
        buf = []
        for ch in line:
            if ch == '"':
                quote = not quote
            if ch == "#" and not quote:
                in_comment = True
            buf.append(" " if in_comment else ch)
        out.append("".join(buf))
    return "\n".join(out)


def block_spans(text):
    """返回 [(name, start_of_body, end_of_body)]，只看顶层 name = { ... }。"""
    s = strip_comments(text)
    spans = []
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
        spans.append((m.group(1), k + 1, j))
        i = j + 1
    return spans


# --------------------------------------------------------------------------
# 读原版数据
# --------------------------------------------------------------------------
def read_definition():
    """id -> (r,g,b,name)，以及 rgb -> id。"""
    by_id, by_rgb = {}, {}
    with open(os.path.join(SRC_MAP, "definition.csv"), encoding="latin-1") as f:
        for line in f:
            p = line.rstrip("\n").split(";")
            if len(p) < 5 or not p[0].isdigit():
                continue
            pid = int(p[0])
            rgb = (int(p[1]), int(p[2]), int(p[3]))
            by_id[pid] = (rgb, p[4])
            by_rgb[rgb] = pid
    return by_id, by_rgb


def parse_tree(text):
    """嵌套解析全部 name = { ... } 块，返回 [(name, body_start, body_end, depth)]。

    block_spans() 只看顶层；terrain.txt 的省份分配却在两层深处
    （categories → <地形名> → terrain_override），所以需要这个。
    strip_comments 是等长遮罩，返回值可以直接拿去切原文。
    """
    s = strip_comments(text)
    out = []

    def walk(i, end, depth):
        while i < end:
            m = re.compile(r"([A-Za-z_0-9]+)\s*=\s*\{").search(s, i, end)
            if not m:
                break
            k = m.end() - 1
            d = 0
            j = k
            while j < end:
                if s[j] == "{":
                    d += 1
                elif s[j] == "}":
                    d -= 1
                    if d == 0:
                        break
                j += 1
            out.append((m.group(1), k + 1, j, depth))
            walk(k + 1, j, depth + 1)
            i = j + 1

    walk(0, len(s), 0)
    return out


def terrain_assignments(text):
    """terrain.txt 专用：返回 {province_id: 地形名}。

    文件结构是 categories = { <地形> = { color = {...} terrain_override = { 省份id } } }，
    省份藏在第三层，且 categories 本体里全是 RGB 数字，
    所以「按块名找源省」会误判成 categories（2026-11-10 的实际事故）。
    """
    tree = parse_tree(text)
    lvl1 = [(n, a, b) for n, a, b, d in tree if d == 1]
    result = {}
    for name, a, b, d in tree:
        if name != "terrain_override" or d != 2:
            continue
        parent = None
        for n1, a1, b1 in lvl1:
            if a1 <= a and b <= b1:
                parent = n1
                break
        if not parent:
            continue
        for pid in re.findall(r"\b(\d{1,4})\b", text[a:b]):
            result[int(pid)] = parent
    return result


def append_terrain_ids(text, terrain_name, ids):
    """把省份 id 追加到 <地形名> 的 terrain_override 里（不是 categories 本体）。"""
    tree = parse_tree(text)
    lvl1 = [(n, a, b) for n, a, b, d in tree if d == 1 and n == terrain_name]
    if not lvl1:
        raise KeyError("地形 %s 不存在" % terrain_name)
    _, a1, b1 = lvl1[0]
    target = None
    for name, a, b, d in tree:
        if name == "terrain_override" and d == 2 and a1 <= a and b <= b1:
            target = (a, b)
            break
    if not target:
        raise KeyError("地形 %s 没有 terrain_override" % terrain_name)
    a, b = target
    return text[:a] + _insert_ids(text[a:b], ids, indent="\t\t\t") + text[b:]


def surrounding_ids(pid):
    """某个省在 area/climate/continent 里所在的块名，用于新省继承。

    terrain.txt 不在这里处理——它的省份写在两层深的 terrain_override 里，
    见 terrain_assignments()。
    """
    out = {}
    for fname, key in [("area.txt", "area"), ("climate.txt", "climate"),
                       ("continent.txt", "continent")]:
        text = open(os.path.join(SRC_MAP, fname), encoding="utf-8-sig", errors="ignore").read()
        hit = None
        for name, a, b in block_spans(text):
            ids = set(int(x) for x in re.findall(r"\b(\d{1,4})\b", text[a:b]))
            if pid in ids:
                hit = name
                break
        out[key] = hit
    return out


# --------------------------------------------------------------------------
# 切块
# --------------------------------------------------------------------------
WOB_STATS = {"full": 0, "reduced": 0, "straight": 0}


def split_mask(mask, k, rng, wobble=6.0, axis=None, cuts_at=None, min_pixels=1,
               harmonics=1):
    """把一个二维布尔掩膜沿长轴切成 k 块，边界带平滑扰动。

    先定 k-1 条切线，再给每条切线叠加一条「沿垂直方向平滑变化」的偏移曲线
    （±wobble 像素），这样边界是缓弯而不是锯齿。

    axis 可强制切分方向（plan 里的 "axis"）：
      None  按长轴自动（原行为）
      "ew"  自西向东切，块序即 西→东
      "ns"  自北向南切，块序即 北→南
    需要它是因为「地名沿哪条线排」由地理决定，不由外接矩形决定：
    北京是 44×44 的正方形，自动判成南北切，可通州在城东；真定府也是方形，
    可顺德府在南。这类必须人工指定。

    harmonics 定扰动曲线的尺度数（plan 里的 "harmonics"，默认 1）：
      1 = 只有一种波长，看起来像「用波浪尺子画的一条线」；
      3 = 长/中/短三种波长按 0.55/0.30/0.15 分摊幅度，接近真实海岸线的自相似观感。
    总幅度仍受 wobble 与剪裁约束，不会因为叠尺度而越界。

    cuts_at 可按「沿轴相对位置」指定切线（plan 里的 "cuts"，0–1 的升序列表）。
    不写则按像素数等分，也就是每块面积相等。
    需要它的理由：地名之间的间距和面积无关。通州 116.66E 与蓟州 117.40E 只差
    10 像素，等面积切出来的那条线正好落在两者中间偏西，于是通州被切进顺天府、
    蓟州被切进通州，两个名字都错位一格；宁武关 112.28E 与代州 112.85E 同理。
    指定切线位置后按位置切，不看面积。
    """
    ys, xs = np.nonzero(mask)
    if len(xs) < k:
        raise ValueError("像素太少，切不动")
    h = ys.max() - ys.min() + 1
    w = xs.max() - xs.min() + 1
    if axis == "ew":
        along_y = False
    elif axis == "ns":
        along_y = True
    else:
        along_y = h >= w                   # 长轴方向

    coord = ys.astype(np.int32) if along_y else xs.astype(np.int32)
    perp = xs.astype(np.int32) if along_y else ys.astype(np.int32)
    lo, hi = int(coord.min()), int(coord.max())
    span = hi - lo + 1

    # 切线：默认按像素数分位（等面积），plan 给了 cuts 就按相对位置
    if cuts_at:
        coords = sorted(int(round(lo + float(f) * (span - 1))) for f in cuts_at)
        cut_list = []
        for c in coords:
            c = min(max(c, lo + 1), hi - 1)
            if cut_list and c <= cut_list[-1]:
                c = cut_list[-1] + 1
            cut_list.append(c)
        if len(cut_list) != k - 1:
            raise ValueError("cuts 需要 %d 个位置，给了 %d 个" % (k - 1, len(cut_list)))
    else:
        counts = np.bincount(coord - lo, minlength=span)
        csum = np.cumsum(counts)
        total = int(csum[-1])
        cut_list = []
        for i in range(1, k):
            target = total * i / k
            c = int(np.searchsorted(csum, target)) + lo
            c = min(max(c, lo + 1), hi - 1)
            if cut_list and c <= cut_list[-1]:
                c = cut_list[-1] + 1
            cut_list.append(c)

    # 每条切线一条平滑偏移曲线
    plo, phi = int(perp.min()), int(perp.max())
    plen = phi - plo + 1
    # 波浪幅度不能超过跨度的一小部分，否则切线会横穿整个省
    amp = min(wobble, plen * 0.28)
    n_ctrl = max(3, plen // 6 + 2)
    ctrl_x = np.linspace(0, plen - 1, n_ctrl)
    # 扰动曲线的随机数从一份独立种子派生：主 rng 只在这里取一次整数。
    # 这样下面「试到切出 k 块为止」的重试不会改动后续 plan 的随机流。
    crng = np.random.default_rng(int(rng.integers(0, 2 ** 31 - 1)))
    # 多尺度：波长长的分量权重最大，短的分量只做纹理。
    # 单一尺度画出来的边界只有一种"摆动频率"，放大看像被尺子推过的波浪；
    # 真实边界是自相似的，大湾里套小湾，所以要叠几层。
    if int(harmonics) >= 3:
        layers = [(max(3, plen // 12 + 2), 0.55),
                  (max(4, plen // 6 + 2), 0.30),
                  (max(6, plen // 3 + 2), 0.15)]
    elif int(harmonics) == 2:
        layers = [(max(3, plen // 10 + 2), 0.65),
                  (max(5, plen // 4 + 2), 0.35)]
    else:
        layers = [(n_ctrl, 1.0)]
    ctrl_y = []
    for _ in cut_list:
        per_layer = []
        for n, w in layers:
            xs_c = np.linspace(0, plen - 1, n)
            per_layer.append((xs_c, crng.uniform(-1.0, 1.0, n), w))
        ctrl_y.append(per_layer)

    # 每一列（沿切分轴）在切分方向上的真实范围。切线必须落在这一段里，
    # 否则那一列会被整段判给某一侧，切出来的碎块被 fix_connectivity 并进邻居，
    # 一整块就此消失——这正是 2026-11-10 只能把 wobble 压到 0、省界全是直线的根因。
    ppos = (perp - plo).astype(np.int32)
    cmin = np.full(plen, 10 ** 9, dtype=np.int32)
    cmax = np.full(plen, -10 ** 9, dtype=np.int32)
    np.minimum.at(cmin, ppos, coord)
    np.maximum.at(cmax, ppos, coord)
    has = cmax >= cmin
    rowmid = np.where(has, (cmin + cmax) / 2.0, 0.0)

    def build_offsets(scale):
        """按当前幅度比例造偏移曲线，并夹在省界以内。"""
        out = []
        for j, c in enumerate(cut_list):
            gx = np.arange(plen)
            curve = np.zeros(plen)
            for xs_c, ys_c, w in ctrl_y[j]:
                curve += PchipInterpolator(xs_c, ys_c * amp * scale * w)(gx)
            low = np.maximum(-amp, cmin + 1 - c)
            high = np.minimum(amp, cmax - 1 - c)
            bad = (~has) | (low > high)
            low = np.where(bad, rowmid - c, low)
            high = np.where(bad, rowmid - c, high)
            out.append(np.clip(curve, low, high))
        return out

    def build_pieces(offs):
        part_idx = np.zeros(len(xs), dtype=np.int16)
        for j, c in enumerate(cut_list):
            part_idx += (coord >= c + offs[j][ppos]).astype(np.int16)
        out = []
        for i in range(k):
            m = np.zeros_like(mask, dtype=bool)
            sel = part_idx == i
            m[ys[sel], xs[sel]] = True
            out.append(m)
        return out

    # 从满幅度往下降，直到真的切出 k 块。窄省/细腰处满幅度仍会塌，
    # 依次降幅比直接设 0 好：多数条目第一档就成，形状仍是弯的。
    result = None
    for scale in (1.0, 0.75, 0.5, 0.3, 0.15, 0.0):
        cand = fix_connectivity(build_pieces(build_offsets(scale)), mask)
        if sum(1 for p in cand if p.any()) == k and min(int(p.sum()) for p in cand) >= min_pixels:
            result = cand
            WOB_STATS["full" if scale == 1.0 else ("straight" if scale == 0.0 else "reduced")] += 1
            break
    if result is None:
        result = fix_connectivity(build_pieces(build_offsets(0.0)), mask)
        WOB_STATS["straight"] += 1
    return result


_FIELD_CACHE = {}


def terrain_fields():
    """读原版 heightmap.bmp（高程）与 rivers.bmp（河道），全图只读一次。

    两个文件与 provinces.bmp 同为 5632×2048，坐标直接对齐，不需要缩放。
    rivers.bmp 的编码：122,122,122 是陆地底色、255,255,255 是海，其余颜色是河道。
    heightmap 是 8-bit 灰度，全球高程压进 0–255；实测华北平原 97、太行以西 125，
    落差够用来分辨山地与平地。
    """
    if "elev" not in _FIELD_CACHE:
        h = np.array(Image.open(os.path.join(SRC_MAP, "heightmap.bmp")).convert("L"),
                     dtype=np.float32)
        r = np.array(Image.open(os.path.join(SRC_MAP, "rivers.bmp")).convert("RGB"),
                     dtype=np.uint8)
        land = (r[:, :, 0] == 122) & (r[:, :, 1] == 122) & (r[:, :, 2] == 122)
        sea = (r[:, :, 0] == 255) & (r[:, :, 1] == 255) & (r[:, :, 2] == 255)
        _FIELD_CACHE["elev"] = h
        _FIELD_CACHE["river"] = ~land & ~sea
    return _FIELD_CACHE["elev"], _FIELD_CACHE["river"]


# 2026-11-10 用八城（顺天/应天/西安/济南/成都/重庆/汉中/兰州）的已知经纬度拟合，
# 残差 ≤0.4°（≈6 px）。plan 里写经纬度当种子时按这条线换成像素。
def lonlat_to_px(lon, lat):
    return ((float(lon) + 173.5307) / 0.062700, (80.6470 - float(lat)) / 0.056072)


def _balance_area(lab, caps, cost, local, rounds=80):
    """把超额块的相接像素成批划给欠额块，直到各块面积接近 caps。

    为什么要它：扩张是「先到先得」，种子落在窄处、角落的那块抢不过邻居，
    面积会严重偏（实测 4194 永平府 651/41、2164 南宁 565/9/204/280）。

    搬给 under 的像素一定与 under 相邻，所以 under 不会因此碎裂；
    over 会掉一层外皮，但只掉最外层，主体保得住。
    每轮搬「差额的一半」，两三轮就收敛，不用逐像素跑上千轮。
    """
    k = len(caps)
    for _ in range(rounds):
        known = local & (lab >= 0)
        sizes = np.bincount(lab[known], minlength=k).astype(np.int64)
        diff = sizes - caps
        over = int(np.argmax(diff))
        under = int(np.argmin(diff))
        if diff[over] <= 0 or diff[under] >= 0:
            break
        nbr = ndimage.binary_dilation(lab == under, iterations=1)
        cand = (lab == over) & nbr
        if not cand.any():
            # 两块不相邻：找任意一个与 under 相接的超额块来出地
            picked = False
            for o in np.unique(lab[nbr & local]):
                if o < 0 or o == under or diff[o] <= 0:
                    continue
                cand = (lab == o) & nbr
                if cand.any():
                    over = int(o)
                    picked = True
                    break
            if not picked:
                break
        ys, xs = np.nonzero(cand)
        need = int(min(diff[over], -diff[under]))
        take = min(len(ys), max(1, need // 2))
        if take >= len(ys):
            lab[ys, xs] = under
        else:
            # 优先搬代价最高的：它在代价场上本来就最不像属于 over
            idx = np.argsort(-cost[ys, xs])[:take]
            lab[ys[idx], xs[idx]] = under
    return lab


_NEIGH8 = ((1, 0), (-1, 0), (0, 1), (0, -1),
           (1, 1), (1, -1), (-1, 1), (-1, -1))


def _grow_weighted(local, seeds_local, cost, speed, H, W):
    """多源最短路扩张，每块的边权再除以 speed[i]——speed 越大扩张越快、占得越多。

    与 `_grow_capped` 的区别：这里不设硬上限，所有像素都会被认领。
    硬上限会留下空洞（吃满 cap 的块已经挡住了路，没吃满的邻块又够不着），
    空洞随后按最近邻补，反而把面积推得更偏。面积改成事后用 speed 迭代来匹配。
    """
    import heapq
    k = len(seeds_local)
    lab = np.full((H, W), -1, np.int16)
    heap = []
    for i, (sx, sy) in enumerate(seeds_local):
        x, y = int(round(sx)), int(round(sy))
        if not (0 <= y < H and 0 <= x < W and local[y, x]):
            yy, xx = np.nonzero(local)
            j = int(np.argmin((xx - x) ** 2 + (yy - y) ** 2))
            y, x = int(yy[j]), int(xx[j])
        # 3×3 的核 + 核外邻居入堆，等价于从一小片起步而不是单像素，
        # 避免种子挨太近时弱的那块还没扩张就被围死。
        core = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < H and 0 <= nx < W and local[ny, nx] and lab[ny, nx] == -1:
                    lab[ny, nx] = i
                    core.append((ny, nx))
        if not core:
            lab[y, x] = i
            core = [(y, x)]
        for cy, cx in core:
            for dy, dx in _NEIGH8:
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and local[ny, nx] and lab[ny, nx] == -1:
                    step = 1.41421356 if (dy and dx) else 1.0
                    heapq.heappush(heap, (cost[ny, nx] * step / speed[i], i, ny, nx))
    while heap:
        c, i, y, x = heapq.heappop(heap)
        if lab[y, x] != -1:
            continue
        lab[y, x] = i
        si = speed[i]
        for dy, dx in _NEIGH8:
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W and local[ny, nx] and lab[ny, nx] == -1:
                step = 1.41421356 if (dy and dx) else 1.0
                heapq.heappush(heap, (c + cost[ny, nx] * step / si, i, ny, nx))
    return lab


def _grow_capped(local, seeds_local, cost, caps, H, W):
    """带面积额度的最短路扩张：每块最多吃 caps[i] 个像素，按累计代价最小优先。

    为什么用额度而不是调权重：调权重靠 1/w 改扩散速度，二维下面积对权重并不线性，
    实测反复迭代也不收敛（1838 曾出现 740/32/42 这种一边倒）。额度是硬约束，
    份额写多少就是多少，且先到先得保证每块都连通、都非空。

    代价场里山与河被抬高，于是大家都绕开它们，**在抬高处相遇**——
    分界线因此贴着山脚、沿着河走，而不是一把尺子推过去的一条波浪。
    """
    import heapq
    k = len(seeds_local)
    lab = np.full((H, W), -1, np.int16)
    cnt = [0] * k
    heap = []
    for i, (sx, sy) in enumerate(seeds_local):
        x, y = int(round(sx)), int(round(sy))
        if not (0 <= y < H and 0 <= x < W and local[y, x]):
            yy, xx = np.nonzero(local)
            j = int(np.argmin((xx - x) ** 2 + (yy - y) ** 2))
            y, x = int(yy[j]), int(xx[j])
        # 先占一个 3×3 的核，再把核的未占邻居压进堆当扩张起点。
        # 只给单像素种子时，种子挨得近的那块可能在第二次扩张前就被邻居围死
        # （面积停在 1，随后被 rebalance 当碎块并掉，块数就少一块）。
        core = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < H and 0 <= nx < W and local[ny, nx] and lab[ny, nx] == -1:
                    lab[ny, nx] = i
                    cnt[i] += 1
                    core.append((ny, nx))
        if not core:                      # 两个种子几乎重合，核被先来的占满
            lab[y, x] = i
            cnt[i] += 1
            core = [(y, x)]
        for cy, cx in core:
            for dy, dx in _NEIGH8:
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and local[ny, nx] and lab[ny, nx] == -1:
                    step = 1.41421356 if (dy and dx) else 1.0
                    heapq.heappush(heap, (cost[ny, nx] * step, i, ny, nx))
    while heap:
        c, i, y, x = heapq.heappop(heap)
        if lab[y, x] != -1 or cnt[i] >= caps[i]:
            continue
        lab[y, x] = i
        cnt[i] += 1
        for dy, dx in _NEIGH8:
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W and local[ny, nx] and lab[ny, nx] == -1:
                # 对角步长按 √2 计。只用 4 邻域时最短路天然贴着网格轴走，
                # 边界会出现成排的水平/垂直段——那正是用户说的「线条太直」。
                step = 1.41421356 if (dy and dx) else 1.0
                heapq.heappush(heap, (c + cost[ny, nx] * step, i, ny, nx))
    return lab


def _multiscale_noise(shape, rng, layers):
    """三层不同波长的平滑噪声叠加，模拟自相似的边界。

    单一波长加出来只有一种摆动频率，放大看像被尺子推过的波浪；真实边界是大湾套小湾。
    每层先归一化到标准差 1 再乘权重，保证各层贡献可控。
    """
    out = np.zeros(shape, dtype=np.float64)
    for sigma, weight in layers:
        f = rng.normal(0.0, 1.0, shape).astype(np.float64)
        f = ndimage.gaussian_filter(f, sigma=max(0.8, float(sigma)), mode="nearest")
        sd = f.std()
        if sd > 1e-9:
            f = f / sd
        out += float(weight) * f
    return out


def split_terrain(mask, k, rng, axis=None, cuts_at=None, seeds=None, weights=None,
                  elev_w=6.0, river_w=1.6, noise_w=1.4, min_pixels=1):
    """按地形分区：界线沿山脚、沿河谷走，而不是沿一条直/波浪切线走。

    为什么要它：`split_mask` 的界线是「每个纵列一个阈值」的函数图像 y=f(x)，
    画不出半岛、凹湾这类二维形状。用户 2026-11-10 20:0x 指出，参考 mod 与历史
    府界都是「随山川形便」，问怎么做到。

    做法分两步：
    1. 用 `split_mask(wobble=0)` 取一份**直线参考分段**，每段质心当种子。
       这样块序、份额、大致方位都沿用 plan 里已经定好的东西，地名不会错位——
       这是安全的关键：不重排，只换边界形状。
       plan 里显式给了 seeds（经纬度或像素）时跳过这一步，直接用给的。
    2. 在这些种子上做带额度的最短路扩张。代价场里山与河被抬高，各块绕开它们，
       在抬高处相遇，于是分界贴着山脚与河道。

    高程基准是**按块自适应**的（取 mask 内 25 分位当平地基准），因为平原 97、
    云贵高原 120+，用全局常数会让高原整片变成「山」，块被压成条。
    """
    ys, xs = np.nonzero(mask)
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    H, W = y1 - y0 + 1, x1 - x0 + 1
    local = mask[y0:y1 + 1, x0:x1 + 1]

    # 主随机流只取一个整数，内部全从这个种子派生。
    # 这样改本条的参数（幅度、层数）不会连带挪动后面其它省的随机流——
    # 2026-11-10 已经因为共用一条流踩过两次「前面加一条、后面少切一块」。
    sub = int(rng.integers(0, 2 ** 31 - 1))

    # 1) 种子
    if seeds:
        pts = []
        for s in seeds:
            if isinstance(s, dict):
                if "px" in s:
                    px, py = s["px"]
                else:
                    px, py = lonlat_to_px(s["lon"], s["lat"])
            else:
                px, py = s[0], s[1]
                if abs(px) <= 180 and abs(py) <= 90:      # 像经纬度就按经纬度换
                    px, py = lonlat_to_px(px, py)
            pts.append((float(px) - x0, float(py) - y0))
        if len(pts) != k:
            raise SystemExit("seeds 数 %d 与块数 %d 不一致" % (len(pts), k))
    else:
        ref = split_mask(mask, k, np.random.default_rng(sub),
                         wobble=0.0, axis=axis, cuts_at=cuts_at,
                         min_pixels=min_pixels, harmonics=1)
        pts = []
        for p in ref:
            px, py = part_centroid(p)     # part_centroid 返回 (x, y)
            pts.append((px - x0, py - y0))
        if len(pts) != k:                                  # 参考分段没切够，退回绝对切法
            pts = [((i + 0.5) * W / k, H / 2) for i in range(k)]

    # 2) 代价场
    elev, river = terrain_fields()
    e = elev[y0:y1 + 1, x0:x1 + 1].astype(np.float32)
    rv = river[y0:y1 + 1, x0:x1 + 1]
    lo = float(np.percentile(e[local], 25)) if local.any() else 0.0
    span = max(6.0, float(np.percentile(e[local], 90) - lo))
    z = np.clip((e - lo) / span, 0.0, 3.0)
    cost = 1.0 + float(elev_w) * z * z
    if river_w:
        # 河流两侧各留 1 px 缓冲区：只标河道本身时，分界线会紧贴某一岸，
        # 看起来像「河只归一家」；加缓冲后两侧都贵，界线更可能落在河心上。
        halo = ndimage.binary_dilation(rv, iterations=1)
        cost = cost + float(river_w) * rv + 0.5 * float(river_w) * (halo & ~rv)
    cost = cost.astype(np.float64)

    # 噪声项：地形只决定「界线大致贴哪里」，真正让界线不规则的是这一项。
    # 2026-11-10 实测：只有地形时，均匀平原上的生长等于欧氏 Voronoi，
    # 界线是等距双曲线，比原来的波浪切线**更平滑**（周长比 1.28→1.58 只在扁块成立，
    # 692 怀庆反而 1.21→1.06）。加噪声后才有自相似的曲折。
    if noise_w:
        span_px = max(H, W)
        # 尺度必须和块同量级才看得见。2026-11-10 第一版取 块宽/9（约 6 px），
        # 边界只是微微抖，周长比几乎不动；改成 宽/4 起才有「大湾套小湾」。
        layers = [(max(2.5, span_px / 4.0), 0.55),
                  (max(1.6, span_px / 10.0), 0.30),
                  (max(1.0, span_px / 25.0), 0.15)]
        cost = cost + float(noise_w) * np.clip(
            _multiscale_noise((H, W), np.random.default_rng(sub + 1), layers), -2.5, 2.5)

    # 3) 扩张与面积匹配
    #    扩张不设上限（设了会留空洞：吃满的块已经挡住路，没吃满的邻块又够不着），
    #    面积改用「成批划界」校正，见 _balance_area。
    total = int(local.sum())
    w = np.array([max(1e-6, float(t)) for t in (weights or [1.0] * k)], dtype=float)
    w = w / w.sum()
    caps = np.maximum(1, np.round(w * total).astype(int))
    caps[int(np.argmax(w))] += total - int(caps.sum())
    lab = _grow_weighted(local, pts, cost, np.ones(k), H, W)
    lab = _balance_area(lab, caps, cost, local)

    if (lab < 0).any():                     # 万一有够不着的像素（洞），按最近邻归位
        idx = ndimage.distance_transform_edt(lab < 0, return_distances=False,
                                             return_indices=True)
        lab = lab[tuple(idx)]

    out = []
    for i in range(k):
        m = np.zeros_like(mask)
        m[y0:y1 + 1, x0:x1 + 1] = (lab == i) & local
        out.append(m)
    return fix_connectivity(out, mask)


def fix_connectivity(parts, whole):
    """保证每块连通。

    做法：每块只保留最大的连通块，其余连通块**整块**搬给「接触像素最多」的兄弟块，
    反复到不再变化为止。

    旧版把散落像素一起塞给所有接触到它的兄弟块，结果既可能把某像素判给两块，
    也可能因为来回搬而震荡，跑满 4 轮就退出——2026-11-10 查到两个真实后果：
    4958 忠州有一块 58 px 的飞地、4962 巴州有一块 53 px 的飞地，都脱离了本体。
    整块搬则不会震荡：每次搬完，源块的连通块数至少减一。

    搬不动（四周没有任何兄弟块）的连通块保留原样——那是原省本来就有的岛，
    例如 1822 苏州带崇明、2139 莱州带 4 px 小岛，原版如此，不该抹掉。
    """
    parts = [p.copy() for p in parts]
    for _ in range(12):
        moved = False
        for i, p in enumerate(parts):
            lab, n = ndimage.label(p)
            if n <= 1:
                continue
            sizes = ndimage.sum(p, lab, range(1, n + 1))
            keep = int(np.argmax(sizes)) + 1
            for c in range(1, n + 1):
                if c == keep:
                    continue
                comp = (lab == c)
                best, best_n = None, 0
                for j, q in enumerate(parts):
                    if j == i:
                        continue
                    nb = int((ndimage.binary_dilation(q, iterations=1) & comp).sum())
                    if nb > best_n:
                        best_n, best = nb, j
                if best is None:
                    continue
                parts[best] = parts[best] | comp
                parts[i] = parts[i] & ~comp
                moved = True
        if not moved:
            break
    return parts


def rebalance_parts(parts, min_pixels):
    """把过小的块并给接壤最多的兄弟块。"""
    changed = True
    while changed:
        changed = False
        sizes = [int(p.sum()) for p in parts]
        for i, s in enumerate(sizes):
            if s == 0 or s >= min_pixels:
                continue
            best, best_n = None, -1
            for j, q in enumerate(parts):
                if j == i or sizes[j] == 0:
                    continue
                nb = ndimage.binary_dilation(q, iterations=1) & parts[i]
                n = int(nb.sum())
                if n > best_n:
                    best, best_n = j, n
            if best is None:
                continue
            parts[best] = parts[best] | parts[i]
            parts[i] = np.zeros_like(parts[i])
            changed = True
            break
    return [p for p in parts if p.any()]


def source_dev(pid):
    """读源省份的三项 dev：data/dev_targets.json（重分配结果）优先，再 mod，再原版。"""
    targets = os.path.join(HERE, "data", "dev_targets.json")
    if os.path.exists(targets):
        try:
            data = json.load(open(targets, encoding="utf-8"))
            if str(pid) in data:
                return [int(x) for x in data[str(pid)]]
        except Exception:
            pass
    mod_dir = os.path.join(MOD, "history", "provinces")
    for d in (mod_dir, SRC_PROV):
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            if not (f.startswith("%d " % pid) or f.startswith("%d -" % pid)):
                continue
            text = open(os.path.join(d, f), encoding="utf-8-sig").read()
            out = []
            for key in ("base_tax", "base_production", "base_manpower"):
                m = re.search(r"(?m)^%s\s*=\s*(\d+)" % key, text)
                out.append(int(m.group(1)) if m else 1)
            return out
    return [1, 1, 1]


def distribute_dev(dev, shares):
    """把三项 dev 按份额拆成整数，最大余数法，保证每项 >= 1。"""
    total_share = sum(shares)
    shares = [s / total_share for s in shares]
    n = len(shares)
    out = [[1, 1, 1] for _ in range(n)]
    for j in range(3):
        rest = max(0, dev[j] - n)
        raw = [rest * s for s in shares]
        got = [int(x) for x in raw]
        left = rest - sum(got)
        order = sorted(range(n), key=lambda i: raw[i] - got[i], reverse=True)
        for i in order[:left]:
            got[i] += 1
        for i in range(n):
            out[i][j] = 1 + got[i]
    return out


def part_centroid(mask):
    ys, xs = np.nonzero(mask)
    return float(xs.mean()), float(ys.mean())


def pick_rgb(used, rng):
    while True:
        rgb = (int(rng.integers(1, 255)), int(rng.integers(1, 255)), int(rng.integers(1, 255)))
        if rgb not in used:
            used.add(rgb)
            return rgb


# --------------------------------------------------------------------------
# 写文件
# --------------------------------------------------------------------------
def ensure_dir(p):
    os.makedirs(p, exist_ok=True)


def _insert_ids(body, ids, indent="\t"):
    """在块体末尾插入一行 id，保留闭合括号原有的缩进。

    直接 body.rstrip() 会把 `}` 前面的缩进一起吃掉，插完变成顶格的 `}`，
    文件能读但格式会乱（2026-11-10 对 diff 时发现）。
    """
    m = re.search(r"\n([ \t]*)$", body)
    close_indent = m.group(1) if m else ""
    return (body.rstrip() + "\n" + indent + " ".join(str(i) for i in ids)
            + "\n" + close_indent)


def append_ids_to_block(text, block_name, new_ids):
    """在 area/climate/continent 的指定块里追加 id。"""
    for name, a, b in block_spans(text):
        if name != block_name:
            continue
        return text[:a] + _insert_ids(text[a:b], new_ids) + text[b:]
    raise KeyError("找不到块 %s" % block_name)


def parse_area(text):
    """area.txt → {块名: [省份 id]}。

    body 里有原版的行内注释（`yun_gui_area = { #5 (Yun-Gui Hinterland)`），
    `#5` 是「本区 5 省」的标注，必须去掉否则会被当成省份 id 5（Värmland）。
    """
    out = {}
    for name, a, b in block_spans(text):
        body = re.sub(r"#.*", "", text[a:b])
        out[name] = [int(x) for x in re.findall(r"\b(\d{1,4})\b", body)]
    return out


def rewrite_area_block(text, name, ids):
    """整块重写一个 area 的成员，保留块名后的行内注释并更新其中的省数。

    切省会同时发生三件事：源省留在原 area、部分新省留在原 area、
    部分新省搬去新 area。只「追加」表达不了搬走，所以整块重写。
    """
    for n, a, b in block_spans(text):
        if n != name:
            continue
        body = text[a:b]
        m = re.match(r"([ \t]*#[^\n]*)", body)
        head = m.group(1) if m else ""
        head = re.sub(r"#\s*\d+", "#%d" % len(ids), head, count=1)
        close = re.search(r"\n([ \t]*)$", body)
        indent = close.group(1) if close else ""
        new = head + "\n\t" + " ".join(str(i) for i in ids) + "\n" + indent
        return text[:a] + new + text[b:]
    raise KeyError("找不到 area %s" % name)


def append_names_to_block(text, block_name, names):
    """往 region.txt 的块里追加 area 名（不是数字，单独一个函数）。"""
    for name, a, b in block_spans(text):
        if name != block_name:
            continue
        return text[:a] + _insert_ids(text[a:b], names) + text[b:]
    raise KeyError("找不到 region %s" % block_name)


def main():
    argv = sys.argv[1:]
    dry = "--dry-run" in argv
    preview = None
    only = None
    for i, a in enumerate(argv):
        if a == "--preview":
            preview = argv[i + 1]
        if a == "--only":
            only = set(int(x) for x in argv[i + 1].split(","))

    plan = json.load(open(PLAN, encoding="utf-8"))
    # --harmonics N 临时覆盖扰动尺度数，用来对比试算（不写进 plan）
    if "--harmonics" in argv:
        plan["harmonics"] = int(argv[argv.index("--harmonics") + 1])
    # 每个源省必须恰好有一个 keep 块：源省 id 靠它保留像素。
    # 全切走会让 definition.csv 里那个 id 变成没有像素的死省。
    for entry in plan["splits"]:
        keeps = [q for q in entry["parts"] if q.get("keep")]
        if len(keeps) != 1:
            raise SystemExit("源省 %s 必须恰好有一个 keep 块，现在 %d 个"
                             % (entry["source"], len(keeps)))
    by_id, by_rgb = read_definition()

    img = Image.open(os.path.join(SRC_MAP, "provinces.bmp")).convert("RGB")
    arr = np.array(img)
    used_rgb = set(by_rgb.keys())
    rng = np.random.default_rng(20261109)

    next_id = int(plan.get("id_start", 4942))
    new_rows = []          # (id, rgb, name_en)
    new_parts = []         # dict: id, source, mask, area, share, name_zh, name_en
    src_keep = []          # 保留下来的源省份（改 dev/名字，不新增 id）
    part_area = {}         # 省份 id -> 它最终属于哪个 area（含 keep 的源省）
    # 不切但需要换 area 的省（拆分 area 时用，例如温州不切但要归到浙南）
    for _pid, _area in (plan.get("area_moves") or {}).items():
        part_area[int(_pid)] = _area

    for entry in plan["splits"]:
        src = int(entry["source"])
        if only and src not in only:
            continue
        rgb, name = by_id[src]
        mask = (arr[:, :, 0] == rgb[0]) & (arr[:, :, 1] == rgb[1]) & (arr[:, :, 2] == rgb[2])
        if not mask.any():
            print("跳过 %d：地图上找不到色块" % src)
            continue

        parts_spec = entry["parts"]
        k = len(parts_spec)
        shares = [float(parts_spec[i].get("share", 1.0)) for i in range(k)]
        # mode = "terrain" 走「按地形分区」：界线沿山脚、沿河，而不是沿切线。
        # 不写这一项就仍是原来的切分，行为与之前逐像素相同。
        if entry.get("mode") == "terrain":
            # 用「源省 id」派生的独立种子，不用主随机流：
            # 地形分区内部要做参考分段 + 噪声，消耗的随机数随块数/形状变化，
            # 挂在主随机流上会让前后条目互相牵连。按 id 派生则每条可单独复现。
            trng = np.random.default_rng(20260901 + src)
            pieces = split_terrain(mask, k, trng, axis=entry.get("axis"),
                                   cuts_at=entry.get("cuts"), seeds=entry.get("seeds"),
                                   weights=shares,
                                   elev_w=float(entry.get("elev_w", 6.0)),
                                   river_w=float(entry.get("river_w", 1.6)),
                                   min_pixels=int(plan.get("min_pixels", 90)))
        else:
            # wobble 可逐条覆盖：窄省切多块时，默认 6 px 的摆动会让边界越过省界，
            # 连通性修复把两块并回一块，结果少切出一块（2164 南宁、683 南昌都撞过）。
            # 设小或设 0 就退化成直切线。默认值仍是 6.0，不影响没写这一项的条目。
            pieces = split_mask(mask, k, rng, wobble=float(entry.get("wobble", 6.0)),
                                axis=entry.get("axis"), cuts_at=entry.get("cuts"),
                                min_pixels=int(plan.get("min_pixels", 90)),
                                harmonics=int(entry.get("harmonics", plan.get("harmonics", 1))))
        pieces = rebalance_parts(pieces, int(plan.get("min_pixels", 90)))
        if len(pieces) != k:
            print("警告：%d 只切出 %d 块（要求 %d），按实际块数继续" % (src, len(pieces), k))
        # 不重排：split_mask 已按切分轴（西→东 或 北→南）给出顺序，
        # plan 里 names 的顺序必须与之一致。

        src_dev = source_dev(src)
        if len(pieces) != k:      # 少切出块时截断/补齐份额，别让 dev 分配错位
            shares = [shares[i] if i < len(shares) else shares[-1] for i in range(len(pieces))]
        devs = distribute_dev(src_dev, shares)

        for idx, pmask in enumerate(pieces):
            spec = parts_spec[idx] if idx < len(parts_spec) else parts_spec[-1]
            if spec.get("keep"):
                # 这一块仍属源省份，不改色、不分配新 id，只改它的 dev 与名字
                src_keep.append({"source": src, "name_zh": spec["name_zh"],
                                 "tax": devs[idx][0], "prod": devs[idx][1], "man": devs[idx][2]})
                part_area[src] = spec.get("area") or entry["area"]
                continue
            pid = next_id
            next_id += 1
            nrgb = pick_rgb(used_rgb, rng)
            arr[pmask] = np.array(nrgb, dtype=np.uint8)
            new_rows.append((pid, nrgb, spec["name_en"]))
            new_parts.append({
                "id": pid, "source": src, "mask": pmask,
                "area": spec.get("area") or entry["area"],
                "share": float(spec.get("share", 1.0)),
                "name_zh": spec["name_zh"], "name_en": spec["name_en"],
                "tax": devs[idx][0], "prod": devs[idx][1], "man": devs[idx][2],
                "terrain": spec.get("terrain"),
                "climate": spec.get("climate"),
            })
            part_area[pid] = spec.get("area") or entry["area"]

    if not new_parts:
        raise SystemExit("没有切出任何省份，检查 --only 与 plan")

    print("新省 %d 个，id %d–%d" % (len(new_parts), new_parts[0]["id"], new_parts[-1]["id"]))
    for p in new_parts:
        print("  %4d ← %d  %s  %d px  (%.0f,%.0f)"
              % (p["id"], p["source"], p["name_zh"], p["mask"].sum(), *part_centroid(p["mask"])))

    if preview:
        # 按本轮切出的块自动裁剪，不再写死某一块区域（上一版写死云贵范围，
        # 换到四川就什么都看不到）。新块画洋红描边，否则整张图本来就是一省一色，
        # 分不出哪块是这轮切出来的。
        allmask = np.zeros(arr.shape[:2], dtype=bool)
        edge = np.zeros(arr.shape[:2], dtype=bool)
        for p in new_parts:
            m = p["mask"]
            allmask |= m
            edge |= m & ~ndimage.binary_erosion(m, iterations=1)
        ys, xs = np.nonzero(allmask)
        pad = 10
        y0, y1 = max(0, ys.min() - pad), min(arr.shape[0], ys.max() + pad)
        x0, x1 = max(0, xs.min() - pad), min(arr.shape[1], xs.max() + pad)
        crop = arr[y0:y1, x0:x1].copy()
        crop[edge[y0:y1, x0:x1]] = np.array([255, 0, 255], dtype=np.uint8)
        scale = 4 if max(crop.shape[:2]) < 220 else 3
        Image.fromarray(crop).resize((crop.shape[1] * scale, crop.shape[0] * scale),
                                     Image.NEAREST).save(preview)
        print("预览已写入 %s（x %d-%d y %d-%d，放大 %dx）" % (preview, x0, x1, y0, y1, scale))

    if dry:
        return

    # ---- 地图 ----
    ensure_dir(os.path.join(MOD, "map"))
    out_bmp = os.path.join(MOD, "map", "provinces.bmp")
    Image.fromarray(arr).save(out_bmp, "BMP")
    print("写入", out_bmp)

    # definition.csv：原版整份 + 新行
    src_def = open(os.path.join(SRC_MAP, "definition.csv"), encoding="latin-1").read()
    if not src_def.endswith("\n"):
        src_def += "\n"
    for pid, rgb, nm in new_rows:
        src_def += "%d;%d;%d;%d;%s;x\n" % (pid, rgb[0], rgb[1], rgb[2], nm)
    with open(os.path.join(MOD, "map", "definition.csv"), "w", encoding="latin-1", newline="\n") as f:
        f.write(src_def)

    # default.map：max_provinces
    dmap = open(os.path.join(SRC_MAP, "default.map"), encoding="utf-8-sig").read()
    dmap = re.sub(r"max_provinces\s*=\s*\d+", "max_provinces = %d" % (next_id), dmap)
    with open(os.path.join(MOD, "map", "default.map"), "w", encoding="utf-8", newline="\n") as f:
        f.write(dmap)

    # area.txt：按 plan 重建成员。
    # 切省会同时出现「留在原 area」「新省进原 area」「新省进新 area」「源省搬到新 area」，
    # 只追加表达不了「搬走」，所以整块重写。
    orig_areas = parse_area(open(os.path.join(SRC_MAP, "area.txt"), encoding="utf-8-sig").read())
    final = {k: list(v) for k, v in orig_areas.items()}
    id_start_v = int(plan.get("id_start", 4942))
    # 先放新省（追加到目标 area 末尾），再处理需要搬家的源省，
    # 这样留在原地的源省保持原顺序，diff 里只看到新增的 id。
    for pid, area in part_area.items():
        if pid >= id_start_v:
            final.setdefault(area, []).append(pid)
    for pid, area in part_area.items():
        if pid >= id_start_v:
            continue
        if pid in final.get(area, []):
            continue                      # 本来就在这个 area，不动
        for ids in final.values():
            if pid in ids:
                ids.remove(pid)
        final.setdefault(area, []).append(pid)
    # 省数过大的 area 必须拆，否则 state 会跟着变形（原版陆地 area 上限 6–7 省）
    area_text = open(os.path.join(SRC_MAP, "area.txt"), encoding="utf-8-sig").read()
    new_areas = [a for a in final if a not in orig_areas]
    for area, ids in final.items():
        if area in orig_areas:
            # 只重写真正变了的块。全部重写会让 area.txt 产生上千行无意义 diff
            # （每行塞几个 id 的排版会被统一掉）。
            if ids == orig_areas[area]:
                continue
            area_text = rewrite_area_block(area_text, area, ids)
        else:
            area_text = area_text.rstrip() + "\n\n%s = { #%d\n\t%s\n}\n" % (
                area, len(ids), " ".join(str(i) for i in ids))
    with open(os.path.join(MOD, "map", "area.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(area_text)

    # region.txt：新建的 area 要挂进 region（plan 的 new_area_region 指定）
    if new_areas:
        mapping = plan.get("new_area_region", {})
        reg = open(os.path.join(SRC_MAP, "region.txt"), encoding="utf-8-sig").read()
        for area in new_areas:
            region = mapping.get(area)
            if not region:
                print("警告：新 area %s 没写 new_area_region，跳过挂 region" % area)
                continue
            reg = append_names_to_block(reg, region, [area])
        with open(os.path.join(MOD, "map", "region.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write(reg)

    # positions.txt：给每个新省写一个块，取质心
    pos = open(os.path.join(SRC_MAP, "positions.txt"), encoding="utf-8-sig", errors="ignore").read()

    def src_arrays(pid):
        m = re.search(r"(?m)^%d\s*=\s*\{" % pid, pos)
        if not m:
            return None, None
        seg = pos[m.end():m.end() + 600]
        rot = re.search(r"rotation\s*=\s*\{([^}]*)\}", seg)
        hgt = re.search(r"height\s*=\s*\{([^}]*)\}", seg)
        return (rot.group(1) if rot else None), (hgt.group(1) if hgt else None)

    for p in new_parts:
        cx, cy = part_centroid(p["mask"])
        vals = " ".join("%.1f %.1f" % (cx, cy) for _ in range(7))
        rot, hgt = src_arrays(p["source"])
        if not rot:
            rot = " ".join("%.3f" % 0.0 for _ in range(7))
        if not hgt:
            hgt = " ".join("%.3f" % 0.0 for _ in range(7))
        pos += "\n#%s\n%d={\n\tposition={ %s }\n\trotation={ %s }\n\theight={ %s }\n}\n" % (
            p["name_en"], p["id"], vals, rot.strip(), hgt.strip())
    with open(os.path.join(MOD, "map", "positions.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(pos)

    # climate / continent：继承源省份所在块
    for fname, key in [("climate.txt", "climate"), ("continent.txt", "continent")]:
        text = open(os.path.join(SRC_MAP, fname), encoding="utf-8-sig").read()
        by_block = {}
        for p in new_parts:
            if p.get(key):
                by_block.setdefault(p[key], []).append(p["id"])
        if not by_block:
            for p in new_parts:
                src_block = surrounding_ids(p["source"]).get(key)
                if src_block:
                    by_block.setdefault(src_block, []).append(p["id"])
        for blk, ids in by_block.items():
            try:
                text = append_ids_to_block(text, blk, ids)
            except KeyError:
                print("警告：%s 找不到块 %s" % (fname, blk))
        with open(os.path.join(MOD, "map", fname), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)

    # terrain：省份写在 categories 内每个地形项的 terrain_override 里，必须单独走
    ttext = open(os.path.join(SRC_MAP, "terrain.txt"), encoding="utf-8-sig").read()
    tmap = terrain_assignments(ttext)
    tby = {}
    for p in new_parts:
        tname = p.get("terrain") or tmap.get(p["source"])
        if tname:
            tby.setdefault(tname, []).append(p["id"])
        else:
            print("警告：源省 %d 在 terrain.txt 里查不到地形" % p["source"])
    for blk, ids in tby.items():
        try:
            ttext = append_terrain_ids(ttext, blk, ids)
            print("  terrain %-12s +%d 省" % (blk, len(ids)))
        except KeyError as e:
            print("警告：terrain.txt %s" % e)
    with open(os.path.join(MOD, "map", "terrain.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(ttext)

    # ---- 历史与本地化 ----
    cleanup_stale(int(plan.get("id_start", 4942)), new_parts)
    write_history(new_parts)
    write_source_dev(src_keep)
    write_loc(new_parts, src_keep, int(plan.get('id_start', 4942)))
    print("省界弧度：满幅 %d 条、降幅 %d 条、直线 %d 条"
          % (WOB_STATS["full"], WOB_STATS["reduced"], WOB_STATS["straight"]))
    print("完成")


def write_history(new_parts):
    ensure_dir(os.path.join(MOD, "history", "provinces"))
    for p in new_parts:
        src_file = None
        for f in os.listdir(SRC_PROV):
            if f.startswith("%d " % p["source"]) or f.startswith("%d -" % p["source"]):
                src_file = os.path.join(SRC_PROV, f)
                break
        if not src_file:
            print("警告：找不到源省文件", p["source"])
            continue
        text = open(src_file, encoding="utf-8-sig").read()
        for key, val in (("base_tax", p["tax"]), ("base_production", p["prod"]),
                         ("base_manpower", p["man"])):
            text = re.sub(r"(?m)^%s\s*=\s*\d+" % key, "%s = %d" % (key, val), text, count=1)
        # 贸易中心、要塞这类「唯一性」字段只留在源省，不复制给新省
        text = re.sub(r"(?m)^center_of_trade\s*=.*\n", "", text)
        text = re.sub(r"(?m)^fort_\w+\s*=.*\n", "", text)
        text = re.sub(r"(?m)^add_fort\s*=.*\n", "", text)
        name = p["name_en"].replace(" ", "_")
        if re.search(r"(?m)^capital\s*=", text):
            text = re.sub(r'(?m)^capital\s*=.*$', 'capital = "%s"' % p["name_en"], text, count=1)
        dst = os.path.join(MOD, "history", "provinces", "%d - %s.txt" % (p["id"], name))
        with open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


def cleanup_stale(id_start, new_parts):
    """删掉上一轮生成、但这一轮已经不再需要的省历史文件。

    只删「本轮没有这个 id」或「id 相同但名字变了」的文件，不再整段清空。
    整段清空的写法每轮要删一百多个文件，2026-11-10 连撞两次沙箱的批量删除保护
    （一次删除跨过 50 个即被拦下，进程直接退出），结果留下「删了一半、还没写回」的残局。
    换成按名单删之后，每轮通常只删几个。
    """
    mod_dir = os.path.join(MOD, "history", "provinces")
    if not os.path.isdir(mod_dir):
        return
    expected = {p["id"]: "%d - %s.txt" % (p["id"], p["name_en"].replace(" ", "_"))
                for p in new_parts}
    for f in os.listdir(mod_dir):
        m = re.match(r"(\d+)", f)
        if not m:
            continue
        pid = int(m.group(1))
        if pid < id_start:
            continue
        if expected.get(pid) != f:
            os.remove(os.path.join(mod_dir, f))


def write_source_dev(src_keep):
    """把保留下来的源省份 dev 改成它应得的份额。"""
    mod_dir = os.path.join(MOD, "history", "provinces")
    ensure_dir(mod_dir)
    for item in src_keep:
        fname = None
        for f in os.listdir(mod_dir):
            if f.startswith("%d " % item["source"]) or f.startswith("%d -" % item["source"]):
                fname = f
                break
        if not fname:
            print("警告：源省 %d 在 mod 里没有历史文件，跳过 dev 改写" % item["source"])
            continue
        path = os.path.join(mod_dir, fname)
        text = open(path, encoding="utf-8-sig").read()
        for key, val in (("base_tax", item["tax"]), ("base_production", item["prod"]),
                         ("base_manpower", item["man"])):
            text = re.sub(r"(?m)^%s\s*=\s*\d+" % key, "%s = %d" % (key, val), text, count=1)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("  源省 %d dev → %d/%d/%d" % (item["source"], item["tax"], item["prod"], item["man"]))


def write_loc(new_parts, src_keep=None, id_start_global=4942):
    import importlib.util
    spec = importlib.util.spec_from_file_location("eu4loc", os.path.join(HERE, "tools", "eu4_loc.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)

    ensure_dir(os.path.join(MOD, "localisation", "replace"))
    path = os.path.join(MOD, "localisation", "replace", "zzzz_lixue_provinces_l_english.yml")
    if os.path.exists(path):
        text = m.decode_text(m.read_text(path))
    else:
        text = "l_english:\n"
    keep_ids = set(item["source"] for item in (src_keep or []))
    have = set()
    kept = []
    for line in text.split("\n"):
        st = line.strip()
        pm = re.match(r"PROV(\d+):", st)
        if pm and (int(pm.group(1)) >= int(id_start_global) or int(pm.group(1)) in keep_ids):
            continue                      # 上一轮生成的 / 源省改名，删掉重写
        kept.append(line)
        if ":0 \"" in line:
            have.add(st.split(":")[0])
    text = "\n".join(kept)
    lines = []
    for p in new_parts:
        key = "PROV%d" % p["id"]
        if key in have:
            continue
        lines.append(' %s:0 "%s"' % (key, p["name_zh"]))
    for item in (src_keep or []):
        key = "PROV%d" % item["source"]
        lines = [l for l in lines if not l.strip().startswith(key + ":")]
        lines.append(' %s:0 "%s"' % (key, item["name_zh"]))
    if lines:
        header = "" if "# 新省份" in text else "\n # 新省份（tools/gen_province_map.py 生成）\n"
        text = text.rstrip("\n") + "\n" + header + "\n".join(lines) + "\n"
    m.write_encoded(path, text)


if __name__ == "__main__":
    main()
