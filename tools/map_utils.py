#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""地图文本解析工具（从已停用的 gen_province_map.py 抽出）。

只含 rebuild_han.py / split_luchuan.py 仍需要的纯文本解析函数；
切分逻辑（split_terrain/main/province_plan）已随切分方案删除。
"""
import os
import re
import numpy as np
from scipy import ndimage
from scipy.interpolate import PchipInterpolator

EU4 = r"C://Program Files (x86)//Steam//steamapps//common//Europa Universalis IV"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.environ.get("LIXUE_MOD_DIR") or os.path.join(HERE, "mod")
SRC_MAP = os.path.join(EU4, "map")
WOB_STATS = {"full": 0, "straight": 0, "reduced": 0}  # 切线扰动统计（split_mask 用）

def ensure_dir(p):
    os.makedirs(p, exist_ok=True)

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

def pick_rgb(used, rng):
    while True:
        rgb = (int(rng.integers(1, 255)), int(rng.integers(1, 255)), int(rng.integers(1, 255)))
        if rgb not in used:
            used.add(rgb)
            return rgb

def append_ids_to_block(text, block_name, new_ids):
    """在 area/climate/continent 的指定块里追加 id。"""
    for name, a, b in block_spans(text):
        if name != block_name:
            continue
        return text[:a] + _insert_ids(text[a:b], new_ids) + text[b:]
    raise KeyError("找不到块 %s" % block_name)

def _insert_ids(body, ids, indent="\t"):
    """在块体末尾插入一行 id，保留闭合括号原有的缩进。

    直接 body.rstrip() 会把 `}` 前面的缩进一起吃掉，插完变成顶格的 `}`，
    文件能读但格式会乱（2026-11-10 对 diff 时发现）。
    """
    m = re.search(r"\n([ \t]*)$", body)
    close_indent = m.group(1) if m else ""
    return (body.rstrip() + "\n" + indent + " ".join(str(i) for i in ids)
            + "\n" + close_indent)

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

# ---------- 西南麓川切分所需（split_luchuan.py 调用）----------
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

