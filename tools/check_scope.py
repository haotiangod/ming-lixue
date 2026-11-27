#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
范围对账 / 授权检查（2026-11-14 立，用户拍板方案 A+C；见 docs/DECISIONS.md D-0047）

把「只做被点名的」从文字约束变成提交前可执行的确定性检查。
本脚本不判断用户意图，只做四件机械的事：
  1. 列出本次 diff（含未跟踪文件）涉及的文件、改动行号与增删行；
  2. 与 --allow 给出的「本轮点名文件清单」比对，超出即失败；
  3. 扫描 commit message 的缺陷断言词，缺 [核查] 痕迹即失败；
  4. 留痕对账（2026-11-16 增补，用户原话「加补丁B+C。继续收紧」）：
     本次 diff 的每个文件，必须在当轮留痕文件 docs/TRACE/<YYYY-MM-DD>.md 里
     以 `文件:行` 出现过，且至少一个改动行落在声明的行区间内，否则失败；
     留痕里带否定性断言时，必须同时出现 核查①/核查②/核查③ 三段，
     且「核查②」之后要附一段代码块（``` 围栏或 4 空格缩进）作为原始输出。

用法：
  python tools/check_scope.py --check --allow src/foo.txt --allow src/bar.txt
  python tools/check_scope.py --check --allow-file .git/scope_allow.txt --msg-file .git/COMMIT_EDITMSG
  python tools/check_scope.py --check --allow X --trace docs/TRACE/2026-11-16.md
  python tools/check_scope.py --check --tier light --allow docs/STYLE.md   # 轻量档（仅文档/数值）
  python tools/check_scope.py --self-test
  python tools/check_scope.py --install-hook      # 仅生成 hook 文件，需显式调用才发生

退出码：0 通过 / 1 有未授权改动、断言无核查痕迹、或留痕缺失/未覆盖改动行 /
        2 未提供授权清单 / 3 git 出错

注意：--install-hook 会改变所有会话的提交行为（含并行开发线），
      按「顺手发现只报告」原则，本轮不自动安装，由用户另起指令决定。

已知残留缺口（不假装封死）：留痕文件与命令输出都由本 agent 书写，
无法 Machines 级防伪。真正的兜底是「命令可复跑」——用户把留痕里的命令
原样跑一遍，结果应一致；写不出可复跑命令的结论，一律按「未验」对待。
"""
from __future__ import annotations

import argparse
import datetime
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

# --- 留痕对账（B+C 补丁，2026-11-16）--------------------------------------
TRACE_DIR = "docs/TRACE"
TRACE_EXEMPT = (TRACE_DIR + "/",)   # 留痕文件自身不要求被自己覆盖，否则死锁
TRACE_MARKS = ("核查①", "核查②", "核查③")
# --- 轻量档（用户 2026-11-17 拍板）------------------------------------------
# 原话：「轻量版豁免断言三行，因为没动逻辑不涉及断言等，但是需要另类说明，
#        即只读用户要求的 xxx 地方，不发散。」
# 语义：只改文档/数值、不写逻辑代码时，豁免「留痕里的断言三行 + 原始输出块」，
#       但保留授权对账与 `文件:行` 覆盖（后者正是「只读用户要求的地方、不发散」的机械证据），
#       并要求留痕里出现 LIGHT_MARK 作为另类说明的钩子。
LIGHT_MARK = "[轻量档]"
LIGHT_CODE_PREFIXES = ("src/", "tools/", "mod/", "data/", "_local/")
# 留痕里的断言词：去掉过于泛化的「没有」（普通叙述里高频，会把正常句子判成断言），
# 其余与 ASSERT_WORDS 一致。真实断言场景由「不存在／不生效／没触发／写错了」覆盖。
TRACE_ASSERT_WORDS = tuple(w for w in ASSERT_WORDS if w != "没有")
# 匹配 `路径:行` 或 `路径:起始-结束`；路径允许字母数字、下划线、点、斜杠、连字符、方括号、中文
TRACE_REF_RE = re.compile(r"([A-Za-z0-9_./\-\[\]\u4e00-\u9fff]+):(\d+)(?:\s*-\s*(\d+))?")
# 原版文件名带空格（如 `MNG - Ming.txt`），上面的字符类匹配不到。
# 允许用引号包住「路径:行」：`"src/state/history/countries/MNG - Ming.txt:178-181"`。
TRACE_REF_QUOTED_RE = re.compile(r'"([^"\n]+?):(\d+)(?:\s*-\s*(\d+))?"')
HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")

Entry = Tuple[str, str]  # ("+"|"-", 内容)
Files = Dict[str, List[Entry]]
LineRanges = Dict[str, List[Tuple[int, int]]]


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


def parse_changed_lines(text: str) -> Dict[str, set]:
    """解析 diff，取「新文件侧被触及的行号」。

    确定性来源：hunk 头 `@@ -a,b +c,d @@` 明确给出新侧起始行 c，
    `--unified=0` 下每个 `+` 行依次占 c, c+1, …。
    纯删除的 hunk 没有 `+` 行，此时把删除点 c 记为被触及行。
    """
    touched: Dict[str, set] = {}
    cur: Optional[str] = None
    new_line = 0
    hunk_start = 0
    hunk_had_plus = True
    for line in text.splitlines():
        if line.startswith("diff --git "):
            m = re.match(r"diff --git a/(.+?) b/(.+)$", line)
            cur = norm(m.group(2).strip()) if m else None
            if cur:
                touched.setdefault(cur, set())
            hunk_had_plus = True
            continue
        m = HUNK_RE.match(line)
        if m:
            if cur and not hunk_had_plus:
                touched[cur].add(hunk_start)
            new_line = int(m.group(1))
            hunk_start = new_line
            hunk_had_plus = False
            continue
        if not cur:
            continue
        if line.startswith("+++ ") or line.startswith("--- "):
            continue   # 文件头不是内容行，别把 "+++ b/x" 当新增行
        if line.startswith("+"):
            touched[cur].add(new_line)
            new_line += 1
            hunk_had_plus = True
        elif line.startswith(" "):
            new_line += 1
        # "-" 行只影响旧文件侧，新侧行号不前移
    if cur and not hunk_had_plus:
        touched[cur].add(hunk_start)
    return touched


def parse_trace(text: str) -> LineRanges:
    """从留痕文本里抽取 `路径:行` / `路径:行-行` 引用。URL（含 ://）与绝对路径丢弃。"""
    refs: LineRanges = {}

    def add(raw: str, a: str, b):
        if "://" in raw or raw.startswith("/"):
            return
        path = norm(raw)
        if path.startswith("./"):
            path = path[2:]
        lo, hi = (int(a), int(b)) if b else (int(a), int(a))
        if hi < lo:
            lo, hi = hi, lo
        refs.setdefault(path, []).append((lo, hi))

    for m in TRACE_REF_QUOTED_RE.finditer(text or ""):
        add(m.group(1), m.group(2), m.group(3))
    for m in TRACE_REF_RE.finditer(text or ""):
        add(m.group(1), m.group(2), m.group(3))
    return refs


def trace_covered(path: str, lines: Sequence[int], refs: LineRanges) -> bool:
    """文件在留痕里出现过、且（已知改动行时）至少一行落在声明区间内。"""
    ranges = refs.get(path)
    if not ranges:
        return False
    if not lines:
        return True
    return any(lo <= ln <= hi for lo, hi in ranges for ln in lines)


def has_raw_output(text: str) -> bool:
    """「核查②」之后 6 行内必须有代码块（``` 围栏或 ≥4 空格缩进）——原始输出的机械近似。"""
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        if "核查②" not in ln:
            continue
        for s in lines[i + 1:i + 7]:
            if s.strip().startswith("```"):
                return True
            if s.startswith("    ") and s.strip():
                return True
    return False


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


def evaluate(files: Files, allow: Sequence[str], msg: str = "",
             trace_text: Optional[str] = None,
             changed_lines: Optional[Dict[str, set]] = None,
             trace_rel: str = "", require_trace: bool = True,
             tier: str = "full") -> Tuple[int, List[str]]:
    """纯函数：返回 (退出码, 报告行)。self-test 直接调它，不依赖 git。

    tier=light（轻量档，用户 2026-11-17 拍板）：
      - 前提：diff 里没有逻辑代码文件（src/tools/mod/data/_local）；有则用完整档；
      - 豁免：留痕里出现断言词时不再强制 核查①/②/③ 三段 + 原始输出块；
      - 保留：授权对账（--allow）与 `文件:行` 覆盖（"只读用户要求的地方、不发散"的机械证据）；
      - 新增：留痕须出现 LIGHT_MARK 另类说明，否则不得用轻量档蒙混。
    """
    report: List[str] = []
    if not allow:
        return 2, ["未提供本轮授权文件清单（--allow / --allow-file）；拒绝在无穷尽范围下通过"]
    if tier not in ("full", "light"):
        return 2, ["--tier 只接受 full / light；收到 %r" % tier]
    if tier == "light":
        code_hits = [p for p in files if p.startswith(LIGHT_CODE_PREFIXES)]
        if code_hits:
            return 2, [
                "轻量档（--tier light）只用于文档/数值改动，本轮 diff 含逻辑代码文件：%s；"
                "请改用完整档（默认）并补齐断言三行" % ", ".join(sorted(code_hits))]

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

    # --- 留痕对账（C）-----------------------------------------------------
    bad_trace: List[str] = []
    if require_trace and files:
        label = trace_rel or (TRACE_DIR + "/<YYYY-MM-DD>.md")
        if trace_text is None:
            bad_trace.append(
                "  [留痕缺失] 找不到当轮留痕文件 %s；先写 `文件:行` 与核查痕迹再提交" % label)
        else:
            refs = parse_trace(trace_text)
            for path in sorted(files):
                if any(path.startswith(p) for p in TRACE_EXEMPT):
                    continue
                lines = set((changed_lines or {}).get(path, ()))
                if not trace_covered(path, lines, refs):
                    bad_trace.append(
                        "  [留痕未覆盖] %s 改动行 %s 未出现在 %s 的 `文件:行` 引用里" % (
                            path,
                            ("%d-%d" % (min(lines), max(lines))) if lines else "（未知）",
                            label,
                        )
                    )
            if tier == "light":
                # 轻量档：豁免断言三行，但需要另类说明（"只读用户要求的 xxx，不发散"）。
                # 文件:行 覆盖已在上面照常判定——那正是"只读用户要求的地方"的机械证据。
                if LIGHT_MARK not in (trace_text or ""):
                    bad_trace.append(
                        "  [轻量档缺另类说明] 轻量档须在留痕里写 `%s` 段，"
                        "声明本轮只读用户点名的哪些文件、未发散读其它内容" % LIGHT_MARK)
            else:
                t_hits = [w for w in TRACE_ASSERT_WORDS if w in trace_text]
                if t_hits:
                    missing = [m for m in TRACE_MARKS if m not in trace_text]
                    if missing:
                        bad_trace.append(
                            "  [留痕断言缺核查行] 留痕里出现断言词 %s，缺 %s" % (
                                ", ".join(t_hits), "、".join(missing)))
                    elif not has_raw_output(trace_text):
                        bad_trace.append(
                            "  [留痕缺原始输出] 「核查②」后 6 行内没有代码块（``` 或 4 空格缩进）；"
                            "禁止只写「查过了」「已确认」这类转述")
    report.extend(bad_trace)

    return (1, report) if (unauthorized or hits or bad_trace) else (0, report)


def repo_root(cwd: Optional[str]) -> str:
    p = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=cwd,
                       capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "replace").strip())
    return p.stdout.decode("utf-8", "replace").strip()


def collect(cwd: str) -> Tuple[Files, Dict[str, set]]:
    parts = []
    for args in (["diff", "--cached", "--unified=0", "--no-color"],
                 ["diff", "--unified=0", "--no-color"]):
        p = subprocess.run(["git"] + args, cwd=cwd, capture_output=True)
        if p.returncode != 0:
            raise RuntimeError(p.stderr.decode("utf-8", "replace").strip())
        parts.append(p.stdout.decode("utf-8", "replace"))
    text = "".join(parts)
    files = parse_diff(text)
    changed = parse_changed_lines(text)
    p = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"],
                       cwd=cwd, capture_output=True)
    if p.returncode == 0:
        for line in p.stdout.decode("utf-8", "replace").splitlines():
            if line.strip():
                key = norm(line)
                files.setdefault(key, [])
                changed.setdefault(key, set())   # 新文件没有可比行号，只查文件是否被留痕引用
    return files, changed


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

    # --- 原有：授权对账 + commit message 断言 -----------------------------
    code, _ = evaluate(files, ["src/a.txt", "src/b.txt"], "", require_trace=False)
    cases.append(("正常：全部授权 → 0", code == 0))
    code, rep = evaluate(files, ["src/a.txt"], "", require_trace=False)
    cases.append(("漏报检查：b.txt 未授权 → 1", code == 1 and any("未授权" in r for r in rep)))
    code, _ = evaluate(files, [], "", require_trace=False)
    cases.append(("无授权清单 → 2", code == 2))
    code, _ = evaluate({"src/a.txt": [("+", "x = 1")]}, ["src/a.txt"], "修复了一个 bug",
                       require_trace=False)
    cases.append(("断言无 [核查] → 1", code == 1))
    code, _ = evaluate({"src/a.txt": [("+", "x = 1")]}, ["src/a.txt"],
                       "修复了一个 bug [核查] 全库/实测/证伪 + 意图四项", require_trace=False)
    cases.append(("假阳性检查：带 [核查] → 0", code == 0))
    code, _ = evaluate({}, ["src/a.txt"], "")
    cases.append(("空 diff → 0（无改动时要求留痕也不误报）", code == 0))
    code, _ = evaluate({"src/a.txt": [("+", "x = 1")]}, ["src/a.txt"], "这个效果做不到",
                       require_trace=False)
    cases.append(("触发词「做不到」无 [核查] → 1", code == 1))
    code, _ = evaluate({"src/a.txt": [("+", "x = 1")]}, ["src/a.txt"],
                       "这个效果做不到 [核查] 全库/实测/证伪", require_trace=False)
    cases.append(("触发词带 [核查] → 0", code == 0))
    _, rep = evaluate({"src/a.txt": [("-", "a = 1"), ("+", "b = 2")]},
                      ["src/a.txt"], "", require_trace=False)
    cases.append(("新键名只报告不阻断", any("新键名" in r for r in rep)))
    cases.append(("diff 解析命中两个文件", set(files) == {"src/a.txt", "src/b.txt"}))

    # --- 新增：改动行号解析（C 的前置） -----------------------------------
    lsample = """diff --git a/src/c.txt b/src/c.txt
--- a/src/c.txt
+++ b/src/c.txt
@@ -10,0 +11,2 @@
+x = 1
+y = 2
@@ -30 +31,0 @@
-z = 3
"""
    touched = parse_changed_lines(lsample)
    cases.append(("改动行号：新增取新侧行、纯删取删除点",
                  touched.get("src/c.txt") == {11, 12, 31}))
    cases.append(("改动行号：文件头 +++ 不被当成新增行",
                  11 in touched.get("src/c.txt", set())
                  and 1 not in touched.get("src/c.txt", set())))

    # --- 新增：留痕对账（C） ---------------------------------------------
    one = {"src/a.txt": [("+", "x = 1")]}
    lines = {"src/a.txt": {1}}
    code, rep = evaluate(one, ["src/a.txt"], "", trace_text=None,
                         changed_lines=lines, trace_rel="docs/TRACE/t.md")
    cases.append(("留痕缺失 → 1", code == 1 and any("留痕缺失" in r for r in rep)))

    code, rep = evaluate(one, ["src/a.txt"], "", trace_text="改了 src/a.txt:99",
                         changed_lines=lines, trace_rel="docs/TRACE/t.md")
    cases.append(("留痕写了文件但行号不覆盖 → 1",
                  code == 1 and any("留痕未覆盖" in r for r in rep)))

    code, _ = evaluate(one, ["src/a.txt"], "", trace_text="- 改 `src/a.txt:1` 一行",
                       changed_lines=lines, trace_rel="docs/TRACE/t.md")
    cases.append(("留痕覆盖改动行 → 0", code == 0))

    code, rep = evaluate(one, ["src/a.txt"], "",
                         trace_text="- 改 src/a.txt:1，结论：不生效",
                         changed_lines=lines, trace_rel="docs/TRACE/t.md")
    cases.append(("留痕有断言但缺 核查①/②/③ → 1",
                  code == 1 and any("留痕断言缺核查行" in r for r in rep)))

    no_out = ("- 改 src/a.txt:1\n核查①（先例）：src/x.txt:2 未命中\n"
              "核查②（实测）：跑了一条命令\n核查③（证伪）：应看到 X，实测结果显示不生效\n")
    code, rep = evaluate(one, ["src/a.txt"], "", trace_text=no_out,
                         changed_lines=lines, trace_rel="docs/TRACE/t.md")
    cases.append(("留痕三段齐但无原始输出块 → 1",
                  code == 1 and any("留痕缺原始输出" in r for r in rep)))

    with_out = ("- 改 src/a.txt:1\n核查①（先例）：src/x.txt:2 命中\n"
                "核查②（实测）：`grep -n x src/a.txt`\n\n```\n1:x = 1\n```\n\n"
                "核查③（证伪）：应看到 X，实测存在\n")
    code, _ = evaluate(one, ["src/a.txt"], "", trace_text=with_out,
                       changed_lines=lines, trace_rel="docs/TRACE/t.md")
    cases.append(("留痕三段齐 + 原始输出块 → 0", code == 0))

    code, _ = evaluate({"docs/TRACE/2026-11-16.md": [("+", "# x")]},
                       ["docs/TRACE/2026-11-16.md"], "", trace_text="",
                       changed_lines={"docs/TRACE/2026-11-16.md": {1}},
                       trace_rel="docs/TRACE/2026-11-16.md")
    cases.append(("留痕文件自身豁免覆盖要求 → 0", code == 0))

    # --- 轻量档（light tier，用户 2026-11-17 拍板） -----------------------
    docfiles = {"docs/STYLE.md": [("+", "## 9 文风")]}
    doclines = {"docs/STYLE.md": {1}}
    light_ok = "- 改 `docs/STYLE.md:1`\n\n%s 本轮只读用户点名的 docs/STYLE.md，未发散读其它文件。\n" % LIGHT_MARK
    code, rep = evaluate(docfiles, ["docs/STYLE.md"], "",
                         trace_text=light_ok, changed_lines=doclines,
                         trace_rel="docs/TRACE/t.md", tier="light")
    cases.append(("轻量档：有另类说明 + 文件行覆盖 → 0", code == 0))

    no_mark = "- 改 `docs/STYLE.md:1`\n本轮判定：不生效（没写另类说明标记）。"
    code, rep = evaluate(docfiles, ["docs/STYLE.md"], "",
                         trace_text=no_mark, changed_lines=doclines,
                         trace_rel="docs/TRACE/t.md", tier="light")
    cases.append(("轻量档：缺 [轻量档] 另类说明 → 1",
                  code == 1 and any("轻量档缺另类说明" in r for r in rep)))

    code, rep = evaluate(docfiles, ["docs/STYLE.md"], "",
                         trace_text=light_ok, changed_lines=doclines,
                         trace_rel="docs/TRACE/t.md", tier="light")
    cases.append(("轻量档：保留文件行覆盖（缺失则拒）", code == 0 and
                  evaluate(docfiles, ["docs/STYLE.md"], "", trace_text=light_ok,
                           changed_lines={"docs/STYLE.md": {999}},
                           trace_rel="docs/TRACE/t.md", tier="light")[0] == 1))

    codefiles = {"src/missions/missions/x.txt": [("+", "x = 1")]}
    code, rep = evaluate(codefiles, ["src/missions/missions/x.txt"], "",
                         trace_text=light_ok,
                         changed_lines={"src/missions/missions/x.txt": {1}},
                         trace_rel="docs/TRACE/t.md", tier="light")
    cases.append(("轻量档：含逻辑代码改动 → 拒绝（rc=2）",
                  code == 2 and any("逻辑代码" in r for r in rep)))

    code, rep = evaluate(docfiles, ["docs/STYLE.md"], "",
                         trace_text=light_ok, changed_lines=doclines,
                         trace_rel="docs/TRACE/t.md", tier="full")
    cases.append(("完整档：同样文档改动走 full 仍通过（不误伤）", code == 0))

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
    ap.add_argument("--trace", help="当轮留痕文件，默认 docs/TRACE/<今日>.md")
    ap.add_argument("--tier", choices=("full", "light"), default="full",
                    help="full=完整档（默认）；light=轻量档：仅文档/数值改动，豁免断言三行，"
                         "保留授权对账与文件行覆盖，须写 [轻量档] 另类说明")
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
        files, changed = collect(root)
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

    trace_rel = a.trace or (TRACE_DIR + "/" + datetime.date.today().isoformat() + ".md")
    trace_abs = os.path.join(root, trace_rel)
    trace_text = read_text(trace_abs) if os.path.isfile(trace_abs) else None

    code, report = evaluate(files, allow, msg, trace_text=trace_text,
                            changed_lines=changed, trace_rel=trace_rel, tier=a.tier)
    print("范围对账（%d 个文件，%d 项授权，%s档）" % (len(files), len(allow), a.tier))
    print("\n".join(report) if report else "  (无改动)")
    print("留痕：%s" % (trace_rel if trace_text is not None else trace_rel + "（未找到）"))
    if code == 2:
        print("结果：拒绝通过 —— 未提供授权清单")
    elif code == 1:
        print("结果：拒绝通过 —— 未授权改动 / 未核查断言 / 留痕缺失或未覆盖")
    else:
        print("结果：通过")
    return code


if __name__ == "__main__":
    sys.exit(main())
