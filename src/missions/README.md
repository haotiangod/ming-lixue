# 任务模块导览（src/missions）

> 只做索引与「怎么写不踩坑」，不重复引擎细节。引擎事实的唯一出处是 `ref/notes/ENGINE-FACTS.md`
> （「任务树结构」「任务 tooltip 与地图高亮」两节）；踩过的具体事故在 `docs/AI-ERRORS.md` P26–P30。
> 本文件照 `src/religion/README.md` 的范本写。

## 这个模块做什么

大明（MNG）的任务树。原版 MNG 任务已被清空（`missions/00_Generic_missions.txt` 的通用系列、
`Asian_Missions.txt` 的亚洲系列都对 MNG 关闭，见 §「关掉原版系列」），目前只实装西南战役链一条：

```
        四讨麓川 (col2,row1)
        ├── 石烂江枯 (col1,row2) ─┐
        └── 安抚缅甸 (col2,row2) ─┴── 三宣六慰 (col2,row3)
```

## 文件 → 职责

| 文件 | 职责 |
|---|---|
| `missions/DOM_Chinese_Missions.txt` | 当前唯一在写的任务文件；西南链在文件末尾（`lixue_sw_col1` :7516 / `lixue_sw_col2` :7560） |
| `missions/00_Generic_missions.txt`、`Asian_Missions.txt` | 原版通用系列，已在 `potential` 里加 `NOT = { tag = MNG }` 关掉；两份都由 `tools/make_generic_missions_blank.py` 从原版生成，**不要手改** |
| `common/subject_types/zz_lixue_subject_types.txt` | 自定义属国 `lixue_vassal`（附庸，但 `takes_diplo_slot = no`） |
| `common/scripted_effects/` 与 `common/scripted_triggers/` 下的 `zz_lixue_removed_areas.txt` | 旧 area 名忽略层，配合 `tools/make_area_stubs.py`（见 AI-ERRORS P27） |
| `interface/countrymissionsview.gui` 与同名 `.gfx` | 任务面板加宽（1024→1544），由 `tools/widen_missions_view.py` 生成，**不要手改** |

## 写一个任务的顺序

1. **先定结构再写字**：来源是 `ref/mission-forge/mng-draft/project.eu4tree.json`
   （Mission Forge 工程，用工具画树；定位与边界见 `ref/mission-forge/README.md` §0——
   草稿只给方向和布局，`requirements` / `rewards` 是空的，条件与数值落地时才写）。
   json 的 `col` → series 的 `slot`，`row` → 任务的 `position`。**col 相同的任务必须同属一个 series**，
   否则引擎会把它们排成两列。
2. **series 头**固定四行：`slot` / `generic = no` / `potential = { tag = MNG }` / `has_country_shield = yes`。
3. **任务块**：`icon` / `position`（层号，同层同值）/ `required_missions` / `trigger` / `effect` / `ai_weight`。
4. **trigger 只写 trigger 语言**：`all_country` / `any_province` / `all_owned_province`，条件直写，
   **没有 `limit`**（`limit` 只在 effect 的 `every_*` / `if` 里合法）。写错会让解析器失步，
   整个任务块被丢弃——表现为「任务不显示」，而不是报错弹窗。
5. **effect 里要写人话**：引擎自动生成的 tooltip 经常读不通（见下节），用
   `custom_tooltip = <键>` + `hidden_effect = { … }` 顶替，真正改值放 hidden 里。
6. **`provinces_to_highlight`** 是 task 层字段，用来在点击任务时点亮地图上的缺失省份；
   写 `region = X` + `NOT = { owned_by = ROOT }` 这类条件即可。
7. **本地化**：只改 `_local/zz_lixue_schools_l_english.yml` 明文，然后
   `python tools/eu4_loc.py encode _local/… mod/localisation/…`；不要手改 `mod/localisation/`（那是编码产物）。

## 已验证的坑（都踩过，别再踩）

| 坑 | 事实 | 出处 |
|---|---|---|
| 面板只出一列 | **列 = series 的 `slot`**，`position` 是层号不是序号；要横向多列只能拆多个 series | ENGINE-FACTS「任务树结构」；原版 `00_Generic_missions.txt` 注释 `slot = 2 #ie, second upper left column` |
| 「前置没做完就不显示」 | **假**。`required_missions` 只管连线与解锁，不影响显示；开局就能看到后置任务（我据此清空过前置，把四个任务改成互相独立，已 revert） | AGENTS.md P0.4 已证伪记录；commit `49dae5f` |
| `every_country` 写在 trigger 里 | 不存在。trigger 用 `all_country`，且**不带 `limit`** | error.log `Unknown trigger type. Key: every_country` → 整块任务被丢弃（P28） |
| 「首都在缅甸区域」的 tooltip 读成「首都在顺天府」 | `capital_scope` 在 tooltip 里**固定用 ROOT 的首都**填充，是渲染行为；条件本身是对的 | 规避：`custom_trigger_tooltip` 整块包住（原版 `00_Generic_missions.txt:142-151`） |
| 「把卑谬变成附庸」 | `create_subject` 的引擎文案是 `CREATE_SUBJECT`「把`$WHO$`变成`$TYPE$`」，在 `every_country` 里 `$WHO$` **只取最后遍历到的一国**，13 国全变会被写成 1 国 | 中文补丁 `3813976975/localisation/mandate_of_heaven_l_english.yml:41`；规避同下条 |
| effect tooltip 想列出国家名 | 做不到动态列表，`$变量$` 在 task tooltip 里原版 **0 用例**。只能靠 `custom_tooltip` 写文字 + `provinces_to_highlight` 高亮 | ENGINE-FACTS「任务 tooltip 与地图高亮」 |
| `create_subject` 的 scope 写反 | `create_subject` 的当前 scope 是**宗主**，`subject =` 才是变的那个。写反后任务奖励显示成「把明变成朝贡国」 | 原版 `EMP_Hansa_Missions.txt:1222-1224`、`Malacca_Missions.txt:433-438` |
| 面板加宽后文字被截断 | 宽度受三处硬上限约束：`countrymissionsview_missions_gridbox_listbox` 的 `size.x`、`maxWidth`、`max_slots_horizontal` | ENGINE-FACTS「任务树结构」最后两行；用 `tools/widen_missions_view.py` 一次改齐 |
| 删 area / region 后一堆 `Unknown effect type` | 原版脚本里 `NAME_area = { … }` 是作用域形式，名字缺失会让解析器**失步**，同文件后续内容全丢；`area = NAME_area` 参数形式则是**静默失效** | P27；`tools/rebuild_han.py` 现在保留空 area 块 |

## 验证怎么做（三步，缺一步就不算验过）

```bash
PY=python                       # 任意 Python 3.10+，不要用沙盒自带的
"$PY" tools/eu4_loc.py encode _local/zz_lixue_schools_l_english.yml mod/localisation/zz_lixue_schools_l_english.yml
"$PY" tools/build_module.py --module=missions     # src → mod/
"$PY" tools/build_module.py --check               # 必须「全部一致」
"$PY" tools/lint.py                               # 只查括号+编码，查不出「名字不存在」
```

然后**必须进游戏**并读
`%USERPROFILE%/Documents/Paradox Interactive/Europa Universalis IV/logs/error.log`
（macOS/Linux 对应 `~/Documents/Paradox Interactive/Europa Universalis IV/logs/error.log`）：

- 只认**根因行**：同一文件里第一条 `Unknown trigger type` / `Unknown effect type`。
  后面的 `Unexpected token` 是级联噪音。
- 面板「显示不全」的排查顺序：① error.log 有没有我们文件的 Parsing Error → ② `slot`/`position` 分层
  → ③ 才是 UI 宽度。
- tooltip 读不通一律先怀疑引擎自动文案（`CREATE_SUBJECT` / `VASSALIZE` / `change_variable` 等），
  不是条件写错。

参考工具（只读原版，用来对照写法）：`tools/mission_stats.py`、`tools/mission_dump.py`、
`tools/mission_rewards.py`（三者 `BASE` 指向原版 `missions/`，不碰我们的文件）。

## 关掉原版系列

`generic = yes` 的 series 只要 `potential` 为真就显示；`generic = no` **不具排他作用**（它只说明
「本系列不是通用任务」）。原版通用任务占 slot 2/3/4（`military_missions` / `diplomatic_missions` /
`administrative_missions`），亚洲系列占 slot 5。我们的 series 也用 slot 1/2，所以必须把这四个系列
对 MNG 关掉，否则会抢同一列。

关法不是删文件，而是**在 `potential` 里加一条 `NOT = { tag = MNG }`**（`make_generic_missions_blank.py`
从原版整份复制后插入）。别手改那两份文件——原版更新后重跑脚本即可。

## 改东西前看哪

- 引擎行为有疑问 → `ref/notes/ENGINE-FACTS.md`，**别反推**（P0.4 的教训就是从「原版都这么写」反推语义）。
- 改之前先看排期 → `docs/PROGRESS.md` §7 里程碑表 + §13 待排期清单。
- 想加宽/改面板 → `tools/widen_missions_view.py`，别整份搬工坊文件（第一次那么干时连分辨率档位阈值都改错了）。
