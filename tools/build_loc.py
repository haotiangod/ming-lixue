#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量编码 _local/*.yml -> mod/localisation[/replace]/*.yml

为什么要有这个脚本（2026-11-14）：
    以前 loc 编码靠人手跑 `tools/eu4_loc.py encode`，一个文件一次。
    并行开发时（见 docs/PARALLEL-WORK.md）两条线各改各的 loc，
    「谁负责编码」「有没有漏编」全靠记性——这是典型的交接性缺陷。
    本脚本把映射规则写死，一条命令跑完全部，漏不了。

映射规则（按文件名前缀，不按内容）：
    _local/zz_*.yml     -> mod/localisation/zz_*.yml          新增内容，不覆盖原版
    _local/zzzz_*.yml   -> mod/localisation/replace/zzzz_*.yml 覆盖原版同名键（zzzz 排序在最后）
    其它名字 -> 报错退出，避免有人随手起名导致产物落在错误目录。

用法：
    python tools/build_loc.py            # 全部重新编码
    python tools/build_loc.py --check    # 只比对不写；有任何一个产物过期则退出码 1
    python tools/build_loc.py --verify   # 对每个源做「编码→解码」无损自检

退出码：0 全绿；1 有差异 / 自检失败 / 命名不合规。
"""

import glob
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT, "_local")
ENCODER = os.path.join(ROOT, "tools", "eu4_loc.py")


def target_of(src_path):
    """按前缀算产物路径；名字不合规返回 None。"""
    name = os.path.basename(src_path)
    if name.startswith("zzzz_"):
        return os.path.join(ROOT, "mod", "localisation", "replace", name)
    if name.startswith("zz_"):
        return os.path.join(ROOT, "mod", "localisation", name)
    return None


def encode(src, dst):
    r = subprocess.run(
        [sys.executable, ENCODER, "encode", src, dst],
        capture_output=True, text=True,
    )
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("", "--check", "--verify"):
        print("用法: build_loc.py [--check|--verify]")
        return 2

    sources = sorted(glob.glob(os.path.join(SRC_DIR, "*.yml")))
    if not sources:
        print("_local/ 下没有 .yml")
        return 1

    bad_name = []
    missing = []
    stale = []
    wrote = 0
    fail = 0

    for src in sources:
        dst = target_of(src)
        name = os.path.basename(src)
        if dst is None:
            bad_name.append(name)
            continue

        if mode == "--verify":
            r = subprocess.run(
                [sys.executable, ENCODER, "verify", src],
                capture_output=True, text=True,
            )
            ok = r.returncode == 0 and "OK 无损" in (r.stdout + r.stderr)
            print(("  OK   " if ok else "  FAIL ") + name)
            if not ok:
                fail += 1
            continue

        if mode == "--check":
            if not os.path.exists(dst):
                missing.append(name)
                continue
            with tempfile.NamedTemporaryFile(suffix=".yml", delete=False) as tf:
                tmp = tf.name
            try:
                ok, out = encode(src, tmp)
                if not ok:
                    print("  编码失败 " + name + ": " + out)
                    fail += 1
                    continue
                same = open(tmp, "rb").read() == open(dst, "rb").read()
                print(("  OK   " if same else "  过期 ") + name)
                if not same:
                    stale.append(name)
            finally:
                os.unlink(tmp)
            continue

        # 默认：真写
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        ok, out = encode(src, dst)
        print(("  写入 " if ok else "  失败 ") + name + " -> " + os.path.relpath(dst, ROOT))
        if ok:
            wrote += 1
        else:
            print("    " + out)
            fail += 1

    print()
    if bad_name:
        print("命名不合规（须 zz_ 或 zzzz_ 开头）：" + ", ".join(bad_name))
    if missing:
        print("产物缺失：" + ", ".join(missing))
    if stale:
        print("产物过期：" + ", ".join(stale))

    if mode == "--verify":
        print("自检 %d 个文件，失败 %d 个" % (len(sources) - len(bad_name), fail))
    elif mode == "--check":
        print("%d 个源，过期 %d，缺失 %d，失败 %d" % (len(sources), len(stale), len(missing), fail))
    else:
        print("写入 %d 个，失败 %d" % (wrote, fail))

    return 1 if (bad_name or missing or stale or fail) else 0


if __name__ == "__main__":
    sys.exit(main())
