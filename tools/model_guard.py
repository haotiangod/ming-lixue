#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调用侧模型判定 + 约束注入（2026-11-14 立，用户拍板「A+B 组合，不赌模型自觉，强制流程加复合交接」）

背景：
  模型没有可靠的自我身份感知（deepseek 不知道自己叫 deepseek，claude 却知道自己叫 claude），
  所以「让 deepseek 自己读到 DEEPSEEK.md」这条路不可靠。可靠的是两层：
    A. 仓库侧：DEEPSEEK.md 已列入 AGENTS.md §0 的通用必读清单，任何模型进来都强制读；
    B. 调用侧：本脚本由「知道这次调的是哪个模型」的调用方执行，在组装 system prompt 时
       按模型名显式注入约束，不依赖模型自觉。

用法（纯函数 + 自测，无副作用）：
  from model_guard import system_prompt_for
  system_prompt_for(model="deepseek-chat", base="...")   -> 追加 DEEPSEEK 约束段
  system_prompt_for(model="claude-3-5-sonnet", base="...") -> 原样返回 base

命令行：
  python tools/model_guard.py --self-test
  python tools/model_guard.py --model deepseek-chat --show    # 打印注入后的约束段
"""

from __future__ import annotations

import argparse
import os
import sys

# 命中即视为 deepseek 工作流，需要注入 DEEPSEEK 约束。
DEEPSEEK_MARKERS = ("deepseek", "deep-seek", "ds-", "deepseek-chat", "deepseek-reasoner")

# 注入的约束段：只做「强制读 DEEPSEEK.md + 触发词三次核查」这一件事，不重复 AGENTS.md 全文。
DEEPSEEK_INJECT = (
    "[强制约束 · deepseek 工作流] 你是 deepseek 工作流模型。开工前必须逐字读仓库根目录 "
    "DEEPSEEK.md（通用必读文件）。凡命中其中的断言触发词（不存在／做不到／查不到／找不到／"
    "写错了／bug／缺陷／引擎不支持等），必须先做三次独立核查（全库先例／实测／证伪）、"
    "拿到三条可复现命令 + 原始输出，才允许写结论；拿不出证据只许写「待查」，禁止写成陈述句。"
    "否定性断言禁止由一次未命中的搜索直接得出。\n"
)


def is_deepseek(model: str) -> bool:
    """按模型名判定是否 deepseek 工作流。名字为空或无法判定时，宁可注入（保守，多读无害）。"""
    if not model:
        return True  # 未知模型，保守注入，避免漏约束
    low = model.lower()
    return any(m in low for m in DEEPSEEK_MARKERS)


def system_prompt_for(model: str, base: str = "") -> str:
    """返回组装后的 system prompt：deepseek 追加约束段，其余原样返回。"""
    if is_deepseek(model):
        return (base + "\n\n" if base else "") + DEEPSEEK_INJECT
    return base


def run_self_test() -> int:
    cases = [
        ("deepseek-chat 注入", "DEEPSEEK.md" in system_prompt_for("deepseek-chat", "")),
        ("deepseek-reasoner 注入", "DEEPSEEK.md" in system_prompt_for("deepseek-reasoner", "")),
        ("claude 不注入", "DEEPSEEK.md" not in system_prompt_for("claude-3-5-sonnet", "")),
        ("gpt 不注入", "DEEPSEEK.md" not in system_prompt_for("gpt-4o", "")),
        ("空模型保守注入", "DEEPSEEK.md" in system_prompt_for("", "")),
        ("base 原样保留（非 deepseek）", system_prompt_for("claude", "BASE") == "BASE"),
        ("deepseek 保留 base", system_prompt_for("deepseek", "BASE").startswith("BASE")),
    ]
    ok = True
    for name, passed in cases:
        print(("PASS  " if passed else "FAIL  ") + name)
        ok = ok and passed
    print("self-test: %d/%d 通过" % (sum(1 for _, p in cases if p), len(cases)))
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="调用侧模型判定 + 约束注入")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--model", default="", help="模型名")
    ap.add_argument("--show", action="store_true", help="打印注入后的 system prompt")
    a = ap.parse_args(argv)
    if a.self_test:
        return run_self_test()
    if a.show:
        sys.stdout.write(system_prompt_for(a.model, ""))
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
