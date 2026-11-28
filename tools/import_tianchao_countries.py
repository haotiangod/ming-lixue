#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""平移天朝日不落(1728520255)里「原版已存在」的 41 个国家中文名池到我们 mod。

用户 2026-11-28 指令：「顾问和配偶都要修复，成功走汉化，且姓在前」，
并选择「只平移 41 个原版国家中文版」——目的是让联姻配偶（如截图「香君·韩」，
来自 Korea.txt 名池）显示中文且姓在前，同时不引入天朝 438 个自建国家。

做法：
  - 取天朝 common/countries/*.txt 与游戏原版同名的 41 个文件（整文件中文名池，
    monarch_names 中文纯名、leader_names 带 0xBF 姓在前）；
  - 复制到 src/state/common/countries/（源码树），由 build_module.py 同步产物；
  - 自动把 41 个相对路径登记进 data/modules.json 的 state.files（幂等）。

不引入天朝自建国家（原版无同名文件者），不修改任何 country 字段内容。
"""

import json
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EU4 = "C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis IV"
TIANCHAO = "C:/Program Files (x86)/Steam/steamapps/workshop/content/236850/1728520255"
MODULES = os.path.join(ROOT, "data", "modules.json")
SRC_DIR = os.path.join(ROOT, "src", "state", "common", "countries")

REL_PREFIX = "common/countries/"


def txts(d):
    if not os.path.isdir(d):
        return set()
    return {f for f in os.listdir(d) if f.endswith(".txt")}


def main():
    orig = txts(os.path.join(EU4, "common", "countries"))
    tc_dir = os.path.join(TIANCHAO, "common", "countries")
    tc = txts(tc_dir)
    common = sorted(orig & tc)  # 41 个原版已有的国家

    os.makedirs(SRC_DIR, exist_ok=True)
    copied = []
    for fn in common:
        src = os.path.join(tc_dir, fn)
        dst = os.path.join(SRC_DIR, fn)
        shutil.copyfile(src, dst)
        copied.append(REL_PREFIX + fn)

    # 登记 modules.json（幂等）
    with open(MODULES, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    files = data["modules"]["state"]["files"]
    added = 0
    for rel in copied:
        if rel not in files:
            files.append(rel)
            added += 1
    with open(MODULES, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)

    print("平移 %d 个原版国家中文名池（天朝 1728520255）" % len(copied))
    print("  src/state/common/countries/ 已复制 %d 个 .txt" % len(copied))
    print("  modules.json state.files 新增 %d 条（总 %d）" % (added, len(files)))
    print("  未引入天朝自建国家 %d 个" % len(tc - orig))


if __name__ == "__main__":
    main()
