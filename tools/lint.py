#!/usr/bin/env python3
"""EU4 mod 静态检查：抓最常见、又最容易在启动时才发现的错。

不做语法解析（那需要完整的 Clausewitz 解析器），只查这几类：
1. 花括号是否配平
2. .yml 是否有 UTF-8 BOM（EU4 没有 BOM 会整份本地化失效）
3. 本地化重复键
4. 决议是否缺 _title / _desc
5. 脚本里引用的 modifier 是否在 event_modifiers 里定义过
6. 文档硬对账（2026-11-09 加，用户要求）：
   docs/EVENTS-INDEX.txt 末尾有一组 `#@` 声明，代码必须与它一致，否则报错：
     #@ EVENTS:    事件 id 全集          ← 与 mod/events/ 实际 id 比对
     #@ DECISIONS: 决议 id 全集          ← 与 mod/decisions/ 实际 id 比对
     #@ RELIGIONS: 宗教:图标 的列表      ← 必须在 lixue_group 内，且有 uses_harmony（uses_piety 不挂）
     #@ CENTERS:   该有宗教中心的宗教    ← 必须有 <宗教>_center_of_reformation 块，
                                          且事件里真的 add_reform_center 过
   目的：让「文档过时」变成会红的检查，而不是靠自觉。

用法：python tools/lint.py
退出码 1 表示有错。
"""
import os
import re
import sys
from build_court_overlays import EVENT_OVERLAYS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mod")
INDEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "EVENTS-INDEX.txt")
errors = []
warnings = []


def read(path):
    with open(path, "rb") as f:
        return f.read()


def read_text(path):
    """读文本。history/provinces 的 capital 是 EU4 双字节补丁的原始字节（非 UTF-8），
    用 replace 兜住，避免整轮 lint 在这里抛 UnicodeDecodeError。"""
    return read(path).decode("utf-8", "replace")


def check_braces(path, text):
    depth = 0
    for i, line in enumerate(text.splitlines(), 1):
        # 去掉 # 注释
        code = re.sub(r"#.*$", "", line)
        depth += code.count("{") - code.count("}")
        if depth < 0:
            errors.append(f"{path}:{i} 右花括号多余")
            return
    if depth != 0:
        errors.append(f"{path} 花括号不配平（差 {depth} 个）")


def _block_body(text, start):
    """start 指向 `{` 之后第一个字符；按花括号配平取块体。"""
    depth = 1
    i = start
    while i < len(text) and depth > 0:
        c = text[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        i += 1
    return text[start:i - 1], i


def _declared():
    """解析 EVENTS-INDEX.txt 里的 `#@ KEY: a, b, c` 声明。"""
    out = {}
    if not os.path.exists(INDEX):
        errors.append("找不到 docs/EVENTS-INDEX.txt，无法做文档对账")
        return out
    for line in open(INDEX, encoding="utf-8-sig", errors="replace"):
        m = re.match(r"\s*#@\s*([A-Z]+)\s*:\s*(.*)$", line)
        if not m:
            continue
        items = [x.strip() for x in m.group(2).split(",") if x.strip()]
        out[m.group(1)] = items
    return out


def check_docs_consistency(txt_files):
    """代码 ↔ docs/EVENTS-INDEX.txt 硬对账。任何不一致都是 ERROR。"""
    decl = _declared()

    # ---- 1. 事件 id 集合 ----
    actual_events = set()
    for p in txt_files:
        if os.sep + "events" + os.sep not in p:
            continue
        relative = os.path.relpath(p, ROOT).replace(os.sep, "/")
        overlay = EVENT_OVERLAYS.get(relative)
        for eid in re.findall(r"^\s*id\s*=\s*([a-z0-9_]+\.[0-9]+)", read_text(p), re.M):
            if overlay is None or eid in overlay:
                actual_events.add(eid)
    if "EVENTS" in decl:
        want = set(decl["EVENTS"])
        for eid in sorted(want - actual_events):
            errors.append(f"EVENTS-INDEX 声明了 {eid}，但 mod/events/ 里没有这个 id")
        for eid in sorted(actual_events - want):
            errors.append(f"mod/events/ 里有 {eid}，但 EVENTS-INDEX 的 #@ EVENTS 没列")
    else:
        errors.append("EVENTS-INDEX 缺 `#@ EVENTS:` 声明")

    # ---- 2. 决议 id 集合 ----
    actual_dec = set()
    for p in txt_files:
        if os.sep + "decisions" + os.sep not in p:
            continue
        actual_dec |= set(re.findall(r"^\t([a-z0-9_]+)\s*=\s*\{", read_text(p), re.M))
    if "DECISIONS" in decl:
        want = set(decl["DECISIONS"])
        for d in sorted(want - actual_dec):
            errors.append(f"EVENTS-INDEX 声明了决议 {d}，但 mod/decisions/ 里没有")
        for d in sorted(actual_dec - want):
            errors.append(f"mod/decisions/ 里有 {d}，但 EVENTS-INDEX 的 #@ DECISIONS 没列")
    else:
        errors.append("EVENTS-INDEX 缺 `#@ DECISIONS:` 声明")

    # ---- 3. 三教字段：必须在 lixue_group 内，带 harmony + piety，图标一致 ----
    rel_path = None
    for p in txt_files:
        if os.sep + "religions" + os.sep in p:
            t = read_text(p)
            if re.search(r"^\s*lixue_group\s*=\s*\{", t, re.M):
                rel_path, rel_text = p, t
                break
    if rel_path is None:
        errors.append("找不到含 lixue_group 的宗教文件")
    else:
        group_body = ""
        m = re.search(r"^\s*lixue_group\s*=\s*\{", rel_text, re.M)
        if m:
            group_body, _ = _block_body(rel_text, m.end())
        members = {}
        for mm in re.finditer(r"^\t([a-z0-9_]+)\s*=\s*\{", group_body, re.M):
            body, _ = _block_body(group_body, mm.end())
            members[mm.group(1)] = body
        want_rel = {}
        for item in decl.get("RELIGIONS", []):
            name, _, icon = item.partition(":")
            want_rel[name.strip()] = icon.strip()
        if not want_rel:
            errors.append("EVENTS-INDEX 缺 `#@ RELIGIONS:` 声明")
        for name, icon in want_rel.items():
            if name not in members:
                errors.append(f"宗教 {name} 不在 lixue_group 内（或文件里没有）")
                continue
            body = members[name]
            # 2026-11-11：虔诚改为自定义变量 lixue_qiancheng，三教不再挂 uses_piety
            # （挂上就会触发原版伊斯兰虔诚事件）。这里只校验 harmony。
            for field in ("uses_harmony = yes",):
                if field not in body:
                    errors.append(f"宗教 {name} 缺 `{field}`")
            if icon:
                mi = re.search(r"^\s*icon\s*=\s*(\d+)", body, re.M)
                if not mi:
                    errors.append(f"宗教 {name} 没写 icon")
                elif mi.group(1) != icon:
                    errors.append(f"宗教 {name} 图标是 {mi.group(1)}，EVENTS-INDEX 声明 {icon}")

    # ---- 4. 宗教中心：有定义、有事件挂、图标字段齐 ----
    center_bodies = {}
    for p in txt_files:
        if os.sep + "religious_conversions" + os.sep not in p:
            continue
        t = read_text(p)
        for mm in re.finditer(r"^([a-z0-9_]+)\s*=\s*\{", t, re.M):
            body, _ = _block_body(t, mm.end())
            center_bodies[mm.group(1)] = body
    events_text = "\n".join(read_text(p) for p in txt_files if os.sep + "events" + os.sep in p)
    want_centers = [x.strip() for x in decl.get("CENTERS", [])]
    if not want_centers:
        errors.append("EVENTS-INDEX 缺 `#@ CENTERS:` 声明（没有也要写空）")
    for r in want_centers:
        block = f"{r}_center_of_reformation"
        if block not in center_bodies:
            errors.append(f"{r} 声明有宗教中心，但缺少 common/religious_conversions 的 {block} 块")
        else:
            if f"religion = {r}" not in center_bodies[block]:
                errors.append(f"{block} 块里没写 `religion = {r}`")
            if "map_icon" not in center_bodies[block]:
                errors.append(f"{block} 块里没写 map_icon（中心不会显示）")
        if f"add_reform_center = {r}" not in events_text:
            errors.append(f"{r} 有中心定义，但没有任何事件调用 add_reform_center = {r}")


def main():
    txt_files = []
    yml_files = []
    for base, _, files in os.walk(ROOT):
        for fn in files:
            p = os.path.join(base, fn)
            if fn.endswith(".txt"):
                txt_files.append(p)
            elif fn.endswith(".yml"):
                yml_files.append(p)

    for p in txt_files:
        raw = read(p)
        # cultures 是原版 CP1252/Latin-1 编码（人名含 ê/ö/ü 单字节），不是 UTF-8。
        # 花括号是 ASCII，用 latin-1 读足以做括号配平检查，不必报「非 UTF-8」。
        if os.sep + "cultures" + os.sep in p:
            text = raw.decode("latin-1")
        else:
            try:
                text = raw.decode("utf-8", "replace")
            except UnicodeDecodeError:
                errors.append(f"{p} 不是 UTF-8 编码")
                continue
        check_braces(os.path.relpath(p, ROOT), text)

    keys = {}
    for p in yml_files:
        raw = read(p)
        if not raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{os.path.relpath(p, ROOT)} 缺 UTF-8 BOM（EU4 会整份忽略）")
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            # 中文走三字节位图编码（0x10 + lo + hi），值不是 UTF-8。
            # 键名仍是 ASCII，用 latin-1 逐字节读足以做键匹配，不必报错。
            text = raw.decode("latin-1")
        for line in text.splitlines():
            m = re.match(r"\s*([A-Za-z0-9_.]+):\d*\s", line)
            if m:
                k = m.group(1)
                keys.setdefault(k, []).append(os.path.relpath(p, ROOT))

    for k, where in keys.items():
        if len(where) > 1:
            warnings.append(f"本地化键重复：{k} 出现在 {', '.join(where)}")

    # 决议必须有 _title 和 _desc
    for p in txt_files:
        if os.sep + "decisions" + os.sep not in p:
            continue
        text = read_text(p)
        for did in re.findall(r"^\t([a-z0-9_]+)\s*=\s*\{", text, re.M):
            for suffix in ("_title", "_desc"):
                if did + suffix not in keys:
                    errors.append(f"决议 {did} 缺本地化键 {did}{suffix}")

    # 引用的 event_modifier 是否定义
    # 原版修正也算已定义：我们从原版整份复制的任务树和宗教文件会引用大量原版修正，
    # 不认的话会刷出上百条假警告，把真问题埋掉。
    # static_modifiers 也算——宗教文件里那些 *_scholar_modifier 就定义在那儿。
    MOD_DIRS = ("event_modifiers", "static_modifiers")
    defined = set()
    for p in txt_files:
        if any(os.sep + d + os.sep in p for d in MOD_DIRS):
            defined |= set(re.findall(r"^([a-z0-9_]+)\s*=\s*\{", read_text(p), re.M))

    game = os.environ.get("EU4_DIR", r"C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis IV")
    for d in MOD_DIRS:
        src = os.path.join(game, "common", d)
        if not os.path.isdir(src):
            continue
        for name in os.listdir(src):
            if name.endswith(".txt"):
                try:
                    defined |= set(
                        re.findall(r"^([a-z0-9_]+)\s*=\s*\{", read(os.path.join(src, name)).decode("utf-8", "replace"), re.M)
                    )
                except OSError:
                    pass
    for p in txt_files:
        if os.sep + "cultures" + os.sep in p:
            continue
        text = read_text(p)
        for ref in re.findall(r"(?:add_country_modifier|remove_country_modifier)\s*=?\s*\{?\s*name\s*=\s*([a-z0-9_]+)", text):
            if ref not in defined:
                warnings.append(f"{os.path.relpath(p, ROOT)} 引用未定义的修正 {ref}")

    # 文档 ↔ 代码硬对账（事件 / 决议 / 三教字段 / 宗教中心）
    check_docs_consistency(txt_files)

    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("WARN   ", w)
    print(f"\n检查 {len(txt_files)} 个 .txt、{len(yml_files)} 个 .yml：{len(errors)} 错，{len(warnings)} 警告")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
