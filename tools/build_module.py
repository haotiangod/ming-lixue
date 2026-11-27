#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
按 data/modules.json 管理「源码 → 产物」的同步。

为什么要这个：EU4 只认一个 mod 目录，所有文件按引擎的固定路径摆（common/、events/、
missions/ ...），没法按功能分目录。地图那条线已经用「脚本算 → mod/ 出产物」解决，
宗教/任务/事件这三条还在原地手改，越写越难找。本脚本把同一套做法推广过去：

    src/<模块>/<相对路径>   = 源码（进 git，人读人改的就是这里）
    mod/<相对路径>          = 产物（游戏读这个，不手改）

路径映射是恒等的：src/religion/common/religions/00_religion.txt
              → mod/common/religions/00_religion.txt
所以产物在游戏里的位置和现在完全一样，引擎无感。

用法：
  python tools/build_module.py --plan                # 只打印划分与文件状态，不动文件
  python tools/build_module.py --check               # 对比 src 与 mod，报告差异
  python tools/build_module.py --module=religion     # 把该模块的 src 同步到 mod
  python tools/build_module.py --all                 # 全部同步
  python tools/build_module.py --migrate=religion    # git mv：把 mod 下的文件搬进 src
                                                     # （只在首次建立源码树时用一次）

--migrate 会把 mod/<路径> 用 git mv 移到 src/<模块>/<路径>，并提醒你是否要把
产物路径加进 .gitignore。不加也能跑，只是 git 里会有两份相同的文件。
"""

import argparse
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULES_JSON = os.path.join(ROOT, "data", "modules.json")
SRC = os.path.join(ROOT, "src")
MOD = os.path.join(ROOT, "mod")

sys.path.insert(0, os.path.join(ROOT, "tools"))
from eu4_bytes import encode_marked  # noqa: E402


def _source_bytes(path):
    """读源码；.txt 里 `«中文»` 编成 EU4 双字节字节（history/define_ruler 名字不走 loc）。"""
    with open(path, "rb") as f:
        data = f.read()
    if path.endswith(".txt"):
        return encode_marked(data)
    return data


def load_modules():
    with open(MODULES_JSON, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return data["modules"]


def src_path(module, rel):
    return os.path.join(SRC, module, rel)


def mod_path(rel):
    return os.path.join(MOD, rel)


def cmd_plan(modules):
    total = 0
    print("模块划分（来源 data/modules.json）\n")
    for name, mod in modules.items():
        files = mod["files"]
        total += len(files)
        have_src = sum(1 for f in files if os.path.exists(src_path(name, f)))
        print(f"  {name:<12} {len(files):>3} 文件   源码已在 src/: {have_src}")
        print(f"               {mod['desc']}")
        for f in files:
            s = src_path(name, f)
            m = mod_path(f)
            if os.path.exists(s) and os.path.exists(m):
                same = _same_bytes(s, m)
                mark = "同" if same else "★ 不一致"
            elif os.path.exists(s):
                mark = "仅 src"
            elif os.path.exists(m):
                mark = "仅 mod"
            else:
                mark = "!! 都不存在"
            print(f"      [{mark:<6}] {f}")
        print()
    print(f"合计 {total} 个文件。")


def _same_bytes(a, b):
    if os.path.getsize(a) != os.path.getsize(b):
        return False
    with open(a, "rb") as fa, open(b, "rb") as fb:
        while True:
            ca = fa.read(65536)
            cb = fb.read(65536)
            if ca != cb:
                return False
            if not ca:
                return True


def _same_src_product(src, product):
    """源码（经编码变换）与产物是否一致。"""
    data = _source_bytes(src)
    if os.path.getsize(product) != len(data):
        return False
    with open(product, "rb") as fb:
        return fb.read() == data


def cmd_check(modules):
    bad = 0
    for name, mod in modules.items():
        for f in mod["files"]:
            s, m = src_path(name, f), mod_path(f)
            if not os.path.exists(s):
                print(f"缺少源码: src/{name}/{f}")
                bad += 1
                continue
            if not os.path.exists(m):
                print(f"缺少产物: mod/{f}（跑 --module={name}）")
                bad += 1
                continue
            if not _same_src_product(s, m):
                print(f"不一致: {f}（跑 --module={name}）")
                bad += 1
    if bad == 0:
        print("全部一致。")
        return 0
    print(f"\n{bad} 处需要处理。")
    return 1


def _sync_one(module, rel, dry=False):
    s, m = src_path(module, rel), mod_path(rel)
    if not os.path.exists(s):
        print(f"  跳过（无源码）: src/{module}/{rel}")
        return False
    if os.path.exists(m) and _same_src_product(s, m):
        return False
    if dry:
        print(f"  将写入: mod/{rel}")
        return True
    os.makedirs(os.path.dirname(m), exist_ok=True)
    tmp = m + ".tmp"
    with open(tmp, "wb") as fo:
        fo.write(_source_bytes(s))
    os.replace(tmp, m)
    print(f"  写入: mod/{rel}")
    return True


def cmd_sync(modules, names, dry=False):
    for name in names:
        if name not in modules:
            print(f"未知模块: {name}")
            return 2
        print(f"[{name}] {modules[name]['desc']}")
        changed = 0
        for f in modules[name]["files"]:
            if _sync_one(name, f, dry):
                changed += 1
        print(f"  变更 {changed} 个\n")
    return 0


def cmd_migrate(modules, name):
    if name not in modules:
        print(f"未知模块: {name}")
        return 2
    moved = 0
    for f in modules[name]["files"]:
        m, s = mod_path(f), src_path(name, f)
        if os.path.exists(s):
            print(f"  已在 src，跳过: {f}")
            continue
        if not os.path.exists(m):
            print(f"  !! 两边都没有: {f}")
            continue
        os.makedirs(os.path.dirname(s), exist_ok=True)
        r = subprocess.run(["git", "mv", m, s], cwd=ROOT,
                           capture_output=True, text=True)
        if r.returncode != 0:
            print(f"  git mv 失败，改用复制: {f}\n    {r.stderr.strip()}")
            shutil.copyfile(m, s)
            os.remove(m)
        print(f"  搬入 src: src/{name}/{f}")
        moved += 1
    print(f"\n共搬 {moved} 个文件。")
    print("提醒：产物路径仍在 git 里会出现两份。要把 mod/ 下这些路径加进 .gitignore，")
    print("      或者接受两份并存（--check 会报「不一致」，反而成了漏改的提醒）。")
    return 0


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--module", default=None)
    ap.add_argument("--migrate", default=None)
    a = ap.parse_args()

    modules = load_modules()

    if a.plan:
        cmd_plan(modules)
        return 0
    if a.check:
        return cmd_check(modules)
    if a.migrate:
        return cmd_migrate(modules, a.migrate)
    if a.all:
        return cmd_sync(modules, list(modules.keys()), a.dry_run)
    if a.module:
        return cmd_sync(modules, a.module.split(","), a.dry_run)

    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
