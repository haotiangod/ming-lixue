# 测试 01：v0.1.3 链路验证

`[AI 2026-11-07]` 这一份只验「已做的东西是否真的通了」，不验新内容。目的是在动宗教重写之前，确认底座不塌。

> **2026-11-09 注**：本地化文件已改名 `zz_lixue_schools_l_english.yml`，且内容改为中文三字节编码。
> 原文里「目前全是英文」「显示 Lixue」这类说法已过时；下面各验证项本身仍有效。

**版本**：`mod/descriptor.mod` v0.1.3
**改动范围**：宗教改名 + 图标 + 国是五档 + 乙轴 + 三派学说 + 任务面板对大明关空 + 宗教块占位修正（`tolerance_own = 1`）
**未做**：宗教语义重写、经学、灾难、终局、大部分任务树

---

## 0 当前环境（已核对）

| 项 | 状态 |
|---|---|
| 部署 | `~/Documents/Paradox Interactive/Europa Universalis IV/mod/ming_lixue.mod` 存在，`path` 指向仓库 `mod/` |
| 启动器启用 | `dlc_load.json` 启用 **2 个**：`ming_lixue.mod` + `ugc_2976470733.mod`（Chinese Language Mod for 1.37，v3.11.6） |
| 仓库 HEAD | 与远端同步（见 `git log -1`） |
| 上次游戏日志 | `logs/error.log` 14 万行，**其中 0 处提到 lixue**（但那次启动未启用本 mod，只能说明无历史残留） |

**测试环境是干净的**：只挂汉化和本 mod，冲突面最小。

---

## 1 静态检查（已跑完，不必重复）

| 检查 | 结果 |
|---|---|
| 任务系列关空 | **17 个全关**：`Chinese_Missions.txt` 2 个（`chinese_missions_1/2`）、`DOM_Chinese_Missions.txt` 15 个（`ming_missions_1`、`1_b`、`1_c`、`2`、`2_b`、`3`、`3_b`、`4`、`4_generic`、`4_dynamic_1/2`、`4_b`、`4_moh`、`5`、`5_b`） |
| 未关的系列 | `chinese_kingdoms_1..5`、`DOM_Qing_*` —— **故意不关**，只改大明 |
| 宗教块改动 | 与原版 diff 仅 **1 行**：`confucianism` 块内加 `tolerance_own = 1`（`:1559`） |
| 本地化 | `replace/zzzz_lixue_override_l_english.yml` 里 `confucianism:0 "理学"`（三字节编码）；其余文案在 `zz_lixue_schools_l_english.yml`，**目前全是英文** |
| 语法自检 | `tools/lint.py`：0 错 1 警告（`confucianism` 键在两个文件重复，属预期——`replace/` 那份是覆盖用） |

**预期里要接受的一件事**：国是名、学说名、决议名现在都是英文（`State Doctrine: Son of Heaven` 等）。不是 bug，是文案还没写。

---

## 2 进游戏要看什么

按顺序做，每项记「通过 / 不通过 + 现象」。

### T1 启动层

- 启动器里「Ming Lixue」已勾选，**无红色感叹号**（有感叹号 = 版本或依赖问题）。
- 进游戏不弹「mod 冲突」窗。
- 退出后查 `logs/error.log` 是否出现 `lixue` 字样。

> 不通过说明：`.mod` 的 `supported_version` 或路径写错，或与汉化 mod 抢同一个文件。

### T2 任务面板（最关键）

- 选大明，开局暂停，打开任务面板。
- **预期：一条任务都没有。**

> 若仍有任务，记下名字。三种可能：
> 1. 有 series 的 `potential` 没盖住（`swap_non_generic_missions` 换上的动态系列）；
> 2. `DOM_Chinese_Missions.txt` 里还有第 16 个 ming 系列没找到；
> 3. **条件写错**——P 语言里「无效条件恒为真」<sup>[PDF §条件与指令]</sup>，写错的一个 trigger 会让任务永远可完成。

### T3 宗教面板

- 国家宗教名显示 **理学**（不是 Confucianism）。
- 宗教图标是**太极图**，不是原版儒教图标。
- 国教修正列表里多一条 **+1 本国宗教容忍**（对比原版：原版无这条）。

> 三条任何一条不成立：分别是本地化 / DDS 图集 / 宗教块覆盖没生效。第三条不成立说明 `common/religions/00_religion.txt` 的整份覆盖被原版压过了。

**T3 有一个已知风险，先记在这里**：`confucianism` 这个键现在**定义了两处**——

| 文件 | 值 |
|---|---|
| `localisation/zz_lixue_schools_l_english.yml` | `"Lixue"`（英文） |
| `localisation/replace/zzzz_lixue_override_l_english.yml` | `"理学"`（三字节） |

`tools/lint.py` 已报这一条警告。按 P 语言的本地化规则是**先抢占后**，而 `zz_lixue` 的字典序在 `zzzz_lixue` 之前——**如果真按先抢占后，赢的是 `"Lixue"`**。`replace/` 目录是否例外，没验过。

所以 T3 的第一条「显示理学」其实同时在验两件事：
- 显示 **理学** → `replace/` 优先级确实最高；
- 显示 **Lixue** → 不走 replace 优先，得把 `zz_lixue_schools_l_english.yml` 里那行删掉（单键单处定义）。

### T4 决议

- 决议列表里有 **3 条国是切换**、**3 条学说切换**，都是英文名。
- 点一次国是切换：档位变化、进入 **10 年冷却**、冷却期两条都不可点。
- 点一次学说切换：扣 **100 ADM + 25 威望**，再点要等 10 年。

> 控制台备料：`add_adm_power 200`、`add_prestige 100`。
> 注意：国是只有**相邻档**能切，两端有额外门槛（当前用 B 轴数值当临时条件）。

### T5 年度结算

- 让时间走一年（1444.11）。应触发隐藏事件 `lixue.1`（「Yearly Account of Assimilation」），B 轴数值 ±1。
- 用控制台 `event lixue.1` 可手动触发，验证事件本身跑得通。

> 不触发：`on_actions` 挂的槽位（`on_yearly_pulse_2`）没生效，或被别的 mod 覆盖。

### T6 存读档

- 存盘 → 退到主菜单 → 读档。
- 检查：国是档位、学说、B 轴变量、冷却 flag 是否都还在。

> 变量丢失 = `check_variable` 的变量名与设置处不一致；flag 丢失 = 用了 `set_country_flag` 但读的是另一个名字。

---

## 3 记录方式

- 截图：任务面板、宗教面板、决议列表、事件弹窗。
- 文字：每项写「通过 / 不通过 / 现象」，不通过时贴 `error.log` 里对应行。
- 结果回填到本文件 §4，并更新 `docs/PROGRESS.md` 的卡点。

---

## 4 结果（待填）

| 项 | 结果 | 备注 |
|---|---|---|
| T1 启动层 | | |
| T2 任务面板 | | |
| T3 宗教面板 | | |
| T4 决议 | | |
| T5 年度结算 | | |
| T6 存读档 | | |

---

## 5 顺带要验的两条（`[AI]`，不在原第 0 步清单里）

这两条来自 `ref/mods/notes/` 的实测笔记，成本低但对后面影响大：

1. **`aspects` 能不能给儒教用**：只要在宗教块里加一个空 `aspects = { }`，进游戏看宗教面板是否多出「信条」区块。**字段能读 ≠ 界面能点**，这个一直没人验过。验完就删。
2. **文件同名 vs 条目同名的差别**：P 语言里，**文件名相同 → 整个文件被后载入者替换**；**文件名不同但条目同名 → `/common` 下许多是「先抢占后」（先载入的赢）**<sup>[PDF §模组的载入逻辑]</sup>。前者解释了我们为什么必须整份复制 `00_religion.txt`；后者提示任务书也许能用小文件只覆盖 1 个 series，不必整份 7480 行复制。**这条值得单独做一次最小实验**，能省掉大量维护成本。

<sup>[PDF]</sup> 指 `P语言：从入门到弃坑.pdf`（Steam@Saltfish，2025-09，CC-BY-NC-SA-4.0）。
