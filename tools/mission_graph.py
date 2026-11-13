#!/usr/bin/env python3
"""任务树拓扑查询：把 missions/*.txt 读成一张有向图，查结构问题。

复用 mission_stats.py 的 tokenizer/parser（已处理 # 注释、引号、嵌套块），
不另写一套正则。

用法：
    python tools/mission_graph.py                 全量报告（series / 任务 / 入口 / 末端）
    python tools/mission_graph.py --check         只报结构问题；有问题退出码 1
    python tools/mission_graph.py --mng           对 MNG 可见的 series 与任务
    python tools/mission_graph.py --tree <series> 打印某 series 的依赖树
    python tools/mission_graph.py --deps <mission> 打印单个任务的前置/后继

检查项：
    1. mission id 重复
    2. required_missions 引用了不存在的任务（悬空前置）
    3. 循环依赖
    4. 同 series 内 position 冲突
    5. potential 恒假（同时有 `tag = X` 与 `NOT = { tag = X }`）
    6. 缺 position

注意：本脚本只做静态文本分析。「EU4 在运行时怎么算 required_missions」
不在脚本的判定范围内，脚本只报告写法与结构。
"""
import os
import sys
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mission_stats import strip_comments, tokens, parse  # noqa: E402

MISSION_DIR = os.path.join(HERE, "..", "src", "missions", "missions")


class Series:
    def __init__(self, name, slot, path, body):
        self.name = name
        self.slot = slot
        self.path = path
        self.body = body
        self.potential = []
        self.missions = []

    @property
    def file(self):
        return os.path.basename(self.path)


class Mission:
    def __init__(self, mid, series, body):
        self.id = mid
        self.series = series
        self.body = body
        flat = dict((k, v) for k, v in body if not isinstance(v, list))
        self.position = _int(flat.get("position"))
        self.icon = flat.get("icon")
        self.requires = _req_list(body)

    @property
    def has_position(self):
        return self.position is not None


def _int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _req_list(body):
    out = []
    for k, v in body:
        if k != "required_missions":
            continue
        if isinstance(v, list):
            for a, _b in v:
                if a and a != "}":
                    out.append(a)
        elif isinstance(v, str):
            out.append(v)
    return out


def load():
    """读 src/missions/missions/*.txt，返回 (series_list, missions_by_id)"""
    if not os.path.isdir(MISSION_DIR):
        sys.exit("找不到任务目录：%s" % os.path.abspath(MISSION_DIR))
    series_list = []
    missions = {}
    for fn in sorted(os.listdir(MISSION_DIR)):
        if not fn.endswith(".txt"):
            continue
        path = os.path.join(MISSION_DIR, fn)
        raw = open(path, encoding="utf-8-sig", errors="replace").read()
        tree, _ = parse(tokens(strip_comments(raw)), 0)
        for name, body in tree:
            if not isinstance(body, list):
                continue
            flat = dict((k, v) for k, v in body if not isinstance(v, list))
            nested = [(k, v) for k, v in body if isinstance(v, list)]
            ms = []
            for k, v in nested:
                bd = dict((x, y) for x, y in v if not isinstance(y, list))
                # 任务块：有 position 或 icon；排除 potential/trigger/effect 这类容器
                if "position" in bd or "icon" in bd:
                    ms.append((k, v))
            if "slot" not in flat and not ms:
                continue
            s = Series(name, _int(flat.get("slot")), path, body)
            for k, v in body:
                if k == "potential" and isinstance(v, list):
                    s.potential = v
            for mid, mbody in ms:
                m = Mission(mid, s, mbody)
                s.missions.append(m)
                missions.setdefault(mid, m)
            series_list.append(s)
    return series_list, missions


def _collect_tags(node, negated=False, pos=None, neg=None):
    """从语法树里收集 tag 条件。negated 表示当前是否处于 NOT 内。"""
    pos = pos if pos is not None else set()
    neg = neg if neg is not None else set()
    for k, v in node:
        if not isinstance(v, list):
            if k == "tag" and isinstance(v, str):
                (neg if negated else pos).add(v)
            continue
        if k == "NOT":
            _collect_tags(v, not negated, pos, neg)
        else:
            _collect_tags(v, negated, pos, neg)
    return pos, neg


def always_false_potential(series):
    """返回同时被 tag 与 NOT tag 排除的 tag 集合（该条件恒假）"""
    pos, neg = _collect_tags(series.potential)
    return pos & neg


def find_cycles(missions):
    color = {}
    cycles = []

    def dfs(u, stack):
        color[u] = 1
        stack.append(u)
        for v in missions[u].requires:
            if v not in missions:
                continue
            if color.get(v, 0) == 0:
                dfs(v, stack)
            elif color.get(v) == 1:
                cycles.append(stack[stack.index(v):] + [v])
        stack.pop()
        color[u] = 2

    for m in missions:
        if color.get(m, 0) == 0:
            dfs(m, [])
    return cycles


def report(series_list, missions):
    print("任务树：%d 个 series，%d 个任务（%s）"
          % (len(series_list), len(missions), os.path.normpath(MISSION_DIR)))
    print()
    print("%-26s %-4s %-5s %-5s %s" % ("series", "slot", "任务", "入口", "文件"))
    for s in sorted(series_list, key=lambda x: (x.slot if x.slot is not None else 99, x.name)):
        roots = [m for m in s.missions if not m.requires]
        print("%-26s %-4s %-5d %-5d %s"
              % (s.name, s.slot if s.slot is not None else "?", len(s.missions), len(roots), s.file))
    print()

    # 每个 series 的依赖链
    print("依赖链（→ 表示前置在左、后继在右）：")
    for s in series_list:
        if not s.missions:
            continue
        roots = [m for m in s.missions if not m.requires]
        if len(s.missions) <= 1 and not roots:
            continue
        print("  [%s]" % s.name)
        for r in roots:
            _print_tree(r, missions, prefix="    ")
    print()


def _print_tree(m, missions, prefix="", seen=None):
    seen = seen or set()
    if m.id in seen:
        print("%s%s (pos %s) [已出现，跳过]" % (prefix, m.id, m.position if m.position is not None else "-"))
        return
    seen = seen | {m.id}
    # 后继不限于同一 series：任务树允许跨列接（原版 DOM_Chinese_Missions 里有 46 处）
    kids = [x for x in missions.values() if m.id in x.requires]
    note = "" if not any(k.series is not m.series for k in kids) else "  ← 有跨列后继"
    print("%s%s (pos %s, series %s)%s"
          % (prefix, m.id, m.position if m.position is not None else "-", m.series.name, note))
    for k in kids:
        _print_tree(k, missions, prefix + "  └ ", seen)


def check(series_list, missions):
    errors = []
    notes = []

    # 1. 重复 id
    seen = collections.defaultdict(list)
    for s in series_list:
        for m in s.missions:
            seen[m.id].append(s.name)
    for mid, names in seen.items():
        if len(names) > 1:
            errors.append("重复任务 id：%s 出现在 %s" % (mid, names))

    # 2. 悬空前置
    for m in missions.values():
        for r in m.requires:
            if r not in missions:
                errors.append("悬空前置：%s（%s）引用了不存在的 %s" % (m.id, m.series.name, r))

    # 3. 环
    for c in find_cycles(missions):
        errors.append("循环依赖：%s" % " → ".join(c))

    # 4. position 冲突（原版同一 series 里不同国家的任务会共用格子，靠 potential 分流）
    for s in series_list:
        by = collections.defaultdict(list)
        for m in s.missions:
            if m.has_position:
                by[m.position].append(m.id)
        for p, ids in sorted(by.items()):
            if len(ids) > 1:
                notes.append("position 共用：%s 的 position %d 被 %s 共用（原版同样写法，靠 potential 分流）"
                             % (s.name, p, ", ".join(ids)))

    # 5. potential 恒假（本项目有意用它关掉原版系列，见 src/missions/README.md §关掉原版系列）
    for s in series_list:
        bad = always_false_potential(s)
        if bad:
            notes.append("potential 恒假：%s 同时要求 tag = %s 与 NOT tag = %s（若是有意关闭可忽略）"
                         % (s.name, "/".join(sorted(bad)), "/".join(sorted(bad))))

    # 6. 缺 position（原版 generic / chinese / qing 系列本来就有缺的）
    for s in series_list:
        miss = [m.id for m in s.missions if not m.has_position]
        if miss:
            notes.append("缺 position：%s 里有 %d 个（%s）"
                         % (s.name, len(miss), ", ".join(miss[:6])))

    if errors:
        print("结构错误 %d 条（必须修）：" % len(errors))
        for e in errors:
            print("  ! " + e)
    else:
        print("结构错误 0 条：无重复 id、无悬空前置、无循环依赖。")

    if notes:
        print()
        print("提示 %d 条（原版既有写法或有意为之，不影响退出码）：" % len(notes))
        for n in notes:
            print("  - " + n)

    return 1 if errors else 0


def mng_view(series_list):
    tag = "MNG"
    vis = []
    for s in series_list:
        bad = always_false_potential(s)
        if tag in bad:
            continue
        pos, neg = _collect_tags(s.potential)
        if tag in neg:
            continue
        if pos and tag not in pos:
            continue
        if not s.missions:
            continue
        vis.append(s)
    print("对 %s 可见的 series：%d 个，任务 %d 个"
          % (tag, len(vis), sum(len(s.missions) for s in vis)))
    for s in vis:
        print("  [slot %s] %-24s %d 个：%s"
              % (s.slot, s.name, len(s.missions), ", ".join(m.id for m in s.missions)))
    print()
    print("（判定依据：potential 的 tag / NOT tag。这只是静态文本推断，"
          "没有考虑 DLC、culture 等其余条件。）")


def tree_of(name, series_list, missions):
    s = next((x for x in series_list if x.name == name), None)
    if s is None:
        sys.exit("没有名为 %s 的 series" % name)
    m = next((x for x in s.missions if x.id == name), None)
    if m is not None:
        return deps_of(name, missions)
    print("[%s] slot %s，%d 个任务" % (s.name, s.slot, len(s.missions)))
    roots = [x for x in s.missions if not x.requires]
    if not roots:
        # 整个 series 都没有入口（任务都挂在别列的任务后面），就从本列第一个任务起画
        print("  （本列没有无前置任务，以下从本列任务各自的前置链起画）")
        roots = list(s.missions)
    for r in roots:
        _print_tree(r, missions)


def deps_of(mid, missions):
    m = missions.get(mid)
    if m is None:
        sys.exit("没有名为 %s 的任务" % mid)
    succ = [x.id for x in missions.values() if mid in x.requires]
    print("%s（series %s，position %s）" % (m.id, m.series.name, m.position))
    print("  前置：%s" % (", ".join(m.requires) or "无（入口）"))
    print("  后继：%s" % (", ".join(succ) or "无（末端）"))
    return m


def main(argv):
    series_list, missions = load()
    if "--check" in argv:
        return check(series_list, missions)
    if "--mng" in argv:
        mng_view(series_list)
        return 0
    if "--tree" in argv:
        i = argv.index("--tree")
        if i + 1 >= len(argv):
            sys.exit("--tree 后面要跟 series 或任务名")
        tree_of(argv[i + 1], series_list, missions)
        return 0
    if "--deps" in argv:
        i = argv.index("--deps")
        if i + 1 >= len(argv):
            sys.exit("--deps 后面要跟任务名")
        deps_of(argv[i + 1], missions)
        return 0
    report(series_list, missions)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
