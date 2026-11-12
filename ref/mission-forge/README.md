# ref/mission-forge/ — 任务草图工程（自建，非第三方）

用户 2026-11 用 [Mission Forge] 画的明朝任务树草稿（西南四任务 + 瓦剌十一节点）。
`project.eu4tree.json` 里的 `source` 是 `"自建"`，**作者是我们自己**，所以整份入库不涉及第三方版权——
`ref/README.md` §2「不放整份拷贝」针对的是原版代码和别人的 mod，不针对自己画的图。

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
确认手写版的 `required_missions` 与草图的边一一对得上。

## 4 已知与当前实现的差异

- 草图里西南四任务在 `col` 5–8（与瓦剌共用网格），仓库实现拆成了 `slot 1 / slot 2` 两个 series。
- 草图的三组 `branchSets` 名字还是占位（「新的分支 / 路线 A / 路线 B」），内容未定。
- 草图的奖励/条件是文字草稿，仓库实现已按后续决定改过（军力 100k、附庸不占外交槽等），
  以 `docs/DECISIONS.md` 为准，不以这份 json 为准。
