#!/usr/bin/env python3
"""EU4 mod 静态检查：抓最常见、又最容易在启动时才发现的错。

不做语法解析（那需要完整的 Clausewitz 解析器），只查这几类：
1. 花括号是否配平
2. .yml 是否有 UTF-8 BOM（EU4 没有 BOM 会整份本地化失效）
3. 本地化重复键
4. 决议是否缺 _title / _desc
5. 脚本里引用的 modifier 是否在 event_modifiers 里定义过

用法：python tools/lint.py
退出码 1 表示有错。
"""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mod")
errors = []
warnings = []


def read(path):
    with open(path, "rb") as f:
        return f.read()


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
        try:
            text = raw.decode("utf-8")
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
        text = read(p).decode("utf-8")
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
            defined |= set(re.findall(r"^([a-z0-9_]+)\s*=\s*\{", read(p).decode("utf-8"), re.M))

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
        text = read(p).decode("utf-8")
        for ref in re.findall(r"(?:add_country_modifier|remove_country_modifier)\s*=?\s*\{?\s*name\s*=\s*([a-z0-9_]+)", text):
            if ref not in defined:
                warnings.append(f"{os.path.relpath(p, ROOT)} 引用未定义的修正 {ref}")

    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("WARN   ", w)
    print(f"\n检查 {len(txt_files)} 个 .txt、{len(yml_files)} 个 .yml：{len(errors)} 错，{len(warnings)} 警告")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
