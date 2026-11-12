#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把原版与参考 mod 的相关文件镜像到 _local/ref/，供深读。

仓库里只存索引与摘录（见 ref/README.md），需要看完整代码时跑这个脚本。
镜像目录已进 .gitignore，不会污染仓库。

用法：
    python tools/mirror_ref.py            # 全部镜像
    python tools/mirror_ref.py game       # 只镜像原版
    python tools/mirror_ref.py mods       # 只镜像参考 mod

环境变量：
    EU4_DIR      游戏根目录（默认自动探测 Steam 安装路径）
    EU4_MOD_DIR  mod 根目录（默认 Documents 下的）
"""

import os
import sys
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "_local" / "ref"

# 路径一律从环境变量取，缺省只用 Steam / Paradox 的**标准安装位**，不写死任何本机用户名。
#   set EU4_DIR=D:\Games\Europa Universalis IV      （游戏目录）
#   set EU4_WORKSHOP_DIR=D:\Steam\workshop\content\236850
#   set EU4_MOD_DIR=...\Documents\Paradox Interactive\Europa Universalis IV\mod
_STEAM = Path(os.environ.get("STEAM_DIR", r"C:/Program Files (x86)/Steam"))
DEFAULT_GAME = Path(os.environ.get("EU4_DIR", _STEAM / "steamapps/common/Europa Universalis IV"))
WORKSHOP = Path(os.environ.get("EU4_WORKSHOP_DIR", _STEAM / "steamapps/workshop/content/236850"))
DEFAULT_MOD = Path(
    os.environ.get(
        "EU4_MOD_DIR",
        Path.home() / "Documents/Paradox Interactive/Europa Universalis IV/mod",
    )
)


def read_list(path):
    """读清单：一行一个，去掉注释与空行。"""
    if not path.exists():
        print("  [跳过] 清单不存在: %s" % path)
        return []
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        items.append(line)
    return items


def mirror(root, patterns, dest_root, label):
    copied = 0
    missed = []
    for pat in patterns:
        hits = sorted(root.glob(pat))
        if not hits:
            missed.append(pat)
            continue
        for src in hits:
            if not src.is_file():
                continue
            rel = src.relative_to(root)
            dst = dest_root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
    print("  %s: 复制 %d 个文件" % (label, copied))
    if missed:
        print("  %s: 未命中 %d 条：" % (label, len(missed)))
        for m in missed:
            print("    - %s" % m)
    return copied


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"

    game = Path(os.environ.get("EU4_DIR", DEFAULT_GAME))
    mod_dir = Path(os.environ.get("EU4_MOD_DIR", DEFAULT_MOD))

    total = 0

    if which in ("all", "game"):
        print("原版：%s" % game)
        if not game.exists():
            print("  [错误] 原版目录不存在，设 EU4_DIR 环境变量")
        else:
            pats = read_list(REPO / "ref" / "game" / "mirror-list.txt")
            total += mirror(game, pats, OUT / "game", "game")

    if which in ("all", "mods"):
        print("参考 mod：%s" % WORKSHOP)
        plist = read_list(REPO / "ref" / "mods" / "mirror-list.txt")
        if not WORKSHOP.exists():
            print("  [错误] workshop 目录不存在")
        else:
            for entry in plist:
                # 格式：<workshop id> | <相对路径>
                if "|" not in entry:
                    continue
                mid, rel = [x.strip() for x in entry.split("|", 1)]
                mroot = WORKSHOP / mid
                if not mroot.exists():
                    print("  [跳过] mod %s 未安装" % mid)
                    continue
                total += mirror(mroot, [rel], OUT / "mods" / mid, "mods/%s" % mid)

    print("完成：共 %d 个文件 → %s" % (total, OUT))
    print("提示：这个目录不进 git，删掉重跑即可恢复。")


if __name__ == "__main__":
    main()
