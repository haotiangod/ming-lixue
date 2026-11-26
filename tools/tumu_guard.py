#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""土木线静默守卫。

TUMU-SILENT.flag 存在 = 静默生效：
  任何针对土木线的读取/搜索/合并/重建/提交请求都应被拒绝。
  本脚本只负责报告状态，不代用户解除——解除只能由用户明确命令。

用法：
    python tools/tumu_guard.py            # 查询状态
    python tools/tumu_guard.py --enforce  # 被请求操作土木线时调用：静默中则 exit 2
"""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAG = os.path.join(HERE, "TUMU-SILENT.flag")


def main():
    active = os.path.exists(FLAG)
    if "--enforce" in sys.argv:
        if active:
            print("拒绝：土木线静默令生效中（TUMU-SILENT.flag 存在）。")
            print("只有用户明确命令解除后，才可操作土木线。")
            return 2
        print("允许：静默标记不存在。")
        return 0
    print("土木线静默令：" + ("生效中" if active else "未生效"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
