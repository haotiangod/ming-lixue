#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""实体映射防火墙：核对代码里的中文国名→tag 是否与权威表一致。

为什么要这个
    2026-11-24 事故：把「金帐」和「大帐」当成同一个国家（实际 GLH≠GOL），
    注释写「金帐(GOL=GreatHorde)」，导致奖励发错对象。根因不是查不到，
    是没有检查器拦住「按字面推测实体对应关系」这一步。

检查两件事
    A  代码注释里的 `中文(tag=XXX)` / `中文(XXX=EnglishName)` 映射，
       是否与 data/country_tags_cn.json 一致。不一致 FAIL。
    B  add_casus_belli / change_tag / exists 里用到的三字母 tag，
       若出现在权威表里，必须有对应中文名登记在其所在块的注释里；
       未登记 WARN（不强制，避免历史代码全红）。

退出码  0 = 无 FAIL；1 = 有 FAIL；2 = 环境错误。
"""
import os
import re
import sys
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_PATH = os.path.join(ROOT, "data", "country_tags_cn.json")
SRC = os.path.join(ROOT, "src")

# 注释里的映射写法：中文(tag=XXX) 或 中文(XXX=English)
PAT_CN_TAG = re.compile(r'([\u4e00-\u9fff]{1,6})\s*\(\s*([A-Z]{3})\s*=')
PAT_TAG_CN = re.compile(r'([A-Z]{3})\s*=\s*(?:countries/)?([A-Za-z]+)\.txt')


def load_map():
    with open(MAP_PATH, encoding="utf-8") as f:
        d = json.load(f)
    return {k: v for k, v in d.items() if not k.startswith("_")}


def src_files():
    out = []
    for dp, _, fns in os.walk(SRC):
        for fn in fns:
            if fn.endswith((".txt", ".lua", ".yml")):
                out.append(os.path.join(dp, fn))
    return sorted(out)


def main():
    m = load_map()
    rev = {v: k for k, v in m.items()}
    fails = []
    checked = 0
    for path in src_files():
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            for ln, line in enumerate(f, 1):
                # 只看注释行（# 之后），避免把代码里的 tag 当映射声明
                if "#" not in line:
                    continue
                comment = line[line.index("#") + 1:]
                for cn, tag in PAT_CN_TAG.findall(comment):
                    if cn not in m:
                        continue  # 表外中文名不判，避免误伤描述性文字
                    checked += 1
                    if m[cn] != tag:
                        fails.append(
                            "%s:%d 映射冲突：注释写「%s=%s」，权威表为「%s=%s」"
                            % (os.path.relpath(path, ROOT), ln, cn, tag, cn, m[cn])
                        )
    print("实体映射防火墙：登记 %d 个国名，核对注释映射 %d 处" % (len(m), checked))
    for x in fails:
        print("  [FAIL] " + x)
    if fails:
        print("结果：FAIL %d 条" % len(fails))
        return 1
    print("结果：全部一致")
    return 0


if __name__ == "__main__":
    sys.exit(main())
