# ref/mission-forge/ — 任务草图工程（自建，非第三方）

用户 2026-11 起用 [Mission Forge] 画明朝任务树草稿。`project.eu4tree.json` 的 `source` 是
`"自建"`，**作者是我们自己**，整份入库不涉及第三方版权；`ref/README.md` §2「不放整份拷贝」
针对原版代码与别人的 mod，不针对自己画的图。

## 0 这份草稿是什么、不是什么

用户 2026-11-13 定：

> 「依然是工具画树和参考语法，草稿和方向应该留下（大体上是未来任务，里面描述奖励条件都没有）」
> 「如果没有那个工具很难设计任务数」

**是**：

- **方向**：要做哪些线、先后顺序、哪几处二选一。
- **布局**：`col` / `row` 网格，只用于 Forge 里排布。
- **拓扑骨架**：`missions[].requires` 就是 `required_missions` 的边。
- **语法参照**：导出的 `missions/forge_mng_missions.txt` 是能跑的写法样例。

**不是**：

- 不是实现。最终以 `src/missions/missions/` 为准，id 两边**没有对应关系**
  （草稿是 `forge_task_1phtnty` 这种自动 id，正式是 `lixue_*`）。
- 不是数值与判定。100 个节点里 96 个 `requirements`／`rewards` 全空；
  只有 4 个节点写了分支事件（征伐瓦剌、元统之论、确立王化、理在何方）。
- 不是当前进度。100 个节点里已实现 11 个（北线 7 ＋ 西南 4），其余 89 个是待写。

**`col` 不是游戏列**：它只是 Forge 的排版坐标。同一主题常横跨 2–5 个 `col`
（河漕跨 1–5、海外跨 5–9），落地时必须按主题重排游戏列，不能照 `col` 直接映射 slot。
这条与 `src/missions/README.md`「结构映射」和 `docs/PARALLEL-WORK.md` §3.6 配套看。

## 1 目录（按时间，最新在后）

```
mng-draft/                    最早一版（15 节点，历史，勿用）
mng-draft-2026-11-19/         59 节点 / 63 边 / 9 列（历史）
mng-draft-2026-11-20/         84 节点 / 91 边 / 10 列（历史）
mng-draft-2026-11-20b/        **当前版：100 节点 / 103 边 / 10 列 / 5 分支组**
  ├── project.eu4tree.json              Forge 工程文件，拓扑在这里
  ├── missions/forge_mng_missions.txt   Forge 导出的任务脚本
  ├── events/                           5 组分支事件（route flag + swap_non_generic_missions）
  ├── localisation/replace/             导出的本地化
  ├── interface/                        导出时的任务面板 gui/gfx
  └── forge-package-README.txt          Forge 包自带说明（原名乱码，已改名）
tumu-line-holdout.md          土木四节点的暂存参考（新版已剔除，以后做，迁移不覆盖）
project-2026-11-15.eu4tree.json  11-15 单文件快照（历史）
```

## 2 拓扑在哪

三层数据都在 `trees[0]` 里：

| 字段 | 含义 | 落到 EU4 脚本 |
|---|---|---|
| `missions[].col` / `.row` | Forge 排版坐标 | 只作参考；游戏列要按主题重排 |
| `missions[].requires` | 前置任务的 id 数组，即有向边 | `required_missions = { … }` |
| `branchSets` | 分支组：初始／路线 A／路线 B，按 `group` 归类 | 分支事件 + `has_country_flag` + `swap_non_generic_missions` |

按名字打印邻接表（仓库根目录）：

```bash
python -c "import json;d=json.load(open('ref/mission-forge/mng-draft-2026-11-20b/project.eu4tree.json',encoding='utf-8'));t=d['trees'][0];n={m['id']:m['name'] for m in t['missions']};[print(f\"col{m['col']} row{m['row']}  {m['name']:<8}  <- {[n.get(r,'?'+r) for r in m['requires']]}\") for m in t['missions']]"
```

## 3 与仓库代码的对应

| 仓库位置 | 对应这份草图的什么 |
|---|---|
| `src/missions/missions/zz_lixue_missions_oir.txt` | 北线实现（已落地 7 节点） |
| `src/missions/missions/zz_lixue_missions_sw.txt` | 西南实现（已落地 4 节点） |
| `src/missions/README.md` | 写任务的规则：series / position / 验证三步 |
| `tools/mission_graph.py --check` | 手写版拓扑体检：悬空前置／循环依赖／position 冲突 |
| `docs/PARALLEL-WORK.md` §3.6 | 100 节点 → 10 包／3 波／5 工作树的落地方案 |

**用法**：改任务前先看 `requires`，别自己重新推前置；改完跑一遍 §2 的命令，
确认手写版的 `required_missions` 与草图的边一一对得上。

## 4 当前版（11-20b）与实现的差异

- 拓扑 100 节点；已实现 11（北线 7：征伐瓦剌→斡难河源→罢黜伪元→西出阳关→夷灭瘸跛／确立王化→惩戒德里；
  西南 4：四讨麓川／石烂江枯／安抚缅甸／三宣六慰）；待写 89。
- 新增 16：军制 5、科举 4、海运 1、倭寇 1、河套 1、清丈 1、投献 1、国本 2。
- 土木四节点（土木之变／周公称王／保卫北京／再议太子）不在本版；见 `tumu-line-holdout.md`。
- 5 组 `branchSets` 的路线名仍是占位（「新的分支／路线 A／路线 B」），
  但事件文件是可跑模板；实际只挂了 4 个节点，落地时按 route 重建分组。
- 名字与实现不完全一致：拓扑叫「渡河立碑」，实现叫「石烂江枯」——
  11-20b 已把拓扑名改为「石烂江枯」，11-20 及更早快照保留旧名。
- 条件与数值不在 json 里；以 `docs/DECISIONS.md`、`docs/AUTHORITY.md` 为准。
