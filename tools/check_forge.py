#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务树拓扑守卫（AGENTS.md §7.1 交付闸门第 9 条）。

为什么存在：任务树是「照参考工坊包机械平移」的产物——col→slot、row→position、
requires→required_missions，AI 不许自己排拓扑。2026-11-28 曾出现「只搬了两个
根节点、下游还留在旧列，且 series 名靠手写」的事故；本脚本把参考包的
(id, slot, position, required_missions) 固化成 data/forge_topology.json，
交付前逐节点比对，不一致即 exit 1。

只比拓扑，不比 icon / trigger / effect；参考侧改名（工坊重新生成 id）在
RENAMES 里显式登记，并同步映射 required_missions。

用法：
    python tools/check_forge.py --check
    python tools/check_forge.py --update --ref <zip|目录|txt>   # 参考包换代时更新快照
    python tools/check_forge.py --check --ref <zip|目录|txt>    # 临时直接比参考包
"""
from __future__ import annotations

import json
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from mission_stats import strip_comments, tokens, parse  # noqa: E402

SNAPSHOT = os.path.join(ROOT, "data", "forge_topology.json")
MOD = os.path.join(ROOT, "src", "missions", "missions", "zz_lixue_missions_forge.txt")
REF_NAME = "forge_mng_missions.txt"

# 参考侧重新生成 id（分支未动，mod 沿用旧 id）。键=参考 id，值=mod id。
RENAMES = {
    "forge_task_cdbmq6": "forge_task_1w3bsnt",      # 征伐瓦剌
    "forge_task_prf54x_2": "forge_task_prf54x",     # 理在何方
    "forge_task_1rw21kb_2": "forge_task_1rw21kb",   # 确立王化
}

# 用户 2026-12-23 指令的拓扑修订（参考快照仍是旧拓扑，仅这几项覆盖；其余节点照常按快照守卫）。
#   ① 摧毁神风前置由 { 朝日鲜明, 保护琉球 } 改为 { 整饬倭寇, 保护琉球 }
#      （朝日鲜明 → 整饬倭寇 本来已有；整饬倭寇与保护琉球合流入摧毁神风）。
#   ② 琉球同列（slot 8）下一行新增「澎湖巡检司」。
TOPOLOGY_OVERRIDES = {
    "forge_task_127997u": {"requires": ["forge_task_1mqm2id", "forge_task_1ni03h8"]},
}

EXTRA_MISSIONS = {
    "forge_task_penghu": {"slot": 8, "position": 6, "requires": ["forge_task_1ni03h8"]},
}


def read_ref_text(path):
    """--ref 接受 zip / 目录 / 编译后的 forge_mng_missions.txt。"""
    if not os.path.exists(path):
        sys.exit("参考包不存在：%s" % path)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            hits = [n for n in z.namelist() if n.endswith("/missions/" + REF_NAME)]
            if not hits:
                sys.exit("zip 里找不到 missions/%s" % REF_NAME)
            return z.read(hits[0]).decode("utf-8-sig")
    if os.path.isdir(path):
        direct = os.path.join(path, "missions", REF_NAME)
        if os.path.exists(direct):
            return open(direct, encoding="utf-8-sig").read()
        for base, _dirs, files in os.walk(path):
            if REF_NAME in files and os.path.basename(base) == "missions":
                return open(os.path.join(base, REF_NAME), encoding="utf-8-sig").read()
        sys.exit("目录里找不到 missions/%s" % REF_NAME)
    return open(path, encoding="utf-8-sig").read()


def parse_tree(text):
    """返回 {任务id: {slot, position, requires}}，只收有 position 的任务块。"""
    tree, _ = parse(tokens(strip_comments(text)), 0)
    out = {}
    for _name, body in tree:
        if not isinstance(body, list):
            continue
        flat = {k: v for k, v in body if not isinstance(v, list)}
        if "slot" not in flat:
            continue
        slot = int(flat["slot"])
        for mid, mbody in body:
            if not isinstance(mbody, list):
                continue
            fields = {k: v for k, v in mbody if not isinstance(v, list)}
            if "position" not in fields:
                continue
            req = []
            for k, v in mbody:
                if k == "required_missions" and isinstance(v, list):
                    req = [x for x, _ in v if x and x != "}"]
                elif k == "required_missions" and isinstance(v, str):
                    req = [v]
            out[mid] = {"slot": slot, "position": int(fields["position"]), "requires": req}
    return out


def check_layout(text):
    """EU4 会按 series 和任务定义顺序排版，检查同列同条件分组及行序。"""
    tree, _ = parse(tokens(strip_comments(text)), 0)
    active_series = {}
    errors = []
    for name, body in tree:
        if not isinstance(body, list):
            continue
        fields = dict(body)
        if "slot" not in fields:
            continue
        rows = [(mid, int(dict(node)["position"])) for mid, node in body
                if isinstance(node, list) and "position" in dict(node)]
        if not rows:
            continue
        key = (fields["slot"], repr(fields.get("potential", [])), fields.get("generic", "no"))
        if key in active_series:
            errors.append("同列同条件的任务分组重复：%s 与 %s" % (active_series[key], name))
        else:
            active_series[key] = name
        for (previous, a), (current, b) in zip(rows, rows[1:]):
            if b <= a:
                errors.append("任务行序冲突：%s 内 %s(%d) 在 %s(%d) 前" % (name, previous, a, current, b))
    return errors


def norm(ref_missions):
    """参考 id → mod id，并同步映射 required_missions。"""
    out = {}
    for mid, v in ref_missions.items():
        out[RENAMES.get(mid, mid)] = {
            "slot": v["slot"],
            "position": v["position"],
            "requires": [RENAMES.get(x, x) for x in v["requires"]],
        }
    return out


def build_snapshot(ref_path):
    ref = norm(parse_tree(read_ref_text(ref_path)))
    data = {
        "note": "由 tools/check_forge.py --update --ref <工坊包> 生成；勿手改。",
        "source": os.path.basename(ref_path),
        "mission_count": len(ref),
        "missions": {k: ref[k] for k in sorted(ref)},
    }
    with open(SNAPSHOT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("已写入 %s：%d 个任务（来源 %s）" % (SNAPSHOT, len(ref), data["source"]))
    return 0


def check(ref_path=None):
    if ref_path:
        expected = norm(parse_tree(read_ref_text(ref_path)))
        source = ref_path
    else:
        if not os.path.exists(SNAPSHOT):
            sys.exit("缺少 %s；先跑 --update --ref <工坊包>" % SNAPSHOT)
        snap = json.load(open(SNAPSHOT, encoding="utf-8"))
        expected = snap["missions"]
        source = SNAPSHOT

    # 用户授权覆盖（2026-12-23）：参考快照仍是 106 节点旧拓扑，先套用覆盖与新增再逐节点比对。
    expected = dict(expected)
    for mid, fields in TOPOLOGY_OVERRIDES.items():
        if mid in expected:
            expected[mid] = {**expected[mid], **fields}
        else:
            expected[mid] = dict(fields)
    expected.update(EXTRA_MISSIONS)

    text = open(MOD, encoding="utf-8-sig").read()
    actual = parse_tree(text)
    errors = check_layout(text)
    for mid in sorted(expected):
        e = expected[mid]
        a = actual.get(mid)
        if a is None:
            errors.append("缺失：%s（参考 slot=%d position=%d）" % (mid, e["slot"], e["position"]))
            continue
        if a["slot"] != e["slot"]:
            errors.append("列错：%s slot 参考=%d mod=%d" % (mid, e["slot"], a["slot"]))
        if a["position"] != e["position"]:
            errors.append("行错：%s position 参考=%d mod=%d" % (mid, e["position"], a["position"]))
        if sorted(a["requires"]) != sorted(e["requires"]):
            errors.append("前置不一致：%s 参考=%s mod=%s"
                          % (mid, ",".join(e["requires"]) or "-", ",".join(a["requires"]) or "-"))

    for mid in sorted(set(actual) - set(expected)):
        errors.append("多余：%s 不在参考包里（拓扑必须来自参考包）" % mid)

    if errors:
        print("任务树拓扑与参考不一致（%d 处）：" % len(errors))
        for e in errors:
            print("  ! " + e)
        print("对照源：%s" % source)
        return 1
    print("任务树拓扑：通过（%d 个任务，与 %s 一致；含用户覆盖 %d 项、新增 %d 个）"
          % (len(expected), os.path.basename(source), len(TOPOLOGY_OVERRIDES), len(EXTRA_MISSIONS)))
    return 0


def main(argv):
    if "--update" in argv:
        if "--ref" not in argv:
            sys.exit("--update 需要 --ref <zip|目录|txt>")
        return build_snapshot(argv[argv.index("--ref") + 1])
    if "--check" in argv:
        ref = argv[argv.index("--ref") + 1] if "--ref" in argv else None
        return check(ref)
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
