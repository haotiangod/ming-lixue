#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给「被地图重建删掉的旧 area」生成同名空实现（stub），让原版脚本不再报解析错误。

背景
----
tools/rebuild_han.py 按 CHGIS 1820 府界整份重画汉地省界，旧的 20 个大区
（fujian_area / zhejiang_area / yun_gui_area …）在新 area.txt 里不存在了。
但原版 missions / events / disasters 里大量用「区域作用域」写法：

    trigger = { fujian_area = { type = all  country_or_non_sovereign_subject_holds = ROOT } }
    effect  = { guangdong_area = { add_permanent_claim = ROOT } }

这种写法里 `XXX_area` 是作用域名，引擎在 trigger/effect 类型表里查不到，就报
`Unknown trigger type` / `Unknown effect type`，然后**解析器失步**，把整份文件后面
的内容当垃圾丢掉（DH_Mughal_missions.txt 因此丢了十几条任务）。

本脚本做的事
------------
按「原版 map/area.txt 有、本 mod map/area.txt 没有」求差集，只取其中**真的被写成
`NAME = {` 形式引用过**的区名，给它们生成：

    common/scripted_effects/zz_lixue_removed_areas.txt   NAME = { if = { limit = { always = no } } }
    common/scripted_triggers/zz_lixue_removed_areas.txt  NAME = { always = no }

scripted effect / scripted trigger 与作用域同形（都写成 `NAME = { ... }`），所以解析器
先在这两张表里查到名字，就不会落到「未知类型」。调用块里原本的内容（`type = all`、
`add_permanent_claim = ROOT` …）会被当作未声明参数忽略。

这是**止血**手段，不是修复：原版任务里这些条件会恒假、效果会空转。
逐个改成等价的新 area / region 写法是另一件事（见 docs/EVENTS-INDEX.txt 末尾清单）。

用法
----
    python tools/make_area_stubs.py            # 生成/更新
    python tools/make_area_stubs.py --dry-run  # 只看会写什么
"""

import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

MOD_AREA = os.path.join(ROOT, "mod", "map", "area.txt")
OUT_EFFECTS = os.path.join(ROOT, "src", "missions", "common", "scripted_effects",
                           "zz_lixue_removed_areas.txt")
OUT_TRIGGERS = os.path.join(ROOT, "src", "missions", "common", "scripted_triggers",
                            "zz_lixue_removed_areas.txt")

# 原版脚本里可能出现作用域写法的目录（相对游戏根目录）
SCAN_DIRS = ("missions", "events", "decisions", "common/disasters",
             "common/scripted_triggers", "common/scripted_effects")

HEADER = """\
# =====================================================================
# 被地图重建删掉的旧 area —— 同名空实现（stub）
#
# 由 tools/make_area_stubs.py 生成，**不要手改**。原版换版本后重跑脚本即可。
#
# 为什么需要这个文件：rebuild_han.py 按 CHGIS 1820 府界重画了汉地省界，
# 旧的 {n} 个大区名（fujian_area / zhejiang_area / yun_gui_area …）已不存在，
# 而原版 missions / events 仍以作用域形式引用它们（`NAME_area = {{ ... }}`），
# 引擎查不到 → 报 Unknown {kind} type → 解析器失步 → 整份文件后续内容被丢弃。
#
# 这里同名注册成 scripted {kind}，解析器就能认出名字，调用块里的内容
# 被当作未声明参数忽略，不再报错。
#
# 注意：这是止血，不是修复。原版任务里对应的条件会恒假、效果会空转，
# 要真正生效得逐处改成新 area / region 写法。
# =====================================================================

"""


def game_dir():
    gd = os.environ.get("EU4_DIR")
    if gd and os.path.isdir(gd):
        return gd
    for p in (r"C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis IV",
              r"D:/Steam/steamapps/common/Europa Universalis IV",
              r"E:/Steam/steamapps/common/Europa Universalis IV"):
        if os.path.isdir(p):
            return p
    sys.exit("找不到游戏目录，用 EU4_DIR 环境变量指定。")


def area_names(path):
    with io.open(path, encoding="utf-8-sig", errors="replace") as f:
        text = f.read()
    return set(re.findall(r"(?m)^([a-z_0-9]+)\s*=\s*\{", text))


def scope_refs(gd):
    """扫原版脚本，返回 {area名: [(文件, 行号), ...]}，只收 `NAME = {` 这种作用域写法。"""
    hits = {}
    pat_cache = {}
    for rel in SCAN_DIRS:
        d = os.path.join(gd, rel)
        if not os.path.isdir(d):
            continue
        for dirpath, _dirnames, filenames in os.walk(d):
            for fn in filenames:
                if not fn.endswith(".txt"):
                    continue
                fp = os.path.join(dirpath, fn)
                try:
                    with io.open(fp, encoding="utf-8-sig", errors="replace") as f:
                        lines = f.readlines()
                except OSError:
                    continue
                for i, line in enumerate(lines, 1):
                    for m in re.finditer(r"\b([a-z_0-9]+_area)\s*=\s*\{", line):
                        name = m.group(1)
                        if name not in pat_cache:
                            pat_cache[name] = True
                        hits.setdefault(name, []).append(
                            (os.path.relpath(fp, gd).replace("\\", "/"), i))
    return hits


def main():
    dry = "--dry-run" in sys.argv
    gd = game_dir()

    removed = area_names(os.path.join(gd, "map", "area.txt")) - area_names(MOD_AREA)
    refs = scope_refs(gd)

    # 只给「确实被作用域引用过」的区名生成 stub；纯 `area = NAME` 参数形式不报错
    targets = sorted(n for n in removed if n in refs)
    skipped = sorted(n for n in removed if n not in refs)
    if not targets:
        print("没有需要 stub 的区名。")
        return

    eff = [HEADER.format(n=len(removed), kind="effect")]
    trg = [HEADER.format(n=len(removed), kind="trigger")]
    for name in targets:
        where = refs[name]
        note = "、".join(sorted({w[0] for w in where}))
        eff.append("# %s —— 被引用 %d 处（%s）\n%s = {\n\tif = { limit = { always = no } }\n}\n\n"
                   % (name, len(where), note, name))
        trg.append("# %s —— 被引用 %d 处（%s）\n%s = {\n\talways = no\n}\n\n"
                   % (name, len(where), note, name))

    for path, chunks, kind in ((OUT_EFFECTS, eff, "scripted effect"),
                               (OUT_TRIGGERS, trg, "scripted trigger")):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if dry:
            print("[dry] 会写 %s（%d 条 %s）" % (os.path.relpath(path, ROOT), len(targets), kind))
        else:
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write("".join(chunks))
            print("[写出] %s（%d 条 %s）" % (os.path.relpath(path, ROOT), len(targets), kind))

    print("\n被删区名 %d 个，其中需要 stub 的 %d 个：" % (len(removed), len(targets)))
    for n in targets:
        print("  %-22s %d 处" % (n, len(refs[n])))
    if skipped:
        print("\n只在 `area = NAME` 参数里出现、不会报错的 %d 个（不生成）：%s"
              % (len(skipped), "、".join(skipped)))
    print("\n接着跑：python tools/build_module.py --module=missions")


if __name__ == "__main__":
    main()
