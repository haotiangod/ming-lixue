#!/usr/bin/env python3
"""符号边界对账：跨线契约的机械检查（D-0055）。

背景：EU4 对「修正／脚本效果／宗教组」的名字不做校验。名字被删了、引用还在，
引擎不报错，只是那一条**静默失效**（本项目已发生两例，见 `docs/PROGRESS.md` §3.2 #2）。
文件所有权（`docs/PARALLEL-WORK.md` §3.1）管不到这一层，所以单独立这条检查。

判 FAIL 的两种形态：

  A 断链：某名字在基准版本里有 `名字 = {` 定义，本轮被删掉/改名，全库已无该定义，
    但仍有引用 → 引用方从此静默失效。
  B 双定义：本轮新增的名字，在 `src/` 里有两处及以上 `名字 = {` 定义 → 后加载者静默覆盖前者。

**不判**（如实写明边界，避免「全查了」的错觉）：
  - 变量（`which = lixue_x`）与 flag（`set_country_flag = lixue_x`）：它们的「定义」是首次赋值，
    不是块定义，靠本脚本查不出「只读不写」；这部分靠审阅 diff。
  - 本地化键（`lixue.65.d.x:0 "…"`）：由 `tools/lint.py`（缺失键）与 `build_loc.py`（源/产物一致性）覆盖。
  - 同一提交里改名并同步改了引用：diff 两边都有同名，本脚本视为正常重构。

用法:
    python tools/check_iface.py --base origin/main        # 比较 origin/main..HEAD
    python tools/check_iface.py --base HEAD~1 --worktree # 连未提交改动一起算
    python tools/check_iface.py --self-test              # 纯函数自检，不碰 git
    python tools/check_iface.py --base origin/main --json

退出码: 0 通过 / 1 有 FAIL / 2 用法或环境错误。
"""

import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 代码符号：lixue_x / harmonized_x。前后都不许接字母数字下划线或点——
# 点是为了避开本地化键（lixue_test.1.t 会被截成 lixue_test，那是假符号）。
SYMBOL_RE = re.compile(r"(?<![A-Za-z0-9_.])((?:lixue|harmonized)_[A-Za-z0-9_]+)(?![A-Za-z0-9_.])")
COMMENT_STRIP = re.compile(r"#.*$")
SCAN_DIRS = ("src", "_local")


# --------------------------------------------------------------------------- 纯函数
def strip_comment(line: str) -> str:
    return COMMENT_STRIP.sub("", line)


def symbols_in(line: str, keep_comment: bool = False) -> set:
    text = line if keep_comment else strip_comment(line)
    return set(SYMBOL_RE.findall(text))


def is_block_def(line: str, sym: str) -> bool:
    """`名字 = {` 形式才算块定义（修正 / 脚本效果 / 宗教组都用这种）。"""
    text = strip_comment(line).strip()
    return re.match(r"^" + re.escape(sym) + r"\s*=\s*\{", text) is not None


def is_parameter_call(line: str, sym: str, depth: int) -> bool:
    """Only a nested, complete, uppercase named-argument list is a call.

    Keep top-level declarations, nested definitions such as religions and
    unfamiliar syntaxes in the definition check. Calls stay in refs.
    """
    if depth < 1:
        return False
    return re.fullmatch(
        r"\s*" + re.escape(sym) +
        r"\s*=\s*\{(?:\s*[A-Z][A-Z0-9_]*\s*=\s*[^\s{}=]+)+\s*\}\s*",
        strip_comment(line),
    ) is not None


def parse_diff(text: str):
    """从 `git diff --unified=0` 取增删两边的符号集合。"""
    removed, added = set(), set()
    for raw in text.split("\n"):
        if raw.startswith(("+++", "---")):
            continue
        if raw.startswith("-"):
            removed |= symbols_in(raw[1:])
        elif raw.startswith("+"):
            added |= symbols_in(raw[1:])
    return removed, added


def candidates(removed, added, index):
    """纯函数：返回 (suspects, dup)。

    suspects: 现在没有块定义、却仍有引用的「被删名字」——还需回基准版本确认它原本有块定义。
    dup:      新增名字里出现多处块定义的。
    """
    suspects, dup = [], []
    for sym in sorted(removed - added):
        info = index.get(sym, {"defs": [], "refs": []})
        if info["defs"]:
            continue  # 搬家：全库块定义还在
        if info["refs"]:
            suspects.append((sym, info["refs"]))
    for sym in sorted(added):
        info = index.get(sym, {"defs": [], "refs": []})
        if len(info["defs"]) > 1:
            dup.append((sym, info["defs"]))
    return suspects, dup


# --------------------------------------------------------------------------- 仓库
def scan():
    """一次性扫手写源，建 {sym: {defs, refs}}。"""
    index = {}
    for base_dir in SCAN_DIRS:
        for base, dirs, files in os.walk(os.path.join(ROOT, base_dir)):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
            for fn in files:
                if not fn.endswith((".txt", ".yml")):
                    continue
                path = os.path.join(base, fn)
                rel = os.path.relpath(path, ROOT).replace("\\", "/")
                try:
                    with open(path, "r", encoding="utf-8-sig", errors="ignore") as fh:
                        lines = fh.readlines()
                except OSError:
                    continue
                depth = 0
                for i, line in enumerate(lines, 1):
                    for sym in symbols_in(line):
                        node = index.setdefault(sym, {"defs": [], "refs": []})
                        node["refs"].append((rel, i))
                        if is_block_def(line, sym) and not is_parameter_call(line, sym, depth):
                            node["defs"].append((rel, i))
                    code = re.sub(r'"[^"]*"', '', strip_comment(line))
                    depth += code.count("{") - code.count("}")
    return index


def git(*args):
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True)
    if out.returncode not in (0, 1):
        raise RuntimeError(out.stderr.decode("utf-8", "replace").strip() or f"git {' '.join(args)} 失败")
    return out.stdout.decode("utf-8", "replace")


def diff_text(base: str, worktree: bool) -> str:
    text = git("diff", "--unified=0", f"{base}..HEAD")
    if worktree:
        text += "\n" + git("diff", "--unified=0")
    return text


def block_defs_at(base: str, sym: str):
    """基准版本里该名字的块定义处（空=基准里本来就不是块符号，跳过）。"""
    pattern = r"^[[:space:]]*" + re.escape(sym) + r"[[:space:]]*=[[:space:]]*\{"
    return [ln for ln in git("grep", "-n", "-E", pattern, base, "--", "src", "_local").split("\n") if ln.strip()]


# --------------------------------------------------------------------------- 自检
def self_test() -> int:
    fails = 0

    def check(name, cond):
        nonlocal fails
        if cond:
            print(f"  [OK]   {name}")
        else:
            print(f"  [FAIL] {name}")
            fails += 1

    check("识别 lixue_*", symbols_in("name = lixue_oir_qianjin") == {"lixue_oir_qianjin"})
    check("识别 harmonized_*", symbols_in("has_country_flag = harmonized_catholic") == {"harmonized_catholic"})
    check("不切词中间", symbols_in("xxlixue_foo") == set())
    check("下划线后缀完整", symbols_in("lixue_yishi_min = 1") == {"lixue_yishi_min"})
    check("本地化键不当符号", symbols_in(" lixue_test.1.t:0 \"x\"") == set())
    check("事件 id 不当符号", symbols_in("id = lixue_oir.3") == set())

    check("注释里的名字不算引用", symbols_in("# 见 lixue_dead_key 一节") == set())
    check("行内注释被剔除", symbols_in("a = lixue_live_key # 旧 lixue_dead_key") == {"lixue_live_key"})

    check("块定义", is_block_def("lixue_x = {", "lixue_x"))
    check("缩进块定义", is_block_def("\t\tlixue_x = {", "lixue_x"))
    check("引用不算定义", not is_block_def("\t\tname = lixue_x", "lixue_x"))

    call = "\t lixue_x = { AMOUNT = -5 TOOLTIP = lixue_label }"
    check("具名参数调用仍是引用", is_parameter_call(call, "lixue_x", 2)
          and "lixue_x" in symbols_in(call))
    check("顶层同形块仍当定义", not is_parameter_call(call, "lixue_x", 0))
    check("嵌套宗教定义仍当定义", not is_parameter_call("lixue_x = { icon = 9 }", "lixue_x", 1))
    check("多行开块仍当定义", not is_parameter_call("lixue_x = {", "lixue_x", 1))

    removed, added = parse_diff(
        "--- a/x\n+++ b/x\n-lixue_old = 1\n+lixue_new = 1\n-lixue_both = 2\n+lixue_both = 2\n"
    )
    check("删边集合", removed == {"lixue_old", "lixue_both"})
    check("增边集合", added == {"lixue_new", "lixue_both"})

    index = {
        "lixue_dead": {"defs": [], "refs": [("src/a.txt", 3)]},
        "lixue_moved": {"defs": [("src/b.txt", 7)], "refs": [("src/b.txt", 7)]},
        "lixue_dup": {"defs": [("src/c.txt", 1), ("src/d.txt", 1)], "refs": []},
        "lixue_solo": {"defs": [("src/e.txt", 1)], "refs": []},
    }
    sus, dup = candidates({"lixue_dead", "lixue_moved"}, {"lixue_dup", "lixue_solo"}, index)
    check("无定义的被删名字进嫌疑", [s[0] for s in sus] == ["lixue_dead"])
    check("搬家不进嫌疑", all(s[0] != "lixue_moved" for s in sus))
    check("双定义被抓", [d[0] for d in dup] == ["lixue_dup"])
    check("单定义放行", all(d[0] != "lixue_solo" for d in dup))

    sus2, _ = candidates({"lixue_renamed"}, {"lixue_renamed"}, {"lixue_renamed": {"defs": [], "refs": [("src/f.txt", 2)]}})
    check("删+加同名不算嫌疑", sus2 == [])

    print(f"\n自检：{'全部通过' if fails == 0 else f'{fails} 项失败'}")
    return 0 if fails == 0 else 1


# --------------------------------------------------------------------------- 主流程
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="符号边界对账（断链 / 双定义）")
    ap.add_argument("--base", default="origin/main", help="比较基准，默认 origin/main")
    ap.add_argument("--worktree", action="store_true", help="把未提交改动也算进来")
    ap.add_argument("--json", action="store_true", help="机器可读输出")
    ap.add_argument("--self-test", action="store_true", help="只跑纯函数自检")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    try:
        removed, added = parse_diff(diff_text(args.base, args.worktree))
        index = scan()
        sus, dup = candidates(removed, added, index)
        # 回基准版本确认：原本是块符号才算断链，变量 / flag / 本地化键跳过
        dead = []
        for sym, sites in sus:
            if block_defs_at(args.base, sym):
                dead.append((sym, sites))
    except Exception as exc:  # noqa: BLE001 - 统一转成退出码 2
        print(f"错误：{exc}")
        return 2

    if args.json:
        print(json.dumps({
            "base": args.base,
            "worktree": args.worktree,
            "removed": sorted(removed),
            "added": sorted(added),
            "dead_refs": [{"symbol": s, "sites": [f"{p}:{n}" for p, n in v]} for s, v in dead],
            "dup_defs": [{"symbol": s, "sites": [f"{p}:{n}" for p, n in v]} for s, v in dup],
        }, ensure_ascii=False, indent=2))
        return 1 if (dead or dup) else 0

    print(f"比较基准 {args.base}{'（含未提交）' if args.worktree else ''}："
          f"删/改 {len(removed)} 个名字，新增 {len(added)} 个")
    if not dead and not dup:
        print("  [OK]   A 断链：无（块定义被删且仍被引用的名字：0 个）")
        print("  [OK]   B 双定义：无（新增名字在 src/ 里都只有一处定义）")
        print("\n结果：通过")
        return 0
    for sym, sites in dead:
        print(f"  [FAIL] A 断链：{sym} 的块定义已不存在，仍有 {len(sites)} 处引用")
        for path, line in sites[:6]:
            print(f"           {path}:{line}")
    for sym, sites in dup:
        print(f"  [FAIL] B 双定义：{sym} 有 {len(sites)} 处定义（后加载者静默覆盖）")
        for path, line in sites[:6]:
            print(f"           {path}:{line}")
    print(f"\n结果：{len(dead)} 处断链，{len(dup)} 处双定义")
    return 1


if __name__ == "__main__":
    sys.exit(main())
