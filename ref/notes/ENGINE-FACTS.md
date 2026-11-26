# 引擎事实台账

> 只记**当场 grep 到、带文件行号**的原版事实。规则见 `../AGENTS.md` §10。
> 用途：下结论前先查这里；这里没有的，就是没核过，不许当依据。
> 出处路径相对于游戏根目录 `Europa Universalis IV/`。

**分离原则（2026-11-11 立）**：本文件只写「引擎是什么行为」，不写「我们怎么用它」。
凡涉及本仓库的取舍、脚本、文件名，一律落到文末《本项目实现对照（不是引擎事实）》。
理由：事实可以跨 mod 复用、可以被证伪；实现会变，混在一起就没人敢信这张表。

## 已核（2026-11-11，作用域与量词）

| 事实 | 出处 | 备注 |
|---|---|---|
| `all_country` / `any_country` / `all_province` / `any_province` / `all_owned_province` 是**不带过滤的全称 / 存在量词**，作用域是「全世界所有国家 / 所有省份」，无法用 `limit` 缩小范围 | 原版 `missions/` `events/` `decisions/` `common/` 合计 **79 处** `all_country = {`，紧跟 `limit` 的 **0 处** | 想表达「限定域内全部满足」，只能写成**蕴含式**：`all_country = { OR = { NOT = { <不在域内> } <域内条件> } }`。逻辑等价，改不掉 |
| 反例排查：`any_country` 同样不带 `limit`（存在量词也没有过滤参数） | 同上统计口径 | 「存在一个缅甸国家不满足」也要靠 `NOT` 组合表达，不是 `any_country = { limit = … }` |
| 写 `all_country = { limit = { … } }` 会**解析报错**并把后面整段丢掉 | 2026-11-11 实测 `logs/error.log`：`Unknown trigger type. Key: limit, near line: 7577 / 7584` | 不是「静默无效」，是硬错 |
| **`limit` 本身在 trigger 上下文里是合法的**，只要它不是挂在 `all_*` / `any_*` 作用域块内 | 原版 `missions/DOM_Chinese_Missions.txt:97-104`：trigger 里写 `if = { limit = { has_dlc = "Leviathan" }  trust = { … } }` | 所以「`limit` 是 effect 专用」的说法是错的（2026-11-11 更正）。受限的是**作用域块内部**，不是 `if` |
| `region` 可以作作用域遍历其省份：`XXX_region = { type = all  <province trigger> }` | 原版 `missions/01_Russian_missions.txt:313-316`：`ruthenia_region = { type = all  country_or_non_sovereign_subject_holds = ROOT }` | `type = all` 表示「全部满足」，`type = any` 表示「存在一个」。`region` 作用域遍历的是**省份**，判国家属性要回到 `owner` / `all_country` |
| 没有「按国家属性过滤的量词」这种东西（如「所有首都位于 X 区域的国家」） | 见上两条；79 处 `all_country` 无一例带任何过滤 | 这类需求只能用「全称 + 蕴含」表达，或者改用 `region` 作用域遍历省份再判 `owner` |

## 已核（2026-11-11，任务 tooltip 与地图高亮）

| 事实 | 出处 | 备注 |
|---|---|---|
| `capital_scope = { region = X }` 在 tooltip 里**固定用 ROOT 的首都填充**，不是「被遍历对象的首都」 | 2026-11-11 实测：大明视角显示「所有国家（除了明）：首都：**顺天府** 位于地区 缅甸」——顺天府是明自己的首都 | 这是渲染行为，不是条件写错。条件本身的语义是对的，只是提示文字会读成荒谬句 |
| 原版规避这个渲染的手法：用 `custom_trigger_tooltip` 把 `capital_scope` 整块包住 | 原版 `missions/00_Generic_missions.txt:142-151`（`unite_home_region`）：`custom_trigger_tooltip = { tooltip = unite_home_region_ct  capital_scope = { region_for_scope_province = { type = all  owned_by = ROOT } } }` | 这是原版唯一使用该手法的典型场景，可作范式引用 |
| `custom_trigger_tooltip` 会**整块替换**为一句本地化文本，内部条件照常求值 | 同上；另见 `missions/SCA_Teutonic_Missions.txt` 多处 | 代价：被包住的那些原子条件不再逐条显示红绿，只剩整体红/绿。这是显示层取舍，不影响判定 |
| mission 的 tooltip **不支持动态列出具体国家名**：原版 `missions/` 里 `$VAR$` 出现 **0 次** | 全量 grep 原版 `missions/*.txt` 的 `$...$` 形式 | 所以「列出哪几个国家不达标」做不到，只能靠地图高亮（下一条）或文字描述 |
| `provinces_to_highlight` 是 **task 层字段**，点击任务时在地图上高亮符合条件的省份 | 原版 **221 个** `missions/*.txt` 使用；语法见 `missions/00_Generic_missions.txt:128-140` 附近 | 这是「点任务看哪里没做到」的标准手段。可写 `region` / `owner = { … }` 等条件 |
| `trust` 触发器需要 **Leviathan** DLC，原版一律套在 `if = { limit = { has_dlc = "Leviathan" } }` 里 | 原版 `missions/DOM_Chinese_Missions.txt:97-104`、`:118-125` 两处同型 | 裸写 `trust` 在未装该 DLC 时行为未测（见《待验证》）。**2026-11-11 发现，本仓库尚未处理** |

## 已核（2026-11-11，任务树结构）

| 事实 | 出处 | 备注 |
|---|---|---|
| **任务面板的「列」= series 的 `slot`，不是 `position`**。一个 series 内部无论 position 怎么给都只排一列；要横向多列必须拆成多个 series 并各给 slot | 原版自己的注释：`missions/00_Generic_missions.txt` "slot = 2 #ie, second upper left column"；Mission Forge 导出也是把 json 的 `col` 直接映射成 `slot` | 拆 series 是唯一办法，`position` 只控制列内第几行 |
| **`position` 是「层号」，不是序号**：同一层的任务必须写**相同** position，引擎才会横向并排；层内顺序由定义先后决定 | 原版 `missions/DOM_Chinese_Missions.txt` 84 个任务：`chi_independence` 的三个后继全是 `position = 2`；`qng_ten_grand_campaigns` 的三个后继全是 14；`mng_censorate` 的两个后继全是 8 | 写成 1/2/3/4 会把本该并排的同层任务拆成两行，面板上表现为「全挤在最左一列纵向堆成一串」（2026-11-11 实测） |
| **`trigger` 里没有 `every_country` / `every_province` / `every_owned_province`**，这三个是 effect 作用域；trigger 对应 `all_*` / `any_*` | 2026-11-11 实测 `logs/error.log`：`Unknown trigger type. Key: every_country, near line: 7574` → `Failed to create trigger` → 后面整个任务被丢弃 | effect 里 `every_country = { limit = { … } … }` 合法；trigger 里同一位置要换成 `all_country` 且不带 limit |
| **没有 `any_war` 这个触发器**；战争分数要用 `is_in_war = { attacker_leader / defender_leader = TAG  war_score = N }` | 原版 `missions/DOM_Chinese_Missions.txt:2549-2554`（四参数）、`missions/AFR_Kongo_Missions.txt:827-832`（攻守各一条再 OR）；反证：2026-11-11 实测 `error.log`「Unknown trigger type. Key: any_war, near line: 7538」 | 解析错误会**级联**：一个坏触发器让解析器失步，后面整段任务被丢弃，表现为「面板只显示了一部分」 |
| 原版通用任务占 **slot 2/3/4**（`military_missions` / `diplomatic_missions` / `administrative_missions`），`generic = yes` 的 series 只要 potential 为真就显示 | `missions/00_Generic_missions.txt:5-8`、`:193`、`:430`；原版注释原文「if a mission without generic = yes wants this slot then it overrides this」 | `generic = no` 只说明「本系列不是通用任务」，不具排他作用。另有一条 `Asian_Missions.txt`（`asian_missions`，slot 5，`generic = yes`，potential 只要求首都在亚洲）——同样要单独关 |
| 面板宽度受 gui 里三处硬上限约束：`countrymissionsview_missions_gridbox_listbox` 的 `size.x`、`maxWidth`、`max_slots_horizontal` | 原版 `interface/countrymissionsview.gui` | 只改窗口 `size.x` 而不动这三处，窗口变宽但任务仍挤在一列 / 文字被截断 |
| 本 mod 版本 `supported_version = "1.37.*"`，与原版 `launcher-settings.json` 的 `v1.37.5.0` 一致 | `mod/descriptor.mod` | 引用原版 UI 文件时要对版本，1.37 与 1.38 的 gui 不通用 |
| **`slot` 可以大于 5，引擎照列渲染**：本 mod 把北线 series 放在 slot 6，进游戏后该列正常显示 | 2026-11-15 用户进游戏开任务面板：右列 征伐瓦剌 → 斡难河源 → 罢黜伪元 成列显示，左列 slot 1/2 的西南链（四讨麓川、石烂江枯/安抚缅甸、三宣六慰）同时在列；slot 3/4/5 因通用任务对 MNG 关闭而空 | **slot 7 亦已实测**（2026-11-15 同日截图：col2 的 确立王化 与 col1 的 夷灭瘸跛 并排同一行）；slot 8–10 未测，按同机制推定可用；**跨文件**同 slot 仍未测（本线两个 series 同文件，不需要）；**同文件同 slot 多 series 同时生效已实测**（2026-11-16 用户实测：col1／col1b／col3 三个 series 同为 slot 6，选「西讨不庭」后惩戒德里一列照常出现、col1 未被顶掉）；**flag + `swap_non_generic_missions` 可在游戏中途让任务列出现**（同次实测，`lixue_oir.12` 选项一） |

## 已核（2026-11-11，on_action 覆盖语义）

| 事实 | 出处 | 备注 |
|---|---|---|
| EU4 从 **1.36 起**，同名 on_action 跨文件**合并执行**（不再互相覆盖） | EU4 wiki On_Actions 页：「As of version 1.36, On Actions will combine like in CK2. In versions before 1.36, the latest On Action will override the previous ones」 | 1.37 上两个 `zz_*` 文件各自定义的 `on_startup` 会一起跑，也会和原版一起跑 |
| 事件 trigger 用 `is_year = N`（「≥ N」），不是 `year = N` | EU4 wiki Triggers 页：`is_year`「Returns true if the current year is at least X」；原版 `common/religions/00_religion.txt` 有 `is_year = 1539` 等用例 | 中文语法表把 `year` 记为 `is_year` 的别名 |

## 已核（2026-11-11，属国与军力比较）

| 事实 | 出处 | 备注 |
|---|---|---|
| `create_subject` 的**当前 scope 是宗主**，`subject = X` 里的 X 才是「变成属国的那一方」 | `common/peace_treaties/01_make_nahuatl_tributary.txt:41-47`（`ROOT = { create_subject = { subject = PREV  subject_type = nahuatl_tributary } }`）；`events/flavorMNG.txt:1928-1946`（`FROM = { create_subject = { subject_type = vassal  subject = ROOT } }`）；`missions/Malacca_Missions.txt:433-438`（`MNG = { create_subject = { subject_type = tributary_state  subject = ROOT } }`，马六甲成为明之朝贡） | 在 `every_country` 里直接写 `create_subject = { subject = PREV }`，scope 是被遍历国、PREV 是 ROOT，语义**反转**成「ROOT 变成被遍历国的属国」，tooltip 会显示「(A, B, C)：把明变成朝贡国」 |
| `vassalize = X` 在 country scope 把 X 变成本 scope 的附庸；配 `every_country` 可一键附庸整片国家，**不需要判 is_subject** | `missions/EMP_Hansa_Missions.txt:1222-1224`（`every_country = { limit = { is_in_trade_league_with = root }  ROOT = { vassalize = PREV } }`）、`missions/99_Hansa_Missions.txt:1287` 同型 | 原版 limit 只判「是否同贸易同盟」，不判独立性。`vassalize` 是 effect，不走外交行动「必须独立」那套前置 |
| `army_size` 的**值可以是 scope**（tag / root / prev），语义「当前 scope 的陆军规模 ≥ 指定国家的陆军规模」 | `missions/01_Generic_European_Missions.txt:298-308`：`all_neighbor_country = { NOT = { army_size = root } }` = 所有邻国陆军都少于明 | 可做一对一相对比较 |
| **`army_size` 没有系数、不能求和**：全原版 `army_size = {` 零例，无 multiplier 参数；`check_variable` 也只能对字面常量 | 全原版 grep；`check_variable` 一条见本文件「机制 / 效果 / 触发」 | 「明 ≥ 缅甸各国陆军**之和的两倍**」无法直接表达，只能退成「明 ≥ 任何一国」 |
| 属国是否占用外交关系槽由 `takes_diplo_slot = yes/no` 决定（`default` 是 yes，各类型可覆盖）；「属性全同附庸、只是不占槽」的官方做法是 `copy_from = vassal` + `count = vassal` + `takes_diplo_slot = no` | 原版 `common/subject_types/00_subject_types.txt`：`hereditary_pronoia_subject_type`（:1296-1330）、`daimyo_vassal`（:357）都是这三行；`tributary_state`（:848）本身 `takes_diplo_slot = no`；`default`（:94）是 yes 并被 vassal/march 等继承 | 自定义类型可直接被 `create_subject` 创建——天朝日不落用 8 个此类类型，`semi_alliance_state` 被 `create_subject` 用了 68 次 |
| 朝贡国 **`is_subject = yes`**（朝贡是 subject，属「主权属国」） | `common/scripted_triggers/00_scripted_triggers.txt:208-217`：`is_free_or_tributary_trigger` 必须 `OR = { is_subject = no  is_subject_of_type = tributary_state  … }` 才把朝贡算进「可独立外交」——若朝贡本身 `is_subject = no` 就不必单列 | 所以 `is_subject_of = ROOT` **涵盖朝贡**；反过来 `is_subject = no` 的否定是「一个属国都没有」 |
| `country_or_non_sovereign_subject_holds` **不含朝贡**；另有 `country_or_subject_holds`（29 处）、`country_or_vassal_holds`（15 处）两个变体 | 命名与用法见 `missions/01_Russian_missions.txt:25/154/160`、`missions/AFR_Oyo_Missions.txt:301/354`；`common/subject_types/00_subject_types.txt:807-810` 注释把朝贡列成「需特别加入 scripted triggers」的例外 | 「明或其朝贡国持有」写成 `OR = { owned_by = ROOT  owner = { is_subject_of = ROOT } }` 可自证；`country_or_subject_holds` 是否含朝贡未逐字证实，见《待验证》 |

## 已核（2026-11-11，loc 文本排版）

| 事实 | 出处 | 备注 |
|---|---|---|
| `\n` 之后的**前导空格会保留**，但要以 4 个为一级才有缩进效果；1 个空格在游戏里与顶格无差别 | 原版 `localisation/*_l_english.yml` 共 350 条 `\n` + 空格写法，如 `royal_council_interaction_tooltip`：`\n§YCouncil of Finance§!:\n    Possible Advisors: §G+1§!` | 自定义 tooltip 要做「子项」层级，用 4 / 8 空格；`\t` 在原版 0 例 |

## 已核（2026-11-12，好感 / 外交关系 / tooltip 替换）

| 事实 | 出处 | 备注 |
|---|---|---|
| `add_opinion` 的 `modifier` 必须是 `common/opinion_modifiers/` 里定义过的名字；**名称不存在时不报错**，tooltip 会显示成一个莫名其妙的数值 | 全库 grep `opinion_favorable` / `opinion_hostile` **0 处**；原版用的是 `opinion_angry` / `opinion_irritated` / `opinion_upset_pope` 等（`events/*.txt`） | 自定义时字段是 **`opinion = N`**（不是 `value`），见 `common/opinion_modifiers/00_opinion_modifiers.txt:13-15` 的 `rival = { opinion = -100 }` |
| 外交关系上限的 modifier 是 **`diplomatic_upkeep`**（加法），不是 `diplomatic_relations` | 原版汉萨：`common/event_modifiers/01_mission_modifiers.txt:8154-8167` 的 `hsa_northern_alliance_of_trade_cities6_modifier = { diplomatic_upkeep = 6 }`，用于抵消新附庸占用的槽（`missions/99_Hansa_Missions.txt:1299-1306`）；`localisation` 键 `hsa_diplomatic_upkeep_boost_tt` 原文「boost to our Diplomatic Relations to cover part of the cost of maintaining our new vassals」 | `diplomatic_relations` 在原版脚本里**没有任何 modifier 用法**（只作 UI 文案与 `num_of_free_diplomatic_relations` trigger） |
| **同盟一定占外交关系槽，无法豁免**：没有「免费同盟」的属国类型或修正，只能事后补 `diplomatic_upkeep` | 游戏内提示原文 `HINT_DIPUPKEEP_TEXT`：「Alliances, Royal Marriages, Subjects, Guarantees and Military Access all require Diplomatic Relations to maintain… Each Alliance costs Diplomatic Relations to maintain」 | 属国可以通过 `takes_diplo_slot = no` 不占槽（见「属国与军力比较」节），同盟没有对应开关 |
| effect 里想让面板显示人话而不是原始键名，用 **`custom_tooltip = <键>` 紧跟 `hidden_effect`**：`custom_tooltip` 只负责显示一行文本，真正改值放 `hidden_effect` 里 | 原版 `missions/99_Hansa_Missions.txt:1299-1303`：`custom_tooltip = hsa_diplomatic_upkeep_boost_tt` 后接 `hidden_effect = { … add_country_modifier … }` | 这样 `change_variable` 的「将 X 的值改变 N」就不会露出来。`custom_tooltip = { text = … }` 的块形式在原版 events/missions 里 **0 例**，别用 |
| 自定义 event_modifier 需要两个本地化键：`<name>` 与 `desc_<name>` | 原版 `hsa_northern_alliance_of_trade_cities6_modifier` / `desc_hsa_northern_alliance_of_trade_cities6_modifier`（`localisation/*_l_english.yml:4851-4852`） | opinion_modifier 只需要 `<name>:0 "…"`（`rival:0 "Rival"`） |
| `create_subject` 的效果 tooltip 是 `CREATE_SUBJECT`「把`$WHO$`变成`$TYPE$`」；放在 `every_country` 里 `$WHO$` **只取最后遍历到的那一国**，面板把「13 国全变」写成「把卑谬变成附庸」 | 中文补丁 `3813976975/localisation/mandate_of_heaven_l_english.yml:41`：`CREATE_SUBJECT:0 "把§Y$WHO$§!变成$TYPE$。"`；2026-11-11 用户截图实证 | 这是**渲染**，不是只处理了一国。规避：效果整块包 `hidden_effect`，同层挂 `custom_tooltip`（原版 `missions/LVT_Powhatan_Missions.txt:146` 在 `every_province` 里挂 custom_tooltip，但那个块里另有可见效果）。⚠️「body 全隐后括号国家列表还渲不渲染」未实测，见《待验证》 |

## 已核（2026-11-11，地图结构）

| 事实 | 出处 | 备注 |
|---|---|---|
| 1.30 之后**没有** `history/states/` 目录 | 游戏根目录 `history/` 只有 `countries/ provinces/ units/ wars/` 等，无 `states/` | state 由 area 动态派生，改 area 就等于改 state 组成 |
| 原版**陆地** area 最多 6 省（7 省共 20 个） | `map/area.txt` 全量统计：3 省 26 个、4 省 254 个、5 省 269 个、6 省 251 个、7 省 20 个；≥9 省的全是海洋/大洋 | 切省后单个 area 到 12–13 省属异常，应拆 |
| 中国与印度在地图上的**总像素几乎相同**（97941 vs 97959），但中国 110 省、印度 266 省 | `map/provinces.bmp` 按 `definition.csv` RGB 统计 | 印度平均 368 px/省，中国 890 px/省。「细化到印度量级」= 366 省左右 |
| `area.txt` 块名的行内注释是「本区省数」（`yun_gui_area = { #5 (Yun-Gui Hinterland)`） | 同上；原版 `yun_gui_area` 恰好 5 省 | 解析 area 必须先去掉 `#...`，否则 `#5` 会被当成省份 id 5（Värmland） |
| `terrain.txt` 的省份写在 `categories → <地形> → terrain_override` 三层，且 `categories` 本体全是 RGB 数字 | `map/terrain.txt` | 按顶层块找「源省属于哪个地形」会误命中 `categories` |
| 原版 `definition.csv` 的 name、`history/provinces` 文件名、`localisation` 的 `PROV<id>` 三者**经常不一致** | 682：def `Hanyang` / file `Wuchang` / loc `Wuchang`；672：def `Chenzhou` / file `Wulin` / loc `Wuling`；685：def `Huai'an` / file `Yangzhou` / loc `Yangzhou` | 拟名以 `localisation` 的 `PROV<id>` 为准 |
| 同一个省 id 存在两份 `history/provinces/<id> - *.txt` 时，游戏按文件名顺序读，没有「只读一份」的保证 | 实测踩坑：`660 - Sibsongbanna.txt`（旧）与 `660 - Xishuan Banna.txt`（新）并存，归属看着随机 | 改属 / 改名必须把旧文件挪走 |
| `max_provinces` 小于最大省 id 时，超出部分**直接不加载** | `map/default.map` | 新增省必须同步改 |
| 新省要同时进 area / region / climate / continent / terrain / positions / definition / default.map / history / loc，缺一项就表现为「死省」或「兵种漂到海上」 | 逐项实测 | 这是引擎要求，不是我们的约定 |
| **删掉一个 area 会把整份引用它的脚本文件解析废掉**：原版用作用域形式 `NAME_area = { type = all … }`，area 不存在时报 `Unknown trigger type` / `Unknown effect type`，解析器**失步**，把该文件后面所有 mission / event 当垃圾丢弃 | 2026-11-11 实测 `logs/error.log:744-800`；`DH_Mughal_missions.txt` 因此丢了 10+ 条，日志一串 `Unexpected token: mug_*` | **与 lint 无关**：括号和编码都对也会中招 |
| 同一个不存在的 area，**参数形式不报错**：`area = yun_gui_area`、`give_claims = { area = yun_gui_area }` 静默失效，日志 0 条 `Unknown area` | 同上；`events/disaster_ming_crisis.txt:340`、`missions/WoC_Mughal_Missions.txt:2723` | 静默失效比报错更危险——范围变小但不报警 |
| 空 area 块（`xxx_area = { }`）本身合法，原版就有被 `region.txt` 引用的空块 | 原版 `map/area.txt` 的 `netherlands_area` 等 | 所以「重建后变空」不必删，保留空块可避免上面的级联 |
| 原版 `00_cultures.txt` 是 **CP1252/Latin-1 + 特殊转码中文**混合，非 UTF-8 | 整体 UTF-8 解码失败（position 1252 `0xed`） | 读写 cultures 文件要用 latin-1 字节无损 |
| **同名文化组是「覆盖」不是「合并」**：整份重定义 `east_asian` 必须列全所有原成员 | 天朝日不落 `CE_cultures.txt`、萬方景明 `hf_china.txt:1` 均整份重定义 | 往组里加新文化要整份重写，否则原成员丢失 |

## 已核（2026-11-13，事件 / 宣战 / 时间窗）

| 事实 | 出处 | 备注 |
|---|---|---|
| 君主转为将领 = `convert_ruler_to_general = N`（N = 生成时用的陆军传统） | `common/government_reforms/01_government_reforms_monarchies.txt:1856`（`= 50`）、`events/flavorLIV.txt:1347`（`= 100`） | 要指定四维用 `define_ruler_to_general = { fire/shock/manuever/siege/trait }`（`decisions/aztec_decisions.txt:18`）。女性君主另有 `convert_female_ruler_to_general` |
| `declare_war_with_cb = { casus_belli = cb_x  who = <tag> }` 由脚本直接指派 CB，**不检查该 CB 的 `prerequisites_self`** | 工坊 1728520255 `events/CE_MonopolyPrivileges.txt:304-310`：用 `cb_imperial` 宣战，而它自己那份 `cb_imperial` 前置写的是 `dip_tech = 31` | 旁证推断，未在 1.37.5 做「达标/不达标」对照实验。本 mod `zz_lixue_oir.txt` 靠这条在 1449 年用帝国主义 CB |
| `cb_imperial` 前置 = `dip_tech = 23` 或 `invasion_nation = yes`；`war_goal = take_capital_imperial` | `common/cb_types/00_cb_types.txt:503-516` | 占首都即可割地，与 `cb_annex`（`war_goal = annex_country`，吞并全国）不是一回事 |
| 时间窗写法：`is_year = 1449` 语义是「≥ 1449」，**没有「≤」形式**，上界只能取反：`NOT = { is_year = 1454 }` 才是「不晚于 1453」 | 本项目 `src/court/events/zz_lixue_oir.txt`、`zz_lixue_heir.txt` | |
| 带 `trigger` 的 MTTH 事件，条件不满足的月份**不累计 MTTH** | 引擎行为；本项目按此设计窗口事件 | 后果：条件是「未与 X 交战」时，若窗口内一直在交战，事件永不触发。要覆盖交战中也弹，就不能把条件放 `trigger`，得放进选项的 `if` |
| 一次事件 = `fire_only_once = yes`；否则 MTTH 事件满足条件会反复弹 | 本项目 AGENTS §8.2-4 | 与 `trigger` 里加 `has_country_flag` 相比，`fire_only_once` 更省事且不会漏 |

## 已核（2026-11-11，机制 / 效果 / 触发）

| 事实 | 出处 | 备注 |
|---|---|---|
| 吞并战争 CB = `cb_annex`（`war_goal = annex_country`，`is_triggered_only = yes`，只能事件给） | `common/cb_types/00_cb_types.txt:301` | 中国统一是 `cb_chinese_unification`（限中国三 region）。日本系 `cb_shogun_annex` / `cb_daimyo_annex` 限幕府/大名 |
| 统治者属性 +N = `change_ruler_stat = { type = dip/adm/mil  amount = N }` | `missions/DOM_Chinese_Missions.txt:598-606` | 「统治者外交+2」= `type = dip amount = 2` |
| 分离主义 effect = `add_nationalism = -N`；trigger = `NOT = { nationalism = N }` | `common/scripted_effects/03_scripted_effects_for_mission_rewards.txt:1255`（effect）、`missions/WoC_Mughal_Missions.txt:2482`（trigger） | 引擎里叫 nationalism，不是 separatism；`years_of_nationalism` 是 modifier 字段 |
| 自治度 trigger = `local_autonomy_above_min = N` / `NOT = { local_autonomy_above_min = N }` | `missions/WoC_Mughal_Missions.txt:2483` | 不是 `local_autonomy = 0` |
| 朝贡 effect = `create_subject = { subject_type = tributary_state  subject = X }` | `events/flavorMNG.txt:1883` | 需 Mandate of Heaven DLC |
| `change_subject_type` 是 **DLC 检查效果**：脚本未写 `has_dlc` 守卫时整条不执行，且不报 `Unknown effect`，只报 `Script error` | error.log `[dependencyeffects.cpp:159]`：Token `change_subject_type`，Context `lixue_oir.20.a`，Error `Script should DLC check Mandate of Heaven OR Art of War OR Leviathan` | 实测：同事件其余效果照常（独立倾向 −10），属国类型不变。补 `if = { limit = { has_dlc = "Leviathan" } ... }` 后才执行——原版唯一用例 `events/ColonialNation.txt:4679` 的宿主事件 trigger 即写 `has_dlc = "Leviathan"`；`create_subject` 可作兜底 |
| 直接宣战 = `declare_war_with_cb = { who = ROOT  casus_belli = cb_x }`，作用域 = 宣战方 | `events/FlavorBUR.txt:218` | `who` 写错会变成自己打自己 |
| 割地 = province scope 里 `cede_province = <tag>`（不能 country scope） | `events/FlavorFRA.txt:1836` | 例 `202 = { cede_province = PRO }`。`cede_province` 不碰 core |
| 「改土归流」是天命改革，检测 = `empire_of_china_reform_passed = establish_gaituguiliu_decision`（**不是** `has_reform`） | `common/imperial_reforms/01_china.txt:1`；用法 `missions/zz_WoC_Yuan_Flavor_Missions.txt:541` | 天命改革走 imperial_reforms 系统 |
| 汉化转化 = `update_entire_culture_group`（整组 `change_culture = $culture$_new`）或 `create_new_culture_group` | `common/scripted_effects/00_scripted_effects.txt:4547`、`:4686` | 越南/朝鲜汉化 = `vietnamese_new` / `korean_new`，均在 `east_asian` 组（`00_cultures.txt:6425`） |
| `check_variable` 的 value 只能字面常量，**不能引用另一个变量** | 全原版 `common/` grep `check_variable`，value 均为字面数字 | 引擎无「变量对变量 clamp」，容量夹取只能用写死的档位 if 链 |
| 融合进度固定 `0.03`/年，满进度 33.3 年 | `common/defines.lua:2622` | 与省份数、发展度无关 |
| `MIN_HARMONIZE_DEVELOPMENT = 20` 是**启动门槛** | `common/defines.lua:2617` | 该教在本国 dev ≥ 20 才能开始融合，不影响速度 |
| `STARTING_HARMONY = 50`、`YEARLY_HARMONY_INCREASE = 0.25`、`HARMONY_LOSS_PER_DEV_CONVERTED = 1.0`、`YEARLY_HARMONY_INCREASE_WHEN_HARMONIZING = -3.25` | `common/defines.lua:2618-2621` | 融合期间每年掉 3.25 和谐 |
| `PIETY_COST = 0.50` | `common/defines.lua:2557` | `add_piety = 0.5` 就是它 |
| 灾难 25 年兜底 = `days = 9125` | `common/disasters/religious_turmoil.txt:112` | 25 × 365 |
| 灾难月度 `random_events = { 1200 = 0  10 = .3  10 = .4  10 = .5  10 = .6 }` | `common/disasters/religious_turmoil.txt:125-131` | 原版四个月度事件 |
| 灾难 `can_end` 含 `religious_unity = 0.9` / 全境同派 / `is_force_converted = yes` | `common/disasters/religious_turmoil.txt:89-101` | 外加 9125 天兜底 |
| `on_yearly_pulse_2` 是原版空槽 | `common/on_actions/00_on_actions.txt:2053` | 上面 2050 行的 `flavor_mos.3` 在 `on_yearly_pulse` 里 |
| `high_harmony` / `low_harmony` 两档定义 | `common/static_modifiers/00_static_modifiers.txt:1797` / `:1807` | 可整份覆盖 |
| `owned_by = root` 在省份 scope 判「邻省属本国」 | `common/scripted_effects/01_scripted_effects_for_estates.txt:3307`、`:3313` | 比 `owner = { tag = ROOT }` 稳 |
| `add_harmonized_religion = <religion>` 直接置为已融合 | `events/ChineseEmpire.txt:108` 起（108/114/120/126/132） | |
| 新教出现事件不含改时代语句 | `events/Protestant.txt:145` | 只有 `enable_religion` + 转省份 + `add_reform_center`；时代由 `can_start` 自己起 |
| 印度教 `personal_deity = yes`，**无** `uses_karma` | `common/religions/00_religion.txt:1614` | karma 在佛教诸派，如 `theravada` 的 `uses_karma` `:1488` |
| 原版**没有**任何宗教同时写 `uses_harmony` 与 `uses_piety` | `common/religions/00_religion.txt`：`uses_harmony` 全文 1 处（`confucianism`），`uses_piety` 3 处（伊斯兰三派），无交集 | |
| 同时写两者时，宗教面板显示的是 **piety 界面**（「宣告信仰」「向神秘主义倾斜」），harmony 的融合入口不出现 | 实证：2026-11-08 游戏截图（理学、虔诚 95%、tooltip 为「宣告信仰」） | 「两者天然互斥」未做对照实验，见《待验证》 |
| 麓川（孟卯）= 原版 `MMA`（MongMao），原版开局拥德宏 2166 + 西双版纳 660，1449.1.1 转归 MNG；开局君主已是思任发（`name=Renfa dynasty=Si`） | `common/countries/MongMao.txt`、`history/countries/MMA - Mong Mao.txt`、`history/provinces/2166 - Dehong.txt` | 原版已有，不必新建国家；`monarch_names` 随机池是缅甸人名，要改思氏需覆盖 |

### 已作废（保留记录，别当依据）

| 原说法 | 状态与反证 |
|---|---|
| 「`confucianism` / `xinxue` / `jingxue` 三个宗教块都没有 `personal_deity`」 | **2026-11-11 作废**。当时是照本仓库旧版 `00_religion.txt` 下的结论。实际已核实三个宗教块尾部均 `personal_deity = yes`，六个 `lixue_jing_*` 由 `change_personal_deity` 引用，`personal_deities/zz_lixue_jing.txt` 是生效文件，不是死文件 |
| 「`limit` 是 effect 版专用参数，trigger 里不能用」 | **2026-11-11 作废**。原版 `missions/DOM_Chinese_Missions.txt:97-104` 在 trigger 里写 `if = { limit = { has_dlc = "Leviathan" } … }` 是合法的。真正受限的是 `all_*` / `any_*` **作用域块内部**，不是 `if` |
| 「EU4 的 `required_missions` 未满足就不显示任务」 | **2026-11-11 作废**。用户截图证伪：`三宣六慰` 的 `required_missions` 写着「渡河立碑 + 安抚缅甸」，开局照样显示。我从「原版都写 required」反推行为，没实测 |
| 给被删 area 写同名 scripted effect / trigger 能顶替 area | **2026-11-11 作废**。日志里 `Unknown effect type. Key: fujian_area` 依旧存在，stub 文件无加载记录 |

## 待验证

| 说法 | 怎么验 |
|---|---|
| `country_or_subject_holds` 是否**含朝贡国** | 拿一个「明 + 若干朝贡」的存档，在 debug 里用该 trigger 试；或比照 `country_or_non_sovereign_subject_holds` 的差异。目前用 `OR = { owned_by  owner.is_subject_of }` 绕开，不依赖这条 |
| 未装 Leviathan 时裸写 `trust = { … }` 的具体行为（忽略？报错？恒假？） | 需要无该 DLC 的环境，或在日志里确认无警告。本项目目前无条件写，未测 |
| 同时写 `uses_harmony` 与 `uses_piety` 是否天然互斥（去掉 `uses_piety` 后融合入口是否回来） | 做一次对照实验：注释掉 `uses_piety` 重进游戏看宗教面板 |
| `provinces_to_highlight` 在 1.37 的实际高亮效果 | 进游戏点开任务看地图是否点亮（本项目已写，未实测） |
| `every_country` 的 body 里只有 `hidden_effect` + `custom_tooltip` 时，tooltip 里的「（A，B，C）：」国家列表还渲不渲染 | 进游戏看三宣六慰奖励：若没有括号列表，就把 `custom_tooltip` 移出循环并改写文案 |

## 已核（2026-11-14，harmony 记账粒度与传教）

| 事实 | 依据 | 备注 |
|---|---|---|
| 异教（跨组）融合按【组】记账：存档只写 `harmonized_religion_groups = { N }`，没有单宗教列表 | 开局存档 `明1444_11_11.eu4` 解码：MNG 与 KOR 都只 `add_harmonized_religion = mahayana`，两者都记为 `{ 3 }` | 面板「已融合」列表按宗教渲染，组记账时无项可显示 → 看起来「没融合」 |
| 融合进行中与融合完成后，**该宗教省份不可派传教士**（附庸省份不受此限） | EU4 wiki《Eastern denominations》Harmonize with Religion（1.34 校验） | 「融了大乘却传不了小乘」的直接原因 |
| `harmonized_modifier` 按单宗教只能给「异端」；异教一律按组 | 同上 wiki「Harmony / Limited」段 | 结论：一教一组后「组」=「宗教」，等价于按宗教 |

> 2026-11-14 按此拆出 `mahayana_group`（见 DECISIONS D-0042）。两条属于「存档 + wiki」证据，
> 拆组后应进游戏实看一次（TEST-01 T2）：已融合列表出现大乘、上座部省份可派传教士。

## 已核（2026-11-15，事件描述与动态文本）

| 事实 | 依据 | 备注 |
|---|---|---|
| 事件的**多段条件 `desc`**（多个 `desc = { trigger = … desc = KEY }` 块）**只渲染第一个 trigger 为真的块**，不拼接 | 2026-11-15 实测：存档 `lixue_harmonized_mahayana/catholic/orthodox` 三个 flag 齐全，事件窗口只出「大乘佛教」一行（用户 1445.1.1 截图 + 同刻存档解析，两路互证） | 原版 `events/flavorMAL.txt` 的 `flavor_mal.41` 确有 24 段 `desc = {`（内层键全为 `desc`），但其 trigger 是累进 flag 设计——静态代码看不出渲染行为，不能据它反推「会拼接」 |
| `customizable_localization/` 下的 `defined_text` 是原版机制（1.20 起），可用在 **event descriptions**，也可用于 tooltip、决议标题/描述、事件标题与选项 | EU4 wiki《Customizable localization》；原版 `customizable_localization/00_customizable_localization.txt` 有 **251** 个 `defined_text` | 格式：`defined_text = { name = X  random = no  text = { localisation_key = K  trigger = { … } } … }` |
| `defined_text` 多 text 块的语义：`random = no` 取**第一个** trigger 为真的块（类似 if-else）；不写或 `random = yes` 则在多个匹配中**随机**取一个。**没有「全部拼接」选项** | wiki 同页原文；原版 `random = no` **72** 处、`always = yes` 兜底 **31** 处 | 想做多段列表，只能把多个 command 串在**调用方的 loc 值**里 |
| 一条本地化值里可串很多 bracket command，原版实测**最多 34 个** | 原版 `localisation/rights_of_man_l_german.yml` 的 `consort_events.55.df:0`（单行 34 个 `[`） | 动态列表 = 一条 loc 里按序写 N 个 `[Root.GetXxx]` |
| 空串本地化键（`key: ""`）合法，可让 command 输出空文本 | wiki 同页「Localizing strings」段（只写引号即显示为空） | 条件兜底必须给空串键，否则显示原始键名 |

## 未核（不许当依据）

| 说法 | 状态 |
|---|---|
| 原版「夷夏归一」那个选项原本给「人力 + 虔诚」 | 搜过 `events/` 全部 `add_piety`，没找到同时给人力与虔诚的一段 |
| `check_variable = { which = X value = 0 }` 的语义是「X ≥ 0」，未设置变量按 0 算 | 推断，未找到直接用例 |
| `has_variable` 是否可作为触发器 | 原版零用例，未采用 |

## 本项目实现对照（不是引擎事实）

> 这张表会变，别当依据引用。只回答「我们目前是怎么落到上面那些事实上的」。

| 引擎事实 | 本项目对应做法 | 位置 |
|---|---|---|
| 全称量词无过滤 → 只能写蕴含式 | 「所有首都在缅甸的国家都满足 X」写成 `all_country = { OR = { NOT = { capital_scope = { region = burma_region } }  <条件> } }`，外面套 `custom_trigger_tooltip` 把否定句换成正面文案 | `src/missions/missions/DOM_Chinese_Missions.txt`（安抚缅甸 / 三宣六慰） |
| `capital_scope` 渲染固定填 ROOT 首都 | 用 `custom_trigger_tooltip` 包住，文案 `lixue_sw_tt_capital_outside_burma` 等；代价是失去逐条红绿 | `_local/zz_lixue_schools_l_english.yml` |
| tooltip 不能列国家名 → 靠地图高亮 | 两个任务写了 `provinces_to_highlight`（安抚：不属明且好感不足的缅甸国家领土；三宣：未归明或其属国的缅甸省份） | 同上任务文件 |
| 通用任务占 slot 2/3/4 + `asian_missions` 占 slot 5 | 整份复制原版文件、给各 series 的 potential 加 `NOT = { tag = MNG }`：`tools/make_generic_missions_blank.py` → `00_Generic_missions.txt` / `Asian_Missions.txt` | `src/missions/missions/` |
| 「列」= slot | 西南链拆成 `lixue_sw_col1`（slot 1，石烂江枯）+ `lixue_sw_col2`（slot 2，四讨/安抚/三宣），对应工坊 json 的 col | 同上任务文件 |
| gui 三处宽度上限 | `tools/widen_missions_view.py` 从原版 gui/gfx 生成：窗口 1024→1544、`gridbox_listbox` size.x 518→1038、`maxWidth` 512→1032、`max_slots_horizontal` 5→10 | `src/missions/interface/countrymissionsview.{gui,gfx}` |
| 删 area 会毁解析、空块合法 | `tools/rebuild_han.py` 保留空 area 块（不再删） | `tools/rebuild_han.py` |
| 新省要进 9 处 | `tools/build.sh` 三步：`rebuild_han.py` → `split_luchuan.py` → `build_module.py --all`，顺序不能换（第一步拿原版 bmp 整张重画） | `tools/build.sh` |
| `create_subject` 的 scope 是宗主 | 安抚缅甸外交分支写 `every_country = { limit = { capital_scope = { region = burma_region } }  ROOT = { create_subject = { subject_type = tributary_state  subject = PREV } } }`，不判 `is_subject` | `src/missions/missions/DOM_Chinese_Missions.txt`（lixue_anfumian） |
| `vassalize` 可不判独立一键附庸 | 三宣六慰写 `every_country = { limit = { capital_scope = { region = burma_region } }  ROOT = { vassalize = PREV } }` | 同上（lixue_sanxuanliuwei） |
| 朝贡不在 `non_sovereign_subject` 里 | 「明或其属国持有」写 `OR = { owned_by = ROOT  owner = { is_subject_of = ROOT } }` | 同上 |
| `army_size` 只能一对一、无倍数 | 三宣写「明 ≥ 缅甸任何一国」的蕴含式 + `ROOT = { army_size = 100 }` 绝对下限（100k，D-0029），套一个 `custom_trigger_tooltip` | `src/missions/missions/DOM_Chinese_Missions.txt`（三宣六慰） |
| 同盟必占外交槽、`diplomatic_upkeep` 可补 | 缅甸结盟事件给 `lixue_sw_burma_relations`（`diplomatic_upkeep = 3`），并在 tooltip 里说明 | `src/religion/common/event_modifiers/zz_lixue_southwest.txt` |
| 未知 opinion modifier 名不报错、显示乱值 | 自定义 `lixue_sw_opinion_{favor,hostile,burma}` = +50 / -100 / +100 | `src/court/common/opinion_modifiers/zz_lixue_opinion.txt` |
| `custom_tooltip` + `hidden_effect` 可换显示文本 | 华夷观上限改成「华夷观上限 +5」，真正的 `change_variable` 藏进 `hidden_effect` | `src/court/events/zz_lixue_southwest.txt` |
| 多段 desc 只取第一个匹配 → 正文动态列表不能靠 desc 块 | 「合流诸端」按教序定义 27 个 `GetLixueHE_<教>`，每个三态：**首条**（该教已合流且教序在它之前的全部未合流）输出「教名」/ **续条** 输出「、教名」/ **空串兜底**；另加 `GetLixueHE_prefix`（有任一合流才输出「已合流：」）与 `GetLixueHE_none`（全未合流出整句）；正文 `desc = lixue.65.d.list` 把 29 个 command 串成一句 | `src/religion/customizable_localization/zz_lixue_he_list.txt`（D-0052）、`_local/zz_lixue_he_l_english.yml`、`_local/zz_lixue_schools_l_english.yml` |
| loc 产物是转义编码，直接 grep `mod/localisation/*.yml` 会看到乱码字节（**不是文件坏了**） | 验证 loc 改动：`python tools/eu4_loc.py decode mod/localisation/X.yml <tmp>` 解码后看；`build_loc.py` 内部就调它（`tools/build_loc.py:45`） | `tools/eu4_loc.py` |

## 怎么用

1. 想写「原版就是 X」→ 先在本文件找；没有就当场 grep，找到后补进对应的「已核」表。
2. 找不到 → 写「未核实」或标 `[AI 猜测]`，不许写成陈述句。
3. 发现上表某条错了 → 直接改表，并在 `AI-ERRORS.md` 记一条；被推翻的条目**不删**，标「已作废 + 日期 + 反证」。
4. 想写「我们这么做」→ 写进《本项目实现对照》，不要写进「已核」。
