#!/usr/bin/env python3
"""EU4 存档查询工具：读明文存档（.eu4），按需查国家 / 省份 / 州 / 任意字段。

设计原则（照 pdx.tools 的分层思路，但只做我们要的部分）：
  1. 先定位块，再解析块 —— 不把 35 MB 的 gamestate 整个建成树；
  2. 解析器处理 Clausewitz 的真实写法：`key=value` 无空格、`key={...}`、
     重复键（core="MNG" 多条）、负数键（省份是 `-1816={...}`）、引号、注释；
  3. 查询结果直接打印，不写死某个 mod 的字段。

用法：
    python tools/save_query.py <存档> --meta
    python tools/save_query.py <存档> --country MNG
    python tools/save_query.py <存档> --owned MNG
    python tools/save_query.py <存档> --states MNG
    python tools/save_query.py <存档> --coverage MNG     州内省 / 领地省拆分
    python tools/save_query.py <存档> --prov 5051
    python tools/save_query.py <存档> --get countries.MNG.treasury
    python tools/save_query.py <存档> --list-countries 20

  不给存档路径时，默认取存档目录里最新的 .eu4。

说明：
  - 只支持非 ironman 的明文存档（zip 里是 meta + gamestate 文本）。
    ironman 是二进制编码，需要 Paradox 不公开的 token 表，本工具不做。
  - `--get` 会全量解析 gamestate，慢（几十秒）；其余参数只解析相关块。
"""
import io
import os
import re
import sys
import zipfile

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SAVE_DIR = os.path.join(os.path.expanduser("~"), "Documents", "Paradox Interactive",
                        "Europa Universalis IV", "save games")


def find_latest():
    """存档目录里最新的 .eu4；没有就返回 None。"""
    if not os.path.isdir(SAVE_DIR):
        return None
    cands = [os.path.join(SAVE_DIR, f) for f in os.listdir(SAVE_DIR)
             if f.lower().endswith(".eu4")]
    return max(cands, key=os.path.getmtime) if cands else None


def area_members():
    """mod/map/area.txt → {area: [省 id]}。没有这个文件就返回空（州覆盖统计会跳过）。"""
    path = os.path.join(ROOT, "mod", "map", "area.txt")
    if not os.path.exists(path):
        return {}
    text = open(path, encoding="utf-8-sig", errors="ignore").read()
    out = {}
    for m in re.finditer(r"(?m)^([a-z_0-9]+)\s*=\s*\{([^}]*)\}", text):
        out[m.group(1)] = [int(x) for x in re.findall(r"\d+", m.group(2))]
    return out


# ---------------------------------------------------------------- 读存档

def read_save(path):
    """返回 (meta_text, gamestate_text)。支持 zip 明文存档与裸文本。"""
    with open(path, "rb") as f:
        head = f.read(2)
        f.seek(0)
        data = f.read()
    if head == b"PK":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names = {n.lower(): n for n in z.namelist()}
            meta = z.read(names["meta"]).decode("latin-1") if "meta" in names else ""
            gs_name = names.get("gamestate")
            if not gs_name:
                raise SystemExit("存档里没有 gamestate，可能是 ironman 二进制存档（本工具不支持）")
            # gamestate 用 latin-1 读：里面的字符串是 EU4 私有编码（单字节），
            # 用 utf-8 读会把高位字节变成 U+FFFD，之后再也还原不出来。
            gs = z.read(gs_name).decode("latin-1")
    else:
        text = data.decode("latin-1")
        if text.lstrip().startswith("EU4txt") is False and "gamestate" in text[:200]:
            raise SystemExit("这看起来不是明文存档")
        meta, gs = "", text
    return meta, gs


# ---------------------------------------------------------------- 解析

TOP_KEY = re.compile(r"(?m)^([A-Za-z_][A-Za-z_0-9]*)=?\{")
TOP_PROV = re.compile(r"(?m)^-(\d+)=\{")
TOKEN = re.compile(r'"[^"]*"|\{|\}|=|[^\s{}=]+')


def match_brace(text, i):
    """text[i] 必须是 '{'，返回匹配的 '}' 下标。跳过引号内容。"""
    depth = 0
    inq = False
    j = i
    n = len(text)
    while j < n:
        ch = text[j]
        if ch == '"':
            inq = not inq
        elif not inq:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return j
        j += 1
    raise ValueError("括号不配平")


def block_of(text, start):
    """start 指向 key 的起始位置，返回 (body_start, body_end)。"""
    i = text.index("{", start)
    j = match_brace(text, i)
    return i + 1, j


def parse_pairs(text):
    """把一段 Clausewitz 文本解析成 [(key, value)]，value 为 str 或 list。"""
    toks = TOKEN.findall(text)
    n = len(toks)

    def parse(i):
        out = []
        while i < n:
            t = toks[i]
            if t == "}":
                return out, i + 1
            if t == "{":
                # 匿名块：`granted_privileges={ { name date } }` 这种。
                # 必须递归吃掉它，否则里面的 `}` 会让当前层提前返回。
                v, i = parse(i + 1)
                out.append((None, v))
                continue
            if i + 1 < n and toks[i + 1] == "{":
                # `key{ ... }`（省略等号），存档里的 map_area_data 就是这样
                v, i = parse(i + 2)
                out.append((t, v))
                continue
            if i + 1 < n and toks[i + 1] == "=":
                k = t
                if i + 2 < n and toks[i + 2] == "{":
                    v, i = parse(i + 3)
                    out.append((k, v))
                else:
                    out.append((k, toks[i + 2] if i + 2 < n else ""))
                    i += 3
            else:
                out.append((t, None))
                i += 1
        return out, i

    return parse(0)[0]


def unquote(v):
    if isinstance(v, str) and len(v) >= 2 and v[0] == '"' and v[-1] == '"':
        return v[1:-1]
    return v


def get1(pairs, key, default=None):
    """取第一个同名键（存档里很多键重复出现）。"""
    for k, v in pairs:
        if k == key:
            return v
    return default


def getall(pairs, key):
    return [v for k, v in pairs if k == key]


def top_blocks(text):
    """列出顶层块：[(key, body_start, body_end)]，省份用 '-<id>' 作为 key。"""
    out = []
    for m in TOP_KEY.finditer(text):
        s, e = block_of(text, m.start())
        out.append((m.group(1), s, e))
    for m in TOP_PROV.finditer(text):
        s, e = block_of(text, m.start())
        out.append(("-" + m.group(1), s, e))
    return out


def find_top(text, name):
    m = re.search(r"(?m)^%s=?\{" % re.escape(name), text)
    if not m:
        return None
    return block_of(text, m.start())


# ---------------------------------------------------------------- 查询

def q_meta(meta_text):
    pairs = parse_pairs(meta_text)
    fields = ["savegame_version", "savegame_versions", "date", "player",
              "multi_player", "not_observer", "dlc_enabled", "mods_enabled_names"]
    for f in fields:
        v = get1(pairs, f)
        if isinstance(v, list):
            if f == "mods_enabled_names":
                mods = []
                for k, val in v:
                    if k is None and isinstance(val, list):
                        mods.append(dict((x, unquote(y)) for x, y in val))
                print("%-12s: %d 个" % ("mods", len(mods)))
                for mm in mods:
                    print("   %-40s %s" % (mm.get("name", "?"), mm.get("filename", "")))
            elif f == "dlc_enabled":
                items = [unquote(k) for k, _ in v if isinstance(k, str)]
                print("%-12s: %d 个（%s）" % ("dlc", len(items), "、".join(items[:6]) + ("…" if len(items) > 6 else "")))
            elif f == "savegame_versions":
                print("%-12s: %s" % ("版本", ", ".join(unquote(k) for k, _ in v if isinstance(k, str))))
            elif f == "savegame_version":
                print("%-12s: %s" % (f, dict((x, unquote(y)) for x, y in v if not isinstance(y, list))))
            else:
                print("%-12s: %s" % (f, v))
        elif v is not None:
            print("%-12s: %s" % (f, unquote(v)))


def find_country_block(gs, tag):
    loc = find_top(gs, "countries")
    if not loc:
        raise SystemExit("存档里没有 countries 块")
    s, e = loc
    body = gs[s:e]
    # countries 块里国家是固定的一级缩进（一个 tab）：`\tMNG={`
    # 不能只按 "MNG={" 找，别的块里也有同样的字符串（attitude、opinion 之类）。
    m = re.search(r"(?m)^\t%s=\{" % re.escape(tag), body)
    if not m:
        raise SystemExit("没有这个国家：%s" % tag)
    a = body.index("{", m.start())
    b = match_brace(body, a)
    return parse_pairs(body[a + 1:b])


def q_country(gs, tag):
    pairs = find_country_block(gs, tag)
    keys = ["treasury", "manpower", "max_manpower", "sailors", "capital", "religion",
            "primary_culture", "technology", "government", "government_rank",
            "num_of_cities", "num_of_provinces", "mercantilism", "prestige",
            "stability", "legitimacy", "imperial_mandate", "army_size", "navy_size",
            "development", "raw_development", "inflation", "num_of_loans"]
    print("国家 %s" % tag)
    for k in keys:
        v = get1(pairs, k)
        if v is None:
            continue
        if isinstance(v, list):
            d = dict((x, unquote(y)) for x, y in v if not isinstance(y, list))
            if d:
                print("  %-18s %s" % (k, d))
        else:
            print("  %-18s %s" % (k, unquote(v)))

    # 修正列表（modifier 是 [name, {…}] 或 {name=…}）
    mods = getall(pairs, "modifier")
    if mods:
        print("  当前修正：")
        for mm in mods:
            if isinstance(mm, list):
                d = dict((x, unquote(y)) for x, y in mm if not isinstance(y, list))
                if "name" in d:
                    print("     %-34s 剩余 %s 天" % (d.get("name"), d.get("duration", "?")))
            elif isinstance(mm, str):
                print("     %s" % unquote(mm))


def iter_provinces(gs):
    """逐个省份块：yield (id, body)"""
    for m in TOP_PROV.finditer(gs):
        s, e = block_of(gs, m.start())
        yield int(m.group(1)), gs[s:e]


LOC_PROV = os.path.join(HERE, "..", "_local", "zzzz_lixue_provinces_l_english.yml")


def local_prov_name(pid):
    """从 mod 的 _local 明文源里查省份中文名；查不到返回 None。"""
    if not os.path.exists(LOC_PROV):
        return None
    pat = re.compile(r'(?m)^\s*PROV%d:0\s*"([^"]*)"' % pid)
    with open(LOC_PROV, encoding="utf-8-sig", errors="replace") as f:
        m = pat.search(f.read())
    return m.group(1) if m else None


def prov_fields(body):
    pairs = parse_pairs(body)
    d = {}
    for k in ("owner", "controller", "religion", "culture", "capital", "trade"):
        v = get1(pairs, k)
        if v is not None:
            d[k] = unquote(v)
    for k in ("base_tax", "base_production", "base_manpower"):
        v = get1(pairs, k)
        if v is not None:
            try:
                d[k] = int(float(v.strip('"')))
            except ValueError:
                d[k] = v
    for k in ("trade_goods", "colonysize", "nationalism", "local_autonomy", "devastation"):
        v = get1(pairs, k)
        if v is not None:
            d[k] = unquote(v) if isinstance(v, str) else v
    cores = get1(pairs, "cores")
    d["cores"] = [k for k, _ in cores] if isinstance(cores, list) else []
    bld = get1(pairs, "buildings")
    d["buildings"] = [k for k, _ in bld] if isinstance(bld, list) else []
    return d


def q_owned(gs, tag):
    total = 0
    by_dev = {"tax": 0, "production": 0, "manpower": 0}
    ids = []
    for pid, body in iter_provinces(gs):
        m = re.search(r'(?m)^\s*owner="([A-Z0-9]{3})"', body)
        if not m or m.group(1) != tag:
            continue
        total += 1
        ids.append(pid)
        for k in ("base_tax", "base_production", "base_manpower"):
            mm = re.search(r"(?m)^\s*%s=([\d.]+)" % k, body)
            if mm:
                by_dev[{"base_tax": "tax", "base_production": "production",
                        "base_manpower": "manpower"}[k]] += int(float(mm.group(1)))
    print("%s 拥有 %d 个省份" % (tag, total))
    print("  发展度合计：税 %d / 产 %d / 兵 %d = %d"
          % (by_dev["tax"], by_dev["production"], by_dev["manpower"], sum(by_dev.values())))
    if ids:
        print("  省份 id：%s%s" % (", ".join(map(str, sorted(ids)[:40])),
                                  " …" if len(ids) > 40 else ""))


def q_states(gs, tag):
    loc = find_top(gs, "map_area_data")
    if not loc:
        raise SystemExit("存档里没有 map_area_data（版本可能不同）")
    s, e = loc
    body = gs[s:e]
    mine = []
    # map_area_data 里 area 块是行首无缩进，state/country_state 有缩进
    for m in re.finditer(r"(?m)^([a-z_0-9_]+)=\{", body):
        a = body.index("{", m.start())
        b = match_brace(body, a)
        blk = body[a + 1:b]
        cm = re.search(r'country_state=\{\s*\n?\s*country="([A-Z0-9]{3})"', blk)
        if not cm:
            cm = re.search(r'country="([A-Z0-9]{3})"', blk)
        if cm and cm.group(1) == tag:
            mine.append(m.group(1))
    print("%s 名下直属州（area）%d 个" % (tag, len(mine)))
    for name in mine[:60]:
        print("  " + name)
    if len(mine) > 60:
        print("  … 其余 %d 个" % (len(mine) - 60))


def q_prov(gs, pid):
    for i, body in iter_provinces(gs):
        if i == pid:
            d = prov_fields(body)
            print("省份 %d" % pid)
            zh = local_prov_name(pid)
            if zh:
                print("  %-16s %s" % ("本地化名", zh))
            for k, v in d.items():
                print("  %-16s %s" % (k, v))
            return
    raise SystemExit("存档里没有省份 %d" % pid)


def q_get(gs, path):
    """通用路径查询：game.countries.MNG.treasury"""
    parts = path.split(".")
    node = parse_pairs(gs)
    for p in parts:
        v = get1(node, p) if isinstance(node, list) else None
        if v is None:
            raise SystemExit("路径断了：%s 找不到 %s" % (path, p))
        node = v
    if isinstance(node, list):
        for k, v in node:
            print("%s = %s" % (k, v if not isinstance(v, list) else "<block %d 项>" % len(v)))
    else:
        print(unquote(node))


def q_list_countries(gs, limit):
    loc = find_top(gs, "countries")
    s, e = loc
    body = gs[s:e]
    rows = []
    for m in re.finditer(r"(?m)^\s*([A-Z0-9]{3})=\{", body):
        a = body.index("{", m.start())
        b = match_brace(body, a)
        blk = body[a + 1:b]
        dev = re.search(r"(?m)^\s*raw_development=([\d.]+)", blk)
        prov = re.search(r"(?m)^\s*num_of_cities=(\d+)", blk)
        rows.append((m.group(1), int(float(dev.group(1))) if dev else 0,
                     int(prov.group(1)) if prov else 0))
    rows.sort(key=lambda x: -x[1])
    print("%-6s %-8s %s" % ("tag", "dev", "城市数"))
    for r in rows[:limit]:
        print("%-6s %-8d %d" % r)


def q_coverage(gs, tag):
    """州覆盖统计：多少省在直属州里、多少是领地。

    判定：某 area 的 country_state.country == tag → 该 area 是 tag 的直属州；
    省在自己拥有的 area 里 = 州内省；其余 = 领地（EU4 里打下新地默认是领地）。
    """
    owned = {}
    for pid, body in iter_provinces(gs):
        m = re.search(r'(?m)^\s*owner="([A-Z0-9]{3})"', body)
        if m and m.group(1) == tag:
            owned[pid] = True
    mine_areas = set()
    loc = find_top(gs, "map_area_data")
    if loc:
        s, e = loc
        body = gs[s:e]
        for m in re.finditer(r"(?m)^([a-z_0-9_]+)=\{", body):
            a = body.index("{", m.start())
            b = match_brace(body, a)
            blk = body[a + 1:b]
            cm = re.search(r'country_state=\{\s*\n?\s*country="([A-Z0-9]{3})"', blk) \
                or re.search(r'country="([A-Z0-9]{3})"', blk)
            if cm and cm.group(1) == tag:
                mine_areas.add(m.group(1))
    members = area_members()
    in_state, outside = [], []
    for pid in owned:
        area = next((a for a, ids in members.items() if pid in ids), None)
        (in_state if area in mine_areas else outside).append(pid)
    total = len(owned)
    print("%s 拥有 %d 省：州内 %d，领地 %d；直属州 %d 个"
          % (tag, total, len(in_state), len(outside), len(mine_areas)))
    if not members:
        print("  （没有 mod/map/area.txt，州的省份归属算不出来，只报州数）")
        return
    if outside:
        print("  领地省份 id：%s%s"
              % (", ".join(map(str, sorted(outside)[:40])),
                 " …" if len(outside) > 40 else ""))


def main(argv):
    if not argv:
        path = find_latest()
        if not path:
            print(__doc__)
            return 1
        print("（未指定存档，用最新的：%s）\n" % os.path.abspath(path))
        argv = [path, "--meta"]
    path = argv[0]
    if not os.path.exists(path):
        raise SystemExit("找不到存档：%s" % path)
    meta, gs = read_save(path)

    def opt(name, default=None):
        if name in argv:
            i = argv.index(name)
            return argv[i + 1] if i + 1 < len(argv) else default
        return default

    if "--meta" in argv:
        q_meta(meta)
        return 0
    if "--country" in argv:
        q_country(gs, opt("--country"))
        return 0
    if "--owned" in argv:
        q_owned(gs, opt("--owned"))
        return 0
    if "--states" in argv:
        q_states(gs, opt("--states"))
        return 0
    if "--coverage" in argv:
        q_coverage(gs, opt("--coverage"))
        return 0
    if "--prov" in argv:
        q_prov(gs, int(opt("--prov")))
        return 0
    if "--get" in argv:
        q_get(gs, opt("--get"))
        return 0
    if "--list-countries" in argv:
        q_list_countries(gs, int(opt("--list-countries", "20")))
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
