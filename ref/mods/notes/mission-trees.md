# 任务书实测笔记：原版六家 + 三个中文大明 mod

> `[AI 2026-11-07]` 本文是**读取结果**，不是设计决定。所有数字由 `tools/mission_stats.py` 从文件里算出，方法在 §0，可复算。
> 出处格式按 `ref/README.md` §3：对象 + 位置 + 版本。

## 0 读了什么、怎么读的

| 对象 | 文件 | 版本 |
|---|---|---|
| 奥斯曼 | `missions/DOM_Ottoman_Missions.txt` | EU4 1.37.5（Domination） |
| 俄罗斯 | `missions/DOM_Russia_Missions.txt` | 同上 |
| 西班牙 | `missions/DOM_Spain_Missions.txt` | 同上 |
| 奥地利 | `missions/WoC_Austrian_Missions.txt` | Winds of Change |
| 拜占庭 | `missions/KoK_Byzantine_Missions.txt` | King of Kings |
| 英国/安茹 | `missions/DOM_Britain_Missions.txt` | Domination |
| 原版中国（明/清/诸侯） | `missions/DOM_Chinese_Missions.txt` | Domination |
| 天朝日不落 | workshop `1728520255` / `missions/CE_Ming_Chinese_Missions.txt` | V11.0 |
| 萬方景明 | workshop `2334831204` / `missions/00_1_hf_0*_mng_*.txt` | 1.18.7（其自编号） |
| 经纬万邦 | workshop `3832149216` / `missions/00_cc_ming_missions.txt` | 0.16.1 |

方法：`tools/mission_stats.py` 是一个括号解析器，不靠攻略或 wiki 转述。它把每个 `series` 取出 `slot` / `potential` / 子任务，再统计 `position`、`trigger`、`effect` 里的字段。复算：

```
python tools/mission_stats.py DOM_Ottoman_Missions.txt
```

## 1 硬结构（引擎层，非风格）

| 事实 | 证据 |
|---|---|
| 面板默认 **5 列** | `interface/countrymissionsview.gui:316` `max_slots_horizontal = 5` |
| 列数可改到 **8** | 经纬万邦 `interface/countrymissionsview.gui:334` `max_slots_horizontal = 8`（只改这一个文件） |
| 格子尺寸固定 | `slotsize = { width = 104 height = 152 }`（两版同值） |
| `position` 是行号，原版最大 **23** | 全原版 `grep position` 统计 |
| 行号可到 **40** | 萬方景明 `00_1_hf_08_mng_player.txt` |
| 一个 `slot` 可挂多个 `series`，靠 `position` 错开共存 | 拜占庭 slot 4 同时有 `MEE_BYZ_defense_4`（pos 1）与 `MEE_BYZ_conquest_4`（pos 3-8） |
| `generic = no` 关掉通用任务填充 | 各国树首行都有 |
| `has_country_shield = yes` 显示国徽 | 同上 |
| 完成条件 `trigger`，奖励 `effect`，AI 权重 `ai_weight` | 结构 |
| 时限字段 `completed_by` | 全原版 255 处；天朝日不落用它做史实章节过期 |

**推论（`[AI]`）**：任务树的"排版"不是审美问题，是**网格占位**问题。写多少任务、分几列、每列几行，是三个独立数字，可以事后调。

## 2 规模对照

| 树 | 行数 | 任务 | 行/任务 | 唯一奖励修正 | 永久占比 |
|---|---|---|---|---|---|
| 原版中国（明清诸侯合计） | 7480 | 83 | 90 | 52 | 36% |
| 奥斯曼 | 5865 | 76 | 77 | 35 | 48% |
| 俄罗斯 | 5098 | 74 | 68 | 55 | 40% |
| 英国/安茹 | 4853 | 76 | 63 | 43 | 47% |
| 西班牙 | 4638 | 77 | 60 | 48 | 26% |
| 奥地利 | 4251 | 59 | 72 | 31 | 43% |
| 拜占庭 | 4152 | 61 | 68 | 50 | 38% |

**读法**：一棵"完整国家"的任务书 ≈ **60–80 个任务 / 4200–7500 行脚本 / 30–55 个专属修正 / 5 列 × 15 行左右**。本地化另有 300–400 行（`localisation/domination_l_english.yml` 里 `tur_*` 共 368 行）。

这是**一个国家的全部内容量**。我们若按这个量级做大明，等于把原版一个 DLC 国家的预算花在一个国家上。

## 3 六家各在干什么（不是"讲什么历史"，是"逼玩家做什么"）

### 奥斯曼 76：把"帝国会腐化"也做成任务

结构：5 条征服行（欧洲/非洲/埃及/阿拉伯/波斯）+ **5 条"停滞"行**。

停滞行的门控是 `has_country_flag = tur_unlocked_disaster_missions`（`DOM_Ottoman_Missions.txt:1079` 附近），即**灾难触发后才出现**。内容全是"处理耶尼切里"：`tur_oppose_the_janissaries` → `tur_establish_the_new_army`，要求 `estate_loyalty = { estate = estate_janissaries loyalty = 80 }`、`legitimacy = 90`、`monthly_mil = 9`。

另有 `tur_issue_the_kannuname`（slot 4, pos 13）：要求 **10 个"非国教省份"建 courthouse/town_hall**，奖励走 `add_government_reform = fiqh_laws_reform` 或 `sufism_decree_reform`（二者互斥，`:3889` / `:3905`）。

→ 这是唯一一家把**衰退**写进任务书的。它承认"你打得越大越会烂"，并给了一条治理线。

### 俄罗斯 74：扩张 = 发宣称 + 接纳文化 + 推改革

- `add_russian_claim` **69 次**（按区域批量给宣称）
- `add_accepted_culture` **31 次**
- `change_government_reform_progress = 50 / 75`（`:3518`、`:3576`、`:4918`）

→ 它的"变大"不是靠 CB，是靠**任务直接给宣称**；"消化"不是靠转文化，是靠**接纳**。

### 西班牙 77：用联姻代替征服

- `add_permanent_claim` **128 次**（六家里最多）
- 与 `personal_union` / `claim_throne` / `add_heir` 相关的行 **29 处**
- `change_ruler_stat` **15 次**

→ 西班牙树的一半在经营**王朝**，不是经营军队。

### 拜占庭 61：按"区"给宣称 + 原生分支

- `give_claims = { area = ... }` **93 次**（脚本体积因此只有 4152 行却覆盖整个地中海）
- `BYZ_theme_system`（pos 14）完成后直接 `enable_branching_mission_review = { key = BYZ ai_event_id = ... }`，开出**军区改革分支**
- 同一批位置有两套并行系列：`MEE_BYZ_military_centralized_4` / `MEE_BYZ_military_decentralized_4`（pos 15 同一格）

→ 61 个任务能做完整复兴叙事，靠的是**批量宣称 + 二选一分支**，不是任务数量。

### 英国/安茹 76：议会法案是奖励

- `unlock_issue` **19 次**，包括 `acts_of_taxation`、`act_of_representation`（`:1690-1691`）
- 同一格有三套并行系列：`eng_row_*` / `gbr_row_*` / `ave_row_*`，靠 tag 切换
- 大量 `add_province_modifier`（19 次）

→ 它的"政体演进"不是数值，是**多出可选的议会法案**。这是"奖励一个新动词"的典型。

### 奥地利 59：59% 是征服，21 处联姻/共主

→ 六家里最"地图填色"的一棵，但仍靠 `imperial_authority` 与联姻撑起"不战而合"。

### 原版中国 83：比欧洲树更内政

征服 30%、经济 26%、内政 25%。→ 原版给中国的底子本来就是"运营型"，不是"扩张型"。

## 4 奖励长什么样（全库量化）

`common/event_modifiers/01_mission_modifiers.txt` 共 **3055** 个任务修正：

- 结构极简：**1439 个只有 2 个键，1089 个只有 1 个键**，3 键以上只占 17%
- 时长：`duration = -1`（永久）**43%**；其余以 10 / 15 / 20 / 25 年为主，最长 100 年
- 最常用键：`local_development_cost` 154、`trade_efficiency` 133、`diplomatic_reputation` 122、`tolerance_own` 118、`land_morale` 116、`prestige` 104

→ **任务树的强度来自几十个 5–10% 的小修正叠加，不来自单点大 buff。** 单个任务的奖励窄到只有一两个数字。

## 5 条件长什么样（触发条件分类占比）

| 树 | 征服/占有 | 军队 | 经济 | 内政 | 宗教 | 外交 |
|---|---|---|---|---|---|---|
| 奥地利 | 59% | 8% | 18% | 1% | 1% | 5% |
| 西班牙 | 50% | 6% | 16% | 6% | 7% | 1% |
| 奥斯曼 | 40% | 5% | 9% | 18% | 13% | 10% |
| 英国 | 40% | 10% | 11% | 11% | 1% | 5% |
| 俄罗斯 | 36% | 5% | 8% | 17% | 4% | 1% |
| 拜占庭 | 32% | 13% | 24% | 4% | 8% | 6% |
| 原版中国 | 30% | 14% | 26% | 25% | 2% | 9% |
| 经纬万邦 | 23% | 2% | 38% | 11% | 0% | 16% |
| 萬方景明 | 39% | 0% | 10% | 6% | 0% | 24% |
| 天朝日不落 | 10% | 2% | 4% | 12% | 1% | 11% |

（一条任务可命中多类，故列和不为 100%。未命中任何类的多是"靠 flag/事件"的条件。）

**两种范式都存在**：原版"地图上推进"（30–59% 征服），天朝日不落反过来（10% 征服，靠外交与内政）。这不是对错，是选哪条。

## 6 三个中文 mod 的排版

**天朝日不落**（70 任务 / 5 列 / pos 1–22）
- 5 个 series，一列一条线，每列 10–20 个任务
- 开场是 **1368 史实线**（洪武统一），用 `completed_by = 1387.1.1` 之类的时限让早段**在 1444 开局后自然过期**
- 门控只有一个 flag：`NOT = { has_country_flag = CEBM_mng_missions_flag }`

**萬方景明**（年号章节，合计 ~120 任务）
- 一个年号一个文件：洪武 33 / 永乐 21 / 正统 10 / 景泰 / 天顺 / 建文 / 仁宣 + `mng_player` 58 + hidden
- 但 `potential` 里**只写 `tag = MNG`**，年份条件被注释掉了（`00_1_hf_05_mng_zhengtong.txt:6-10`）
- 排布：年号章节占 pos 1–22，长线"玩家线"占 pos 24–40 —— **用行号的高低讲时间先后**

**经纬万邦**（384 任务 / 8 列 / 128 series）
- 改 gui 到 8 列
- 每个分支点三套同位置系列：`cc_ming_council_a_1` / `_b_` / `_pending_`（均为 pos 8–15），靠 flag 决定显示哪一套
- `pending` 的定义：A、B 两个 flag 都没设时才显示 → 这就是"还没选"的状态

## 7 可直接借用的字段（不用抄代码，只需知道它存在）

| 想做的事 | 字段 | 定义位置 |
|---|---|---|
| 一次给一整个地区的宣称 | `give_claims = { area = X }` | `common/scripted_effects/00_scripted_effects.txt:6565`（转 `give_area_claims`） |
| 任务直接发政府改革 | `add_government_reform = X` | 奥斯曼 `:1505, 2023, 3889` |
| 只推进改革进度 | `change_government_reform_progress = N` | 俄罗斯 `:3576` |
| 奖励一个新法案选项 | `unlock_issue = { issue = X }` | 英国 `:1690` |
| 完成任务后开"选分支"界面 | `enable_branching_mission_review = { key = XX ai_event_id = ... }` | 拜占庭 `BYZ_theme_system`；UI 在 `common/custom_gui/mission_previews.txt` |
| 时限（过期即不可接） | `completed_by = 年.月.日` | 原版 255 处 |
| 换政体/换 flag 后刷新面板 | `swap_non_generic_missions = yes` | 原版中国 `:6722` |
| 防止"预览分支"时误判完成 | `not_in_mission_preview_mode = { key = GBR }` | 英国 `:1668` |

**原生分支系统**（1.37 才有）：`common/custom_gui/mission_previews.txt` 定义了 3 个 batch × 最多 5 个 branch 的按钮；原版有 15 个文件在用，每国 1 次。属于"有、但用得很少"的功能。

## 8 我读出来的"任务书语法"（`[AI]`，归纳，未批准）

1. **一个任务 = 现在能做的一个动作 + 立刻兑现的一个小奖励 + 新开的一个口子。** 三段缺一段，这条任务就是填充物。
2. **史实只提供三样东西**：条件（谁、在哪、什么时候）、名字、奖励的味道。它**不提供**"为什么现在要做这件事"——那是机制给的。
3. 强树都在回答"**下一步干什么**"，不在回答"历史上发生了什么"。奥斯曼的停滞行是最明显的例子：历史上没有"任务"，但它把"帝国会烂"变成一个可以现在动手的问题。
4. **分歧点用"同位置多变体"表达**，不要开两棵树。拜占庭的 centralized/decentralized、经纬万邦的 a/b/pending 都是这个做法。
5. 规模感：60–80 任务 / 4–5 列 / 15 行，是原版给一个国家的上限区间。

## 9 未确认 / 要实测

- `completed_by` 过期后是"消失"还是"变灰"——文档说消失，未在游戏里验证。
- 原生分支系统在 1.37.5 玩家端是否稳定（15 个文件各用 1 次，样本少）。
- 8 列是否只需改一个 gui 文件（经纬万邦只改了 `countrymissionsview.gui`，但可能靠其它 mod 配合）。
- 萬方景明 pos 到 40，UI 是否需要滚动/缩放配套。

## 10 与本项目的接口（只列对接点，不含方案）

| 我们的东西 | 对应的原版机制 | 状态 |
|---|---|---|
| 五块范围要落成任务 | series + slot + position | 已有覆盖脚本 `tools/make_missions_blank.py` 把大明清空 |
| 「守内虚外 / 扩张」重大分歧 | 原生分支系统 或 a/b/pending 三态 | 未定 |
| 终局方向 | 同上 | 数目与结构均未定 |
| 宗教主线 | 任务奖励可用 `add_government_reform` / `unlock_issue` 表达"制度化" | 未定 |
| 1540 / 1560 窗口 | `completed_by` 可做硬时限 | 未定 |

## 11 任务树工作流：工坊画图 → 仓库写条件（2026-11-11 西南任务链沉淀，MPL-2.0 公开，任何人/任何 AI 可照做）

> 这一节回答「怎么从一张任务树草图，走到游戏里能跑的任务」。前面的 §1–§10 是「读别人任务树的笔记」，这一节是「自己写任务树的固定流程」，两者配合看。

### 11.1 两套东西，职责严格分开

| | 工坊包（用户草稿） | 仓库源码（真正生效） |
|---|---|---|
| 在哪 | 用户桌面，如 `Desktop/mission/` 里的 `EU4_新的任务树.zip` | 本仓库 `src/missions/` |
| 是什么 | Mission Forge（任务工坊）导出的包 | `mod/missions/DOM_Chinese_Missions.txt` 的唯一源码 |
| 用途 | **只当拓扑草稿**：用户用它拖出「哪些任务、谁依赖谁」 | 逐条写 `trigger`/`effect`/本地化，真正进游戏 |
| 命名 | `forge_task_xxx`、`forge_branch_x`（工坊自动生成） | `lixue_<拼音>`（AGENTS §7 铁律） |
| 进不进 git | **不进** | 进 |

**铁律：工坊包本身不上传、不直接当 mod 用。** 它有价值的部分只有一件事——**任务拓扑**（节点 + 依赖箭头）。代码一律在仓库里用 `lixue_` 规范重写。这一条是 2026-11-11 踩出来的：我一度把代码直接写进解压后的工坊包（`Desktop/mission/_extracted/...`），命名、目录、依赖全错位，后来整个迁回仓库返工。**记住：工坊包只读，不写；仓库只写，不碰工坊包。**

### 11.2 从工坊包拿到「拓扑 + id 映射」

工坊包解压后长这样（以 `eu4_forge_forge_mng_missions` 为例）：

```
missions/forge_mng_missions.txt     # 工坊生成的占位任务（trigger/effect 都是空的）
project.eu4tree.json                # 可重新编辑的工程文件 ← 拓扑和 id 映射都在这里
events/forge_branch_*.txt           # 分支二选一事件（工坊生成）
localisation/replace/               # 标题/描述（三字节转码，乱码是正常的）
interface/                          # 加宽任务界面
```

**关键：`project.eu4tree.json` 里 `trees[0].missions[]` 每项的 `id` 就是任务 id，`name` 就是中文名，`groupId`/`position`/`required_missions` 是依赖关系。** 用一段 Python 就能把 id↔中文名↔依赖全部导出来（西南那轮 15 个任务就是这么对上的，如 `forge_task_1phtnty` = 四讨麓川）。拿到这个映射后，工坊包的历史使命就结束了，剩下的全靠它。

### 11.3 用户给条件的方式（约定好了，不用再问）

用户用**「缩进 = 嵌套层级」的纯文本自然语言**给条件，不是 Python、不是代码。固定几个词：

| 用户写法 | 含义 |
|---|---|
| 以下条件**至少满足一个** | `OR = { ... }` |
| 以下条件**全部满足** / **必须满足** | 默认 AND（可省） |
| **所有** X 地区国家 / **每个** | `every_country` + `capital_scope region` |
| **任一** | `any_country` |

例（用户原话风格）：
```
以下条件至少满足一个：
    所有缅甸地区国家：
        以下条件至少满足一个：
            对大明好感度至少 +150
            是大明的属国
    所有缅甸地区属于明
```
翻译成 `trigger = { OR = { every_country = { limit = { capital_scope = { region = burma_region } } OR = { has_opinion = { who = ROOT value = 150 } is_subject_of = ROOT } } every_province = { limit = { region = burma_region } owned_by = ROOT } } }`。

**这已经是够用、最直观的写法，不需要任何软件。** 别让用户去学 Python/JSON。

### 11.4 落地一条任务/事件的固定顺序

拿到拓扑 + 用户条件后，**每一条任务/事件**按这个顺序走，别再逐条重新查证：

1. **定 id 与命名**：任务键 `lixue_<拼音>`，事件 `lixue_sw.N`（看 EVENTS-INDEX 现用最大号），本地化 `_title`/`_desc`。名字 2–6 字文言（AGENTS §9）。
2. **查引擎事实**：先翻 `ref/notes/ENGINE-FACTS.md`「任务树/西南」节。常用 effect/trigger 已收录：
   - 吞并 CB `cb_annex` · 统治者属性 `change_ruler_stat{type=dip}` · 分离主义 `add_nationalism`/`nationalism` · 自治度 `local_autonomy_above_min` · 朝贡 `create_subject{tributary_state}` · 割地 province scope `cede_province` · 改土归流 `empire_of_china_reform_passed=establish_gaituguiliu_decision` · 汉化 `change_culture=$culture$_new`
   - 没收录的，当场 `grep` 原版 + 参考 mod（莫卧儿 WoC_Mughal、马六甲、天朝日不落、萬方景明），查到文件+行号再写，**不许说「做不到」**。
3. **写任务块**：任务放 `src/missions/missions/DOM_Chinese_Missions.txt` 末尾的 series；状态切换只走 `scripted_effects`；变量夹范围。
4. **写事件块**：任务触发的事件放 `src/court/events/zz_lixue_southwest.txt`（或按主题新文件）；`is_triggered_only = yes`。
5. **写本地化**：中文走 `_local/*.yml` 明文 → `python tools/eu4_loc.py encode`；新文化/变量名也配本地化键（`burmese_new:0 "缅甸"`）。
6. **登记 + build + lint**：`data/modules.json` 加新文件 → `python tools/build_module.py --all` → `python tools/lint.py`（0 错 0 警告）。
7. **回填文档**：EVENTS-INDEX 加事件明细 + `#@ EVENTS` 列表；DECISIONS 记决策；没进游戏写「未实跑」。

### 11.5 关键坑（2026-11-11 踩过，别重犯）

- **工坊包 ≠ 仓库**（§11.1）：把代码写进解压的工坊包是错的，命名/目录/依赖全错位。工坊包只当拓扑草稿，代码只进 `src/`。
- **新文化归入已有文化组 = 整份重定义该组**（同名组覆盖不合并）。要加 `burmese_new` 到 `east_asian`，必须整份复制原版 east_asian 组 + 追加，用 latin-1 读+写（原版 cultures 是 CP1252+转码混合，非 UTF-8）。
- **「割地/河流为界/文化名」这类没定死的**，标 `[AI 数值]`/`[AI 命名]` 先落地再等用户调，别无限追问。
- **任务名「三征/四讨」、文化名、具体地块**这类名字/数量，是用户的地盘（AGENTS §7.3、§9.4），查了史料给候选，但最终名由用户拍板，不许自己定死。
