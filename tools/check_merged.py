#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并闸门：任何写手分支持有的提交只要没进 main，就 FAIL。

为什么需要它（2026-11-25 事故）：
    写手在本地分支上提交了 dcb5e1b / 7ecb09d，但没推到 origin；主程序这边直接
    从写手工作树**复制文件**合并，于是漏掉了这两笔「提交态」的改动，游戏里一直是旧文案。
    根因不是构建、不是路径，而是「合并动作没有以提交为单位，且没有任何检查证明
    分支 tip 已经进入 main」。

本脚本做三件事：
    A. 本仓库：所有 feat/* 远端分支 tip 必须是 main 的祖先，否则列出未合提交。
    B. 额外仓库（--repo）：每个写手仓库的每个本地分支 tip 也必须是 main 的祖先；
       对象不在本仓库时提示先 fetch，按 FAIL 处理（无法判定就不许放行）。
    C. 输出一份可直接粘进汇报的清单；有任何未合即退出码 1。

用法：
    python tools/check_merged.py
    python tools/check_merged.py --repo "C:/Users/MI/Desktop/eu4mod本地/ml-e" \
                                 --repo "C:/Users/MI/Desktop/eu4mod本地/ml-oir"
    python tools/check_merged.py --ignore feat/tumu      # 已知暂不合的分支
"""

import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*args, cwd=ROOT, check=False):
    r = subprocess.run(["git"] + list(args), cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise SystemExit("git %s 失败: %s" % (" ".join(args), r.stderr.strip()))
    return r


def _ignored(name, ignore):
    """忽略匹配：全名、末段名都算（feat/tumu 与 tumu 等价）。"""
    if not ignore:
        return False
    short = name.split('/')[-1]
    for it in ignore:
        if name == it or short == it or name.endswith('/' + it) or it.endswith('/' + name):
            return True
    return False


def is_ancestor(sha, ref):
    r = git("merge-base", "--is-ancestor", sha, ref)
    if r.returncode == 0:
        return True, ""
    if r.returncode == 1:
        return False, ""
    return False, (r.stderr or "").strip() or "exit %d" % r.returncode


def load_locks(path):
    """已人工确认合入的提交（冲突解决后补丁不等价，无法自动判定）。

    文件格式：{"<sha>": "为什么算已合 + 合入的是哪一笔"}
    """
    if not path or not os.path.exists(path):
        return {}
    try:
        import json
        with open(path, "r", encoding="utf-8") as fh:
            return {k.lower(): v for k, v in json.load(fh).items()}
    except Exception as e:
        print("  !! 读不了 %s：%s" % (path, e))
        return {}


LOCKS = {}


def _split_acked(miss):
    """把未合列表拆成 未确认 / 已确认（merge_locks）。"""
    acked, real = [], []
    for line in miss:
        sha = line.split()[0].lower() if line.split() else ""
        hit = sha and any(k.startswith(sha) or sha.startswith(k[:7]) for k in LOCKS)
        if hit:
            acked.append(line)
        else:
            real.append(line)
    return acked, real


def missing_commits(sha, ref):
    """ref 有、sha 没有的提交（按补丁等价判断，cherry-pick 过的也算已合）。

    git cherry 输出：'+ <sha>' = 该补丁不在 sha 里；'- <sha>' = 等价补丁已在 sha 里。
    用补丁等价而不是祖先判断，是因为本项目常用 cherry-pick，祖先判断会误报。
    """
    r = git("cherry", sha, ref)
    out = []
    for line in r.stdout.splitlines():
        line = line.strip()
        if not line.startswith("+"):
            continue
        sha1 = line[1:].strip()
        one = git("log", "-1", "--oneline", sha1).stdout.strip()
        out.append(one or sha1)
    return out


def check_local_refs(main, ignore, problems):
    r = git("for-each-ref", "--format=%(refname:short)", "refs/heads", "refs/remotes/origin")
    refs = [x.strip() for x in r.stdout.splitlines() if x.strip()]
    checked = 0
    for ref in refs:
        short = ref.replace("origin/", "")
        if short in ("main", "master", "HEAD", "origin/HEAD") or ref.endswith("/HEAD"):
            continue
        if not short.startswith("feat/"):
            continue
        if _ignored(short, ignore):
            continue
        checked += 1
        ok, err = is_ancestor(ref, main)
        if ok:
            print("  OK   %s" % ref)
            continue
        miss = missing_commits(main, ref)
        if not miss and not err:
            print("  OK   %s（补丁已等价合入）" % ref)
            continue
        if not miss and err:
            print("  FAIL %s（对象缺失：%s）" % (ref, err))
            problems.append((ref, ["对象缺失，先 git fetch"]))
            continue
        acked, real = _split_acked(miss)
        for line in acked:
            print("  ACK  %s  %s" % (ref, line))
        if not real:
            print("  OK   %s（未等价提交都已人工确认合入）" % ref)
            continue
        print("  FAIL %s  未合 %d 笔" % (ref, len(real)))
        for line in real:
            print("         " + line)
        problems.append((ref, real))
    if checked == 0:
        print("  （仓库里没有 feat/* 分支）")


def check_extra_repo(path, main, ignore, problems):
    if not os.path.isdir(os.path.join(path, ".git")) and not os.path.exists(os.path.join(path, ".git")):
        print("  FAIL %s（不是 git 仓库）" % path)
        problems.append((path, ["不是 git 仓库"]))
        return
    r = git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=path)
    heads = [x.strip() for x in r.stdout.splitlines() if x.strip()]
    for br in heads:
        if br == "master" or _ignored(br, ignore):
            continue
        tip = git("rev-parse", br, cwd=path).stdout.strip()
        if not tip:
            continue
        have = git("cat-file", "-e", tip).returncode == 0
        if not have:
            print("  FAIL %s:%s（本仓库没有该对象，先 git fetch）" % (path, br))
            problems.append(("%s:%s" % (path, br), ["对象缺失，先 git fetch"]))
            continue
        ok, _ = is_ancestor(tip, main)
        if ok:
            print("  OK   %s:%s" % (os.path.basename(path), br))
        else:
            miss = missing_commits(main, tip)
            if not miss:
                print("  OK   %s:%s（补丁已等价合入）" % (os.path.basename(path), br))
                continue
            acked, real = _split_acked(miss)
            for line in acked:
                print("  ACK  %s:%s  %s" % (os.path.basename(path), br, line))
            if not real:
                print("  OK   %s:%s（未等价提交都已人工确认合入）" % (os.path.basename(path), br))
                continue
            print("  FAIL %s:%s  未合 %d 笔" % (os.path.basename(path), br, len(real)))
            for line in miss:
                print("         " + line)
            problems.append(("%s:%s" % (os.path.basename(path), br), miss))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--main", default="main")
    ap.add_argument("--repo", action="append", default=[], help="写手仓库路径，可重复")
    ap.add_argument("--ignore", action="append", default=[], help="已知暂不合的分支名，可重复")
    ap.add_argument("--locks", default=os.path.join(ROOT, "data", "merge_locks.json"),
                    help="人工确认合入的提交清单")
    args = ap.parse_args()

    global LOCKS
    LOCKS = load_locks(args.locks)

    head = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    print("被检查的 main：%s（当前分支 %s）" % (args.main, head))
    problems = []

    print("\nA. 本仓库 feat/* 分支")
    check_local_refs(args.main, set(args.ignore), problems)

    if args.repo:
        print("\nB. 写手仓库分支")
        for p in args.repo:
            check_extra_repo(p, args.main, set(args.ignore), problems)

    print("")
    if problems:
        print("结果：FAIL——%d 个分支有提交未进 %s。" % (len(problems), args.main))
        print("处理：git cherry-pick / merge 这些提交，再重建产物；不许用复制文件代替合并。")
        return 1
    print("结果：PASS——所有被检查的分支 tip 都已在 %s 里。" % args.main)
    return 0


if __name__ == "__main__":
    sys.exit(main())
