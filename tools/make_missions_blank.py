#!/usr/bin/env python3
"""生成「清空原版中国任务树」的覆盖文件。

做法：整份复制原版任务树，只给大明（MNG）能看到的 series 的 potential 里
加一条 `NOT = { tag = MNG }`。其余国家、其余 series 一律原样，不碰。

为什么不是「把文件删空」：
  1. 原版 mission 之间有 required_missions 交叉引用，删掉一半会留下悬空引用
  2. chinese_kingdoms_* 是给分裂中国的诸侯用的，删了大明之外的国家也没任务
  3. 整份复制 + 加一条排除，是社区已在用的做法（大明·经纬万邦就这么干）

为什么用脚本而不是直接改：
  1. 原版更新后重跑一次即可
  2. 7480 行手改，改错一行要跑一次游戏才发现

用法：
    python tools/make_missions_blank.py
    EU4_DIR="D:/Steam/.../Europa Universalis IV" python tools/make_missions_blank.py
"""
import io
import os
import re
import sys

# 要考虑的 series 前缀：MNG 会看到的所有原版中国任务
TARGET_PREFIX = ("ming_missions_",)
# Chinese_Missions.txt（无 Domination DLC 时启用）里是 chinese_missions_1/2，大明也会看到
LEGACY_SERIES = ("chinese_missions_1", "chinese_missions_2")

DEFAULT_EU4 = r"C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis IV"

FILES = [
    ("missions/Chinese_Missions.txt", LEGACY_SERIES),
    ("missions/DOM_Chinese_Missions.txt", TARGET_PREFIX),
]

MARK = "NOT = { tag = MNG }"


def game_dir():
    return os.environ.get("EU4_DIR", DEFAULT_EU4).rstrip("/\\")


def inject(lines, targets):
    """在目标 series 的 potential 块里插入 MARK。返回 (新行列表, 命中名单)."""
    out = []
    hits = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        m = re.match(r"^([a-z_0-9]+)\s*=\s*\{", line)
        is_target = False
        if m:
            name = m.group(1)
            if any(name.startswith(p) for p in targets) or name in targets:
                is_target = True
                cur_name = name

        if not is_target:
            out.append(line)
            i += 1
            continue

        # 进入 series：原样拷贝，直到遇到 potential = {
        series_name = m.group(1)
        out.append(line)
        i += 1
        done = False
        while i < n and not done:
            ln = lines[i]
            if re.match(r"^\s*potential\s*=\s*\{", ln):
                # 找到 potential 块，计算到匹配的 }
                depth = 0
                j = i
                while j < n:
                    code = re.sub(r"#.*$", "", lines[j])
                    depth += code.count("{") - code.count("}")
                    if depth == 0:
                        break
                    j += 1
                # 把 lines[i..j] 原样输出，在末尾 } 之前插 MARK
                indent = re.match(r"^(\s*)", lines[j]).group(1) + "\t"
                for k in range(i, j):
                    out.append(lines[k])
                out.append(f"{indent}{MARK}")
                out.append(lines[j])
                hits.append(series_name)
                i = j + 1
                done = True
                break
            out.append(ln)
            i += 1
            # 遇到下一个 series 说明这个 series 没有 potential（原版不会这样）
            if re.match(r"^[a-z_0-9]+\s*=\s*\{", ln):
                out.pop()
                done = True
                break

    return out, hits


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    gd = game_dir()
    if not os.path.isdir(gd):
        sys.exit(f"找不到游戏目录：{gd}\n可用 EU4_DIR 环境变量指定。")

    total = []
    for rel, targets in FILES:
        src = os.path.join(gd, rel)
        if not os.path.isfile(src):
            print(f"[跳过] 原版没有 {rel}")
            continue
        with io.open(src, encoding="utf-8", errors="replace") as f:
            lines = f.read().split("\n")

        if any(MARK in ln for ln in lines):
            print(f"[警告] {rel} 原版里已含 {MARK}，先确认再说")
            continue

        out, hits = inject(lines, targets)
        dst = os.path.join(root, "mod", rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with io.open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out))
        print(f"[写出] {rel}  {len(out)} 行，命中 {len(hits)} 个 series")
        for h in hits:
            print(f"        - {h}")
        total += hits

    print(f"\n共 {len(total)} 个 series 对大明关闭。")
    if not total:
        sys.exit("一个都没命中，检查 TARGET_PREFIX 是否对得上原版。")


if __name__ == "__main__":
    main()
