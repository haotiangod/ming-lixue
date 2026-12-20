#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""口径校验（canon check）——把用户裁定过的设计口径变成可跑的 PASS/FAIL。

为什么要有这个
    用户每轮都要复述同一批口径（单教融合、不拆原版组、单教各有奖励……），
    而工具层只有 lint / build_module --check / check_scope，都不管业务口径。
    本脚本把这些口径固化成断言：一条命令跑完，AI 不必再靠记忆，用户不必再复述。
    口径的出处一律写进注释（docs/AUTHORITY.md 用户原话 / docs/DECISIONS.md 编号）。

为什么不做 canon.json
    试过「JSON 描述 + 脚本解释」两条真相源，结论是单文件更省：口径本身就是解析逻辑，
    拆成数据反而要维护两份（JSON 里一条、代码里一条），且改口径时要同步两处。
    口径变更时改这里，并把 D 编号一起改。

用法
    python tools/check_canon.py            # 跑全部口径
    python tools/check_canon.py -v         # 附每条的解析细节
    python tools/check_canon.py --self-test  # 只验解析器自身（改脚本后先跑这个）

退出码  0 = 全部 PASS；1 = 有 FAIL；2 = 脚本自身/环境错误
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RELIGIONS = "src/religion/common/religions/00_religion.txt"
EFFECTS = "src/religion/common/scripted_effects/zz_lixue_effects.txt"
EVENTS = "src/religion/events/zz_lixue_yearly.txt"
MODIFIERS = "src/religion/common/event_modifiers/zz_lixue_harmonized.txt"
CUSTOM_LOC = "src/religion/customizable_localization/zz_lixue_he_list.txt"
LOC_DIR = "_local"
EVENTS_INDEX = "docs/EVENTS-INDEX.txt"

# 原版 28 个可融合宗教减去 confucianism（理学本组，只容忍不融合）。
# 出处：docs/DECISIONS.md D-0049 / D-0050；[用户 2026-11-14 18:00]「原版都不止6个宗教」。
RELS = [
    "buddhism", "mahayana", "shinto", "animism", "hinduism", "sunni", "vajrayana",
    "catholic", "anglican", "hussite", "protestant", "reformed", "orthodox", "coptic",
    "shiite", "ibadi", "sikhism", "shamanism", "totemism", "inti", "nahuatl",
    "mesoamerican_religion", "norse_pagan_reformed", "tengri_pagan_reformed",
    "dreamtime", "jewish", "zoroastrian",
]
assert len(RELS) == 27

# 原版 common/event_modifiers/00_event_modifiers.txt 已定义的 4 个单教合流修正，
# 本项目不重复定义（见 zz_lixue_harmonized.txt 文件头「分工」段）。
VANILLA_HARMONIZED = {"harmonized_buddhism", "harmonized_mahayana",
                      "harmonized_shinto", "harmonized_vajrayana"}

# 原版宗教组的 7 个顶层组，必须原样存在且排在 lixue_group 之前。
# 出处：[用户 2026-11-14]「不拆分原组（理学除外）」，DECISIONS D-0046/D-0050。
VANILLA_GROUPS = ["christian", "muslim", "eastern", "dharmic", "pagan",
                  "jewish_group", "zoroastrian_group"]

# 融合年数五档。出处：zz_lixue_effects.txt lixue_set_fuse_years（AI 数值），
# 数值已核对进 docs/PROGRESS.md §3.1；改档必须同时改这里，否则本检查会 FAIL。
FUSE_YEARS = [3, 10, 20, 40, 200]


def read(rel):
    with open(os.path.join(ROOT, rel), "r", encoding="utf-8-sig", errors="ignore") as f:
        return f.read()


def strip_comments(text):
    """去掉 # 到行尾的注释，避免注释里的示例文本被当成代码。"""
    return "\n".join(re.sub(r"#.*$", "", ln) for ln in text.split("\n"))


def block_at(text, start):
    """从 start 起找到第一个 '{'，返回配平后的块（含花括号）。

    配平时跳过 # 注释：注释里的花括号不算深度（原版覆盖文件里有 `# ... { ...`
    这类写法，直接数字符会配错；本函数不改变字符位置，故 start 仍按原文给）。
    """
    i = text.find("{", start)
    if i < 0:
        return None
    depth = 0
    in_comment = False
    for j in range(i, len(text)):
        c = text[j]
        if in_comment:
            if c == "\n":
                in_comment = False
        elif c == "#":
            in_comment = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
    return None


def top_level_groups(text):
    """EU4 宗教文件里顶层组：行首无缩进的 `key = {`。返回 [(name, offset)]。"""
    return [(m.group(1), m.start()) for m in re.finditer(r"(?m)^([a-z_0-9]+)\s*=\s*\{", text)]


def first_level_keys(block, pattern=r"(?m)^\t([a-z_0-9]+)\s*=\s*\{"):
    return re.findall(pattern, block)


def event_blocks(text):
    """返回 [(id, block_text)]，用于事件级检查。"""
    out = []
    for m in re.finditer(r"(?m)^country_event\s*=\s*\{", text):
        blk = block_at(text, m.start())
        if not blk:
            continue
        eid = re.search(r"(?m)^\s*id\s*=\s*([a-zA-Z_0-9.]+)", blk)
        if eid:
            out.append((eid.group(1), blk))
    return out


class Report:
    def __init__(self, verbose=False):
        self.verbose = verbose
        self.fails = 0
        self.warns = 0

    def ok(self, cid, title, detail=""):
        print(f"  [OK]   {cid} {title}" + (f" —— {detail}" if detail and self.verbose else ""))

    def fail(self, cid, title, detail=""):
        self.fails += 1
        print(f"  [FAIL] {cid} {title}" + (f" —— {detail}" if detail else ""))

    def warn(self, cid, title, detail=""):
        self.warns += 1
        print(f"  [WARN] {cid} {title}" + (f" —— {detail}" if detail else ""))


def c1_lixue_group_only_schools(rep):
    """C1 理学宗教组内只放自家三派（confucianism/xinxue/jingxue），不放异教。
    出处：[用户 2026-11-14]「理学是单独宗教组」。"""
    text = strip_comments(read(RELIGIONS))
    groups = dict(top_level_groups(text))
    if "lixue_group" not in groups:
        rep.fail("C1", "lixue_group 不存在")
        return
    blk = block_at(text, text.find("lixue_group"))
    keys = [k for k in first_level_keys(blk) if k not in ("color", "icon", "date")]
    # 组内一级 key 就是宗教定义；颜色/图标等在组内也可能出现，过滤掉非宗教名
    bad = [k for k in keys if k not in ("confucianism", "xinxue", "jingxue")]
    if bad:
        rep.fail("C1", "理学组内混入异教", f"{bad}")
    else:
        rep.ok("C1", "理学组只含本门三派", f"{keys}")


def c2_vanilla_groups_intact(rep):
    """C2 原版 7 个宗教组原样存在，且都排在 lixue_group 之前（我们是末尾追加）。
    出处：[用户 2026-11-14]「不拆分原组（理学除外）」。"""
    text = strip_comments(read(RELIGIONS))
    groups = top_level_groups(text)
    names = [n for n, _ in groups]
    missing = [g for g in VANILLA_GROUPS if g not in names]
    if missing:
        rep.fail("C2", "原版宗教组缺失（被拆组）", f"{missing}")
        return
    if "lixue_group" not in names:
        rep.fail("C2", "lixue_group 缺失")
        return
    li = names.index("lixue_group")
    late = [g for g in VANILLA_GROUPS if names.index(g) > li]
    if late:
        rep.fail("C2", "原版组被挪到 lixue_group 之后", f"{late}")
        return
    empty = []
    for g in VANILLA_GROUPS:
        blk = block_at(text, text.find(g))
        if not first_level_keys(blk):
            empty.append(g)
    if empty:
        rep.fail("C2", "原版组被清空", f"{empty}")
    else:
        rep.ok("C2", "原版 7 组完整且在理学组之前", f"{len(names)} 个顶层组")


def c3_mirror_chain_complete(rep):
    """C3 27 教全链齐：镜像组 / 完成事件 / 省份同步 / 奖励修正，四处集合必须相等。
    出处：DECISIONS D-0050（镜像单教组）、D-0051（省份同步）、D-0049（奖励）。"""
    text = strip_comments(read(RELIGIONS))
    groups = {re.sub(r"_group$", "", n) for n, _ in top_level_groups(text)}
    mirror = {g[len("lixue_he_"):] for g in groups if g.startswith("lixue_he_")}
    want = set(RELS)

    if mirror != want:
        rep.fail("C3a", "镜像宗教组与 27 教不一致",
                 f"缺 {sorted(want - mirror)} 多 {sorted(mirror - want)}")
    else:
        rep.ok("C3a", "27 个单教镜像组齐", f"{len(mirror)} 组")

    ev = strip_comments(read(EVENTS))
    id2he, id2mod = {}, {}
    for eid, blk in event_blocks(ev):
        he = re.search(r"add_harmonized_religion\s*=\s*lixue_he_([a-z_0-9]+)", blk)
        mod = re.search(r"add_country_modifier\s*=\s*\{\s*name\s*=\s*([a-z_0-9]+)", blk)
        if he:
            id2he[eid] = he.group(1)
        if mod:
            id2mod[eid] = mod.group(1)
    he_set = set(id2he.values())
    if he_set != want:
        rep.fail("C3b", "完成事件覆盖的宗教与 27 教不一致",
                 f"缺 {sorted(want - he_set)} 多 {sorted(he_set - want)}")
    else:
        rep.ok("C3b", "完成事件覆盖 27 教", f"{len(id2he)} 个事件")

    ef = strip_comments(read(EFFECTS))
    i = ef.find("lixue_sync_he_provinces")
    sync_blk = block_at(ef, i) if i >= 0 else ""
    sync = set(re.findall(r"change_religion\s*=\s*lixue_he_([a-z_0-9]+)", sync_blk or ""))
    if sync != want:
        rep.fail("C3c", "省份同步分支与 27 教不一致",
                 f"缺 {sorted(want - sync)} 多 {sorted(sync - want)}")
    else:
        rep.ok("C3c", "省份同步覆盖 27 教", f"{len(sync)} 分支")

    own_mods = set(re.findall(r"(?m)^(harmonized_[a-z_0-9]+)\s*=\s*\{", strip_comments(read(MODIFIERS))))
    avail = own_mods | VANILLA_HARMONIZED
    missing_mod = []
    for eid, rel in id2he.items():
        m = id2mod.get(eid)
        if not m:
            missing_mod.append(f"{eid}({rel}) 无 add_country_modifier")
        elif not m.startswith("harmonized_"):
            missing_mod.append(f"{eid}({rel}) 修正 {m} 不是 harmonized_*")
        elif m not in avail:
            missing_mod.append(f"{eid}({rel}) 修正 {m} 无处定义")
    if missing_mod:
        rep.fail("C3d", "单教奖励修正缺失", "; ".join(missing_mod))
    else:
        rep.ok("C3d", "27 教各有奖励修正", f"本项目 {len(own_mods)} + 原版 {len(VANILLA_HARMONIZED)}")


def c5_fuse_years(rep):
    """C5 融合年数五档 3/10/20/40/200。
    出处：[用户] 数值由用户定（§2.1）；DECISIONS C3 与 PROGRESS §3.1 记同一组数。"""
    ef = strip_comments(read(EFFECTS))
    i = ef.find("lixue_set_fuse_years")
    if i < 0:
        rep.fail("C5", "找不到 lixue_set_fuse_years")
        return
    blk = block_at(ef, i) or ""
    years = [int(x) for x in re.findall(r"which\s*=\s*lixue_fuse_left\s+value\s*=\s*(-?\d+)", blk)]
    if years != FUSE_YEARS:
        rep.fail("C5", "融合年数与口径不符", f"代码 {years} vs 口径 {FUSE_YEARS}")
    else:
        rep.ok("C5", "融合年数五档一致", f"{years}")


def c6_custom_loc_three_way(rep):
    """C6 合流诸端正文的动态文本三向对账：定义 / 引用 / loc 键，差集必须为空。
    出处：DECISIONS D-0052；[用户 2026-11-15 03:12]「已合流：xxx、xxx、xxx」。"""
    custom = strip_comments(read(CUSTOM_LOC))
    defined = set(re.findall(r"name\s*=\s*(GetLixueHE_[a-z_]+)", custom))
    need = {f"GetLixueHE_{r}" for r in RELS} | {"GetLixueHE_none", "GetLixueHE_prefix"}

    loc_text = ""
    for fn in sorted(os.listdir(os.path.join(ROOT, LOC_DIR))):
        if fn.endswith(".yml"):
            loc_text += read(os.path.join(LOC_DIR, fn))
    used = set(re.findall(r"\[Root\.(GetLixueHE_[a-z_]+)\]", loc_text))

    problems = []
    if defined != need:
        problems.append(f"定义差集 缺{sorted(need - defined)} 多{sorted(defined - need)}")
    if used != need:
        problems.append(f"引用差集 缺{sorted(need - used)} 多{sorted(used - need)}")

    keys_in_script = set(re.findall(r"localisation_key\s*=\s*(\S+)", custom))
    have = set(re.findall(r"(?m)^\s*([A-Za-z0-9_.]+):\d*\s*\"", loc_text))
    miss = sorted(keys_in_script - have)
    if miss:
        problems.append(f"loc 缺键 {miss}")

    if problems:
        rep.fail("C6", "合流诸端动态文本三向不一致", "; ".join(problems))
    else:
        rep.ok("C6", "动态文本 定义/引用/loc 三向一致",
               f"{len(defined)} 定义 · {len(have & keys_in_script)} 键")


def c7_event_ids_unique_and_indexed(rep):
    """C7 本项目事件 id 全局唯一，且都在 EVENTS-INDEX 里登记过（登记只作 WARN）。

    只认「事件定义」：扫 src/**/events/ 下的 country_event 块，且块内要有
    title/desc/option 之一。原因：原版覆盖的 common/government_reforms/*.txt 里
    有 `country_event = { id = flavor_gbr.20 }` 这种**调用**（不是定义），
    按行首正则扫全库会把它们误当重复定义（2026-11-15 首版即踩此坑）。
    出处：AGENTS.md 事件登记条款；DECISIONS D-0042。
    """
    seen, dup = {}, []
    for base, _, files in os.walk(os.path.join(ROOT, "src")):
        if os.path.basename(base) != "events":
            continue
        for fn in files:
            if not fn.endswith(".txt"):
                continue
            p = os.path.join(base, fn)
            try:
                text = strip_comments(open(p, encoding="utf-8-sig", errors="ignore").read())
            except OSError:
                continue
            for eid, blk in event_blocks(text):
                if not re.search(r"(?m)^\s*(title|desc|option)\s*=", blk):
                    continue  # 只有 id 的块 = 调用，不是定义
                if eid in seen:
                    dup.append(f"{eid} ({os.path.relpath(p, ROOT)} & {seen[eid]})")
                else:
                    seen[eid] = os.path.relpath(p, ROOT)
    if dup:
        rep.fail("C7a", "事件 id 重复定义", "; ".join(sorted(set(dup))[:6]))
    else:
        rep.ok("C7a", "事件 id 全局唯一", f"{len(seen)} 个定义")

    index = read(EVENTS_INDEX)
    miss = [eid for eid in seen if not re.search(re.escape(eid) + r"(?!\d)", index)]
    if miss:
        rep.warn("C7b", "事件未登记 EVENTS-INDEX", f"{len(miss)} 个：{sorted(miss)[:8]}")
    else:
        rep.ok("C7b", "全部事件已登记 EVENTS-INDEX", f"{len(seen)} 个")


def c8_southwest_claims(rep):
    """D-0062：西南线只有「经营云南」第三项给缅甸宣称。"""
    from mission_stats import parse, tokens

    def claims(block, source, region=None):
        for key, value in block:
            if key in ("add_claim", "add_permanent_claim"):
                yield source, region, key, value
            elif isinstance(value, list):
                if key == "option":
                    yield from claims(value, dict(value).get("name"))
                elif key == "every_province":
                    limit = dict(value).get("limit", [])
                    yield from claims(value, source, dict(limit).get("region"))
                else:
                    yield from claims(value, source, key if key.endswith("_region") else region)

    tree, _ = parse(tokens(strip_comments(read("src/missions/missions/zz_lixue_missions_forge.txt"))))
    tasks = {key: body for _, series in tree if isinstance(series, list)
             for key, body in series if isinstance(body, list)}
    southwest = ("forge_task_1phtnty", "forge_task_12m1g9l", "forge_task_1xunsxb", "forge_task_1hrxowo")
    grants = [grant for key in southwest for grant in claims(tasks[key], key)]
    events = dict(event_blocks(strip_comments(read("src/court/events/zz_lixue_southwest.txt"))))
    yunnan, _ = parse(tokens(events["lixue_sw.2"]), 1)
    grants.extend(claims(yunnan, "lixue_sw.2"))
    title = "西南线仅「经营云南」第三项授予缅甸宣称"
    if grants == [("lixue_sw_yunnan_3", "burma_region", "add_claim", "ROOT")]:
        rep.ok("C8", title, str(grants))
    else:
        rep.fail("C8", title, str(grants))


CHECKS = [
    ("C1  理学组只含本门三派", c1_lixue_group_only_schools),
    ("C2  原版 7 组完整且未被挪动", c2_vanilla_groups_intact),
    ("C3  27 教全链（组/事件/同步/奖励）", c3_mirror_chain_complete),
    ("C5  融合年数五档", c5_fuse_years),
    ("C6  合流诸端动态文本三向对账", c6_custom_loc_three_way),
    ("C7  事件 id 唯一与登记", c7_event_ids_unique_and_indexed),
    ("C8  西南线宣称", c8_southwest_claims),
]


def self_test():
    """解析器自检：块配平、注释剔除、事件切分、一级 key 提取。"""
    cases = []
    t = "a = {\n\tx = {\n\t\ty = 1\n\t}\n\t# z = {\n}\n"
    cases.append(("block_at 配平", block_at(t, 0) == "{\n\tx = {\n\t\ty = 1\n\t}\n\t# z = {\n}"))
    cases.append(("strip_comments 去注释", "z = {" not in strip_comments(t)))
    cases.append(("first_level_key 只取一级", first_level_keys(block_at(t, 0)) == ["x"]))
    cases.append(("top_level_groups", [n for n, _ in top_level_groups(t)] == ["a"]))
    ev = 'country_event = {\n\tid = test.1\n\timmediate = { add_harmonized_religion = lixue_he_x }\n}\n'
    got = event_blocks(strip_comments(ev))
    cases.append(("event_blocks 取 id", len(got) == 1 and got[0][0] == "test.1"))

    bad = 0
    for name, passed in cases:
        print(("  PASS  " if passed else "  FAIL  ") + name)
        bad += 0 if passed else 1
    print(f"self-test: {len(cases) - bad}/{len(cases)} 通过")
    return 0 if bad == 0 else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    verbose = "-v" in argv or "--verbose" in argv
    print("口径校验（canon check）—— 每条口径的出处见 tools/check_canon.py 注释\n")
    rep = Report(verbose)
    for title, fn in CHECKS:
        try:
            fn(rep)
        except Exception as e:  # 解析失败本身就是问题，但要说清是哪条
            rep.fail(title.split()[0], f"{title} 解析异常", f"{type(e).__name__}: {e}")
    print()
    if rep.fails:
        print(f"结果：FAIL {rep.fails} 条，WARN {rep.warns} 条")
        return 1
    print(f"结果：全部 PASS（WARN {rep.warns} 条）")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
