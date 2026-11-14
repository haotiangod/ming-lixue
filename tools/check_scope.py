#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
范围对账 / 授权检查（2026-11-14 立，用户拍板方案 A+C；见 docs/DECISIONS.md D-0047）

把「只做被点名的」从文字约束变成提交前可执行的确定性检查。
本脚本不判断用户意图，只做三件机械的事：
  1. 列出本次 diff（含未跟踪文件）涉及的文件与增删行；
  2. 与 --allow 给出的「本轮点名文件清单」比对，超出即失败；
  3. 扫描 commit message 的缺陷断言词，缺 [核查] 痕迹即失败。

用法：
  python tools/check_scope.py --check --allow src/foo.txt --allow src/bar.txt
  python tools/check_scope.py --check --allow-file .git/scope_allow.txt --msg-file .git/COMMIT_EDITMSG
  python tools/check_scope.py --self-test
  python tools/check_scope.py --install-hook      # 仅生成 hook 文件，需显式调用才发生

退出码：0 通过 / 1 有未授权改动或断言无核查痕迹 / 2 未提供授权清单 / 3 git 出错

注意：--install-hook 会改变所有会话的提交行为（含并行开发线），
      按「顺手发现只报告」原则，本轮不自动安装，由用户另起指令决定。
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from typing import Dict, List, Optional, Sequence, Tuple

# 断言触发词（与 DEEPSEEK.md §1 同步）。命中即要求 commit message 带 [核查] 三次证据。
# 用户 2026-11-14 23:40：「凡涉及『不存在』『做不到』等断言词，必须复查三次拿证据才能交付。」
ASSERT_WORDS = (
    "bug", "写错", "不存在", "没有", "原版没有", "静默无效", "缺陷", "应该改成",
    "做不到", "做不了", "找不到", "查不到", "无此物", "不生效", "引擎不支持", "不渲染",
)
CHECK_MARK = "[核查]"
KEY_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_.]*)\s*=")

Entry = Tuple[str, str]  # ("+"|"-", 内容)
Files = Dict[str, List[Entry]]


def norm(path: str) -> str:
    p = path.strip().replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    return p.lstrip("/")


def parse_diff(text: str) -> Files:
    """解析 git diff --unified=0 输出；只取文件名与增删行，不猜行号。"""
    files: Files = {}
    cur: Optional[str] = None
    for line in text.splitlines():
        if line.startswith("diff --git "):
            m = re.match(r"diff --git a/(.+?) b/(.+)$", line)
            cur = m.group(2).strip() if m else None
            if cur:
                files.setdefault(norm(cur), [])
        elif line.startswith(("+++ ", "--- ", "@@", "index ", "new file",
                              "deleted file", "similarity ", "rename ", "Binary ")):
            continue
        elif cur and line[:1] in ("+", "-"):
            files[norm(cur)].append((line[0], line[1:]))
    return files


def new_keys(entries: Sequence[Entry]) -> List[str]:
    """同一文件里「新增但没被删掉的键名」——可能是改名，只报告不判违规。"""
    removed = {m.group(1) for sign, text in entries if sign == "-"
               for m in [KEY_RE.match(text)] if m}
    added = {m.group(1) for sign, text in entries if sign == "+"
             for m in [KEY_RE.match(text)] if m}
    return sorted(added - removed)


def assertion_hits(msg: str) -> List[str]:
    if not msg or CHECK_MARK in msg:
        return []
    low = msg.lower()
    return [w for w in ASSERT_WORDS if w.lower() in low]


def evaluate(files: Files, allow: Sequence[str], msg: str = "") -> Tuple[int, List[str]]:
    """纯函数：返回 (退出码, 报告行)。self-test 直接调它，不依赖 git。"""
    report: List[str] = []
    if not allow:
        return 2, ["未提供本轮授权文件清单（--allow / --allow-file）；拒绝在无穷尽范围下通过"]

    allow_set = {norm(a) for a in allow}
    unauthorized: List[str] = []
    for path in sorted(files):
        entries = files[path]
        adds = sum(1 for sign, _ in entries if sign == "+")
        dels = sum(1 for sign, _ in entries if sign == "-")
        nk = new_keys(entries)
        ok = path in allow_set
        if not ok:
            unauthorized.append(path)
        report.append(
            "  [%s] %s  +%d/-%d%s" % (
                "OK" if ok else "未授权", path, adds, dels,
                ("  新键名: " + ", ".join(nk[:6])) if nk else "",
            )
        )

    hits = assertion_hits(msg)
    if hits:
        report.append(
            "  [断言无核查痕迹] commit message 触发: %s；"
            "需在 message 内补 %s 并附三次可复现核查证据（全库先例 / 实测 / 证伪），"
            "否则拒绝（见 DEEPSEEK.md）" % (", ".join(hits), CHECK_MARK)
        )

    return (1, report) if (unauthorized or hits) else (0, report)


def repo_root(cwd: Optional[str]) -> str:
    p = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=cwd,
                       capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "replace").strip())
    return p.stdout.decode("utf-8", "replace").strip()


def collect(cwd: str) -> Files:
    parts = []
    for args in (["diff", "--cached", "--unified=0", "--no-color"],
                 ["diff", "--unified=0", "--no-color"]):
        p = subprocess.run(["git"] + args, cwd=cwd, capture_output=True)
        if p.returncode != 0:
            raise RuntimeError(p.stderr.decode("utf-8", "replace").strip())
        parts.append(p.stdout.decode("utf-8", "replace"))
    files = parse_diff("".join(parts))
    p = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"],
                       cwd=cwd, capture_output=True)
    if p.returncode == 0:
        for line in p.stdout.decode("utf-8", "replace").splitlines():
            if line.strip():
                files.setdefault(norm(line), [])
    return files


def read_text(path: str) -> str:
    with open(path, "rb") as f:
        return f.read().decode("utf-8-sig", "replace")


def install_hook(root: str) -> int:
    hook_dir = os.path.join(root, ".git", "hooks")
    if not os.path.isdir(hook_dir):
        print("找不到 .git/hooks：", hook_dir)
        return 3
    path = os.path.join(hook_dir, "commit-msg")
    content = (
        "#!/bin/sh\n"
        "# generated by tools/check_scope.py --install-hook\n"
        "# $1 = commit message file; .git/scope_allow.txt = 本轮点名文件清单\n"
        "python tools/check_scope.py --check --allow-file .git/scope_allow.txt "
        "--msg-file \"$1\" || exit 1\n"
    )
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("已生成", path)
    print("需自行准备 .git/scope_allow.txt（每行一个本轮点名的文件路径）。")
    return 0


def run_self_test() -> int:
    sample = """diff --git a/src/a.txt b/src/a.txt
--- a/src/a.txt
+++ b/src/a.txt
@@ -1 +1 @@
-old_key = 1
+new_key = 2
diff --git a/src/b.txt b/src/b.txt
--- a/src/b.txt
+++ b/src/b.txt
@@ -0,0 +1 @@
+x = 1
"""
    files = parse_diff(sample)
    cases: List[Tuple[str, bool]] = []
    code, _ = evaluate(files, ["src/a.txt", "src/b.txt"], "")
    cases.append(("正常：全部授权 → 0", code == 0))
    code, rep = evaluate(files, ["src/a.txt"], "")
    cases.append(("漏报检查：b.txt 未授权 → 1", code == 1 and any("未授权" in r for r in rep)))
    code, _ = evaluate(files, [], "")
    cases.append(("无授权清单 → 2", code == 2))
    code, _ = evaluate({"src/a.txt": [("+", "x = 1")]}, ["src/a.txt"], "修复了一个 bug")
    cases.append(("断言无 [核查] → 1", code == 1))
    code, _ = evaluate({"src/a.txt": [("+", "x = 1")]}, ["src/a.txt"],
                       "修复了一个 bug [核查] 全库/实测/证伪 + 意图四项")
    cases.append(("假阳性检查：带 [核查] → 0", code == 0))
    code, _ = evaluate({}, ["src/a.txt"], "")
    cases.append(("空 diff → 0", code == 0))
    code, _ = evaluate({"src/a.txt": [("+", "x = 1")]}, ["src/a.txt"], "这个效果做不到")
    cases.append(("新增触发词「做不到」无 [核查] → 1", code == 1))
    code, _ = evaluate({"src/a.txt": [("+", "x = 1")]}, ["src/a.txt"],
                       "这个效果做不到 [核查] 全库/实测/证伪")
    cases.append(("新增触发词带 [核查] → 0", code == 0))
    _, rep = evaluate({"src/a.txt": [("-", "a = 1"), ("+", "b = 2")]},
                      ["src/a.txt"], "")
    cases.append(("新键名只报告不阻断", any("新键名" in r for r in rep)))
    cases.append(("diff 解析命中两个文件", set(files) == {"src/a.txt", "src/b.txt"}))

    for name, ok in cases:
        print(("PASS  " if ok else "FAIL  ") + name)
    passed = sum(1 for _, ok in cases if ok)
    print("self-test: %d/%d 通过" % (passed, len(cases)))
    return 0 if passed == len(cases) else 1


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="范围对账 / 授权检查")
    ap.add_argument("--check", action="store_true", help="检查工作区 diff 与授权清单")
    ap.add_argument("--allow", action="append", default=[], help="本轮点名的文件，可重复")
    ap.add_argument("--allow-file", help="授权清单文件，每行一个路径")
    ap.add_argument("--msg", default="", help="commit message 文本")
    ap.add_argument("--msg-file", help="commit message 文件")
    ap.add_argument("--self-test", action="store_true", help="跑内置确定性用例")
    ap.add_argument("--install-hook", action="store_true", help="生成 commit-msg hook（不自动启用）")
    ap.add_argument("--cwd", help="仓库根目录，默认自动探测")
    a = ap.parse_args(argv)

    if a.self_test:
        return run_self_test()

    try:
        root = a.cwd or repo_root(a.cwd)
    except RuntimeError as e:
        print("git 出错:", e)
        return 3

    if a.install_hook:
        return install_hook(root)
    if not a.check:
        ap.print_help()
        return 0

    try:
        files = collect(root)
    except RuntimeError as e:
        print("git 出错:", e)
        return 3

    allow = list(a.allow)
    if a.allow_file and os.path.isfile(a.allow_file):
        allow += [line.strip() for line in read_text(a.allow_file).splitlines()
                  if line.strip() and not line.lstrip().startswith("#")]

    msg = a.msg or ""
    if a.msg_file and os.path.isfile(a.msg_file):
        msg += read_text(a.msg_file)

    code, report = evaluate(files, allow, msg)
    print("范围对账（%d 个文件，%d 项授权）" % (len(files), len(allow)))
    print("\n".join(report) if report else "  (无改动)")
    if code == 2:
        print("结果：拒绝通过 —— 未提供授权清单")
    elif code == 1:
        print("结果：拒绝通过 —— 存在未授权改动或未核查的缺陷断言")
    else:
        print("结果：通过")
    return code


if __name__ == "__main__":
    sys.exit(main())
