# ref/mission-forge/ — 任务草图工程（自建，非第三方）

用户 2026-11 用 [Mission Forge] 画的明朝任务树草稿（西南四任务 + 瓦剌十一节点）。
`project.eu4tree.json` 里的 `source` 是 `"自建"`，**作者是我们自己**，所以整份入库不涉及第三方版权——
`ref/README.md` §2「不放整份拷贝」针对的是原版代码和别人的 mod，不针对自己画的图。

## 0 这份草稿是什么、不是什么（先看这里）

用户 2026-11-13 定：

> 「依然是工具画树和参考语法，草稿和方向应该留下（大体上是未来任务，里面描述奖励条件都没有）」
> 「如果没有那个工具很难设计任务数」

**是**：

- **方向**：要做哪些线、先后顺序、哪几处二选一。
- **布局**：`col` / `row` 网格，`col` 落到 series 的 `slot`、`row` 落到任务的 `position`。
- **拓扑骨架**：`missions[].requires` 就是 `required_missions` 的边。
- **语法参照**：导出的 `missions/forge_mng_missions.txt` 是能跑的写法样例。

**不是**：

- 不是实现。最终以 `src/missions/missions/` 为准，id 两边**没有对应关系**
  （草稿是 `forge_task_1phtnty` 这种自动 id，正式是 `lixue_*`）。
- 不是数值与判定。15 个节点的 `requirements` 字段**全为空**，`rewards` 只有 2 个节点写了
  `country_event`，其余空着。条件、奖励、史料依据在 `docs/archive/spec-missions*.md` 与
  `docs/DECISIONS.md`，落地时才写。
- 不是当前进度。15 个节点里已实现 4 个（西南链），其余是**未来任务**。

**拓扑保持简单**：草稿只画主干与分支（15 节点 / 16 条边），判定细则不进草图。
一是画细了 Forge 里就看不清，二是判定要反复试，写在文档和代码里改起来更快。

**列数**：草稿的 `col` 用到 7、8 列。原版面板上限 5 列
（`interface/countrymissionsview.gui` 的 `max_slots_horizontal = 5`），
**我们自己的面板已经改成 10**（`mod/interface/countrymissionsview.gui:327`，
由 `tools/widen_missions_view.py` 生成，1024 → 1544 像素），所以 7、8 列在本仓库能显示。
前提是这个 `interface` 文件真的被加载——被别的界面 mod 覆盖就会退回 5 列，后几列看不见。

## 1 目录

```
mng-draft/
├── project.eu4tree.json              Forge 工程文件，**拓扑在这里**
├── missions/forge_mng_missions.txt   Forge 导出的任务脚本（手写版的对照基线）
├── events/                           导出的事件（3 组二选一分支 + 西南事件）
├── localisation/replace/             导出的本地化
├── common/、history/                 导出时建的国家（孟卯 MMA）
├── interface/                        导出时的任务面板 gui/gfx（面板加宽的另一份参照）
└── forge-package-README.txt          Forge 编译包自带说明（原名乱码，已改名）
```

## 2 拓扑在哪（有，不是只有格子）

三层数据，都在 `trees[0]` 里：

| 字段 | 含义 | 落到 EU4 脚本 |
|---|---|---|
| `missions[].col` / `.row` | 网格坐标 | `col` → series 的 **`slot`（列）**；`row` → 任务的 **`position`（层）** |
| `missions[].requires` | 前置任务的 id 数组，即**有向边** | `required_missions = { … }` |
| `branchSets` | 二选一分支组：初始 / 路线 A / 路线 B，按 `group` 归类 | 分支事件 + `has_country_flag` |

注意 `col` 不是「第几列任务」，而是 **series 的 slot**：同一个 `col` 的所有任务必须写进同一个 series 块。
这一点在 `src/missions/README.md`「结构映射」里也是这么定的。

按名字打印邻接表（在仓库根目录跑）：

```bash
python -c "import json;d=json.load(open('ref/mission-forge/mng-draft/project.eu4tree.json',encoding='utf-8'));t=d['trees'][0];n={m['id']:m['name'] for m in t['missions']};[print(f\"slot{m['col']} row{m['row']}  {m['name']:<6}  <- {[n.get(r,'?'+r) for r in m['requires']]}\") for m in t['missions']]"
```

## 3 与仓库代码的对应

| 仓库位置 | 对应这份草图的什么 |
|---|---|
| `src/missions/missions/DOM_Chinese_Missions.txt` | 手写实现（最终以它为准） |
| `src/missions/README.md` | 写任务的规则：col→slot / row→position、验证三步 |
| `tools/widen_missions_view.py` | 面板加宽；`interface/` 里的 gui/gfx 是同一件事的另一份参照 |
| `docs/archive/spec-missions-north.md` | 瓦剌十一节点的结构、史实、文本（讨论稿，未实现） |

**用法**：改任务前先看 `requires`，别自己重新推前置；改完之后用 §2 的命令跑一遍，
确认手写版的 `required_missions` 与草图的边一一对得上。手写版的拓扑体检用
`python tools/mission_graph.py --check`（悬空前置 / 循环依赖 / position 冲突 / potential 恒假）。

## 4 已知与当前实现的差异

- 草稿 15 个节点，已实现 4 个（西南链）；其余 11 个是北线（瓦剌 / 土木 / 元朝之论），
  只有位置与名字，是**未来任务**。
- 西南四任务在草稿里是 `col 1 / col 2`（四讨麓川 col2 row1、渡河立碑 col1 row2、
  安抚缅甸 col2 row2、三宣六慰 col2 row3），与仓库实现拆成 `slot 1 / slot 2` 两个 series **正好对应**。
  北线 11 个节点占 `col 4–8`，尚未落地。
- `requirements` 字段 15 个节点**全为空**；`rewards` 只有 2 个节点有内容
  （征伐瓦剌、元朝之论各带一个 `country_event`），其余全空。条件和数值都在文档里，不在 json 里。
- 草图的三组 `branchSets` 名字还是占位（「新的分支 / 路线 A / 路线 B」），内容未定。
- 草图的奖励/条件是文字草稿，仓库实现已按后续决定改过（军力 100k、附庸不占外交槽等），
  以 `docs/DECISIONS.md` 为准，不以这份 json 为准。
