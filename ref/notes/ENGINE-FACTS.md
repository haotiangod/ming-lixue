# 引擎事实台账

> 只记**当场 grep 到、带文件行号**的原版事实。规则见 `../AGENTS.md` §10。
> 用途：下结论前先查这里；这里没有的，就是没核过，不许当依据。
> 出处路径相对于游戏根目录 `Europa Universalis IV/`。

## 已核（2026-11-10，地图结构）

| 事实 | 出处 | 备注 |
|---|---|---|
| 1.30 之后**没有** `history/states/` 目录 | 游戏根目录 `history/` 只有 `countries/ provinces/ units/ wars/` 等，无 `states/` | state 由 area 动态派生，改 area 就等于改 state 组成；不需要维护 state 文件 |
| 原版**陆地** area 最多 6 省（含 7 省共 20 个 area） | `map/area.txt` 全量统计：3 省 26 个、4 省 254 个、5 省 269 个、6 省 251 个、7 省 20 个；≥9 省的全部是海洋/大洋（`east_pacific_ocean_area` 23、`south_pacific_area` 22 等） | 切省后单个 area 到 12–13 省属异常，应拆 |
| 中国与印度在地图上的**总像素几乎相同**（97941 vs 97959），但中国 110 省、印度 266 省 | `map/provinces.bmp` 按 `definition.csv` RGB 统计 | 印度平均 368 px/省，中国 890 px/省。「细化到印度量级」= 366 省左右、368 px/省 |
| `area.txt` 块名的行内注释是「本区省数」（`yun_gui_area = { #5 (Yun-Gui Hinterland)`） | 同上；原版 `yun_gui_area` 恰好 5 省 | 解析 area 时必须先去掉 `#...`，否则 `#5` 会被当成省份 id 5（Värmland） |
| `terrain.txt` 的省份写在 `categories → <地形> → terrain_override` 三层，且 `categories` 本体全是 RGB 数字 | `map/terrain.txt`，`categories` 块内 `farmlands = { color = {...} terrain_override = { 679 ... } }` | 按顶层块找「源省属于哪个地形」会误命中 `categories` |
| 原版 `definition.csv` 的 name、`history/provinces` 文件名、`localisation` 的 `PROV<id>` 三者**经常不一致** | 682：def `Hanyang` / file `Wuchang` / loc `Wuchang`；672：def `Chenzhou` / file `Wulin` / loc `Wuling`；685：def `Huai'an` / file `Yangzhou` / loc `Yangzhou` | 拟名以 `localisation` 的 `PROV<id>` 为准 |

## 已核（2026-11-08）

| 事实 | 出处 | 备注 |
|---|---|---|
| 融合进度固定 `0.03`/年，满进度 33.3 年 | `common/defines.lua:2622` | 与省份数、发展度无关 |
| `MIN_HARMONIZE_DEVELOPMENT = 20` 是**启动门槛** | `common/defines.lua:2617` | 该教在本国 dev ≥ 20 才能开始融合，不影响速度 |
| `STARTING_HARMONY = 50`、`YEARLY_HARMONY_INCREASE = 0.25`、`HARMONY_LOSS_PER_DEV_CONVERTED = 1.0`、`YEARLY_HARMONY_INCREASE_WHEN_HARMONIZING = -3.25` | `common/defines.lua:2618-2621` | 融合期间每年掉 3.25 和谐 |
| `PIETY_COST = 0.50` | `common/defines.lua:2557` | 我们事件里 `add_piety = 0.5` 就是它 |
| 灾难 25 年兜底 = `days = 9125` | `common/disasters/religious_turmoil.txt:112` | 25 × 365 |
| 灾难月度 `random_events = { 1200 = 0  10 = .3  10 = .4  10 = .5  10 = .6 }` | `common/disasters/religious_turmoil.txt:125-131` | 原版四个月度事件，权重各 10 |
| 灾难 `can_end` 含 `religious_unity = 0.9` / 全境同派 / `is_force_converted = yes` | `common/disasters/religious_turmoil.txt:89-101` | 外加 9125 天兜底 |
| `on_yearly_pulse_2` 是原版空槽 | `common/on_actions/00_on_actions.txt:2053` | 上面 2050 行的 `flavor_mos.3` 在 `on_yearly_pulse` 里，别覆盖那个 |
| `high_harmony` / `low_harmony` 两档定义 | `common/static_modifiers/00_static_modifiers.txt:1797` / `:1807` | 可整份覆盖 |
| `owned_by = root` 在省份 scope 判「邻省属本国」 | `common/scripted_effects/01_scripted_effects_for_estates.txt:3307`、`:3313` | 比 `owner = { tag = ROOT }` 稳 |
| `add_harmonized_religion = <religion>` 用法 | `events/ChineseEmpire.txt:108` 起（108/114/120/126/132） | 原版直接置为已融合 |
| 新教出现事件不含改时代语句 | `events/Protestant.txt:145` | 只有 `enable_religion = protestant` + 转省份 + `add_reform_center`；时代由 `can_start` 自己起 |
| 印度教 `personal_deity = yes`，**无** `uses_karma` | `common/religions/00_religion.txt:1614` | karma 在佛教诸派，如 `theravada` 的 `uses_karma` `:1488` |
| `confucianism` / `xinxue` / `jingxue` 三个宗教块都没有 `personal_deity` | ~~`mod/common/religions/00_religion.txt`（本仓库）~~ **已过时，2026-11-11 作废** | 2026-11-11 已核实 `00_religion.txt` 尾部 `lixue`/`xinxue`/`jingxue` 三宗教均 `personal_deity = yes`，六 `lixue_jing_*` 由 `zz_lixue_on_actions.txt` 的 `change_personal_deity` 引用，`personal_deities/zz_lixue_jing.txt` **已生效**，不是死文件 |
| 原版**没有**任何宗教同时写 `uses_harmony` 与 `uses_piety` | `common/religions/00_religion.txt`：`uses_harmony` 全文 1 处（`confucianism`），`uses_piety` 3 处（伊斯兰三派），无交集 | 我们三个教都同时写了两个 |
| 同时写两者时，宗教面板显示的是 **piety 界面**（「宣告信仰」「向神秘主义倾斜」），harmony 的融合入口不出现 | 实证：用户 2026-11-08 03:27 游戏截图（理学、虔诚 95%、tooltip 为「宣告信仰」） | 观察到的是「piety 在、融合不在」。是否两者天然互斥，未做对照实验（去掉 `uses_piety` 后融合是否回来，未验） |

## 已核（2026-11-11，任务树 / 西南）

| 事实 | 出处 | 备注 |
|---|---|---|
| 吞并战争 CB = `cb_annex`（`war_goal = annex_country`，`is_triggered_only = yes`，只能事件给） | `common/cb_types/00_cb_types.txt:301` | 中国统一是 `cb_chinese_unification`（限中国三 region，不适用麓川）。日本系 `cb_shogun_annex`/`cb_daimyo_annex` 限幕府/大名 |
| 统治者属性 +N = `change_ruler_stat = { type = dip/adm/mil  amount = N }` | `missions/DOM_Chinese_Missions.txt:598-606` | 「统治者外交+2」= `type = dip amount = 2` |
| 分离主义 effect = `add_nationalism = -N`；trigger = `NOT = { nationalism = N }` | `common/scripted_effects/03_scripted_effects_for_mission_rewards.txt:1255`（effect）；`missions/WoC_Mughal_Missions.txt:2482`（trigger） | 分离主义在引擎里叫「nationalism」，不是 separatism；`years_of_nationalism` 是 modifier 字段 |
| 自治度 trigger = `local_autonomy_above_min = N` / `NOT = { local_autonomy_above_min = N }` | `missions/WoC_Mughal_Missions.txt:2483` | 不是 `local_autonomy = 0`，是「高于最低自治度」 |
| 朝贡 effect = `create_subject = { subject_type = tributary_state  subject = X }` | `events/flavorMNG.txt:1883` | 需 Mandate of Heaven DLC |
| 直接宣战 = `declare_war_with_cb = { who = ROOT  casus_belli = cb_x }` | `events/FlavorBUR.txt:218` | |
| 割地 = province scope 里 `cede_province = <tag>`（不能 country scope） | `events/FlavorFRA.txt:1836` | 例 `202 = { cede_province = PRO }` |
| 「改土归流」是天命改革，检测 = `empire_of_china_reform_passed = establish_gaituguiliu_decision`（**不是** `has_reform`） | `common/imperial_reforms/01_china.txt:1`；用法 `missions/zz_WoC_Yuan_Flavor_Missions.txt:541` | 天命改革走 imperial_reforms 系统，改革名是 `establish_gaituguiliu_decision` |
| 汉化转化 = `update_entire_culture_group`（整组 `change_culture = $culture$_new`）或 `create_new_culture_group` | `common/scripted_effects/00_scripted_effects.txt:4547`、`:4686` | 越南/朝鲜汉化 = `vietnamese_new`/`korean_new`，均在 `east_asian` 组（`00_cultures.txt:6425`） |
| **同名文化组是「覆盖」不是「合并」** | 天朝日不落 `CE_cultures.txt`、萬方景明 `hf_china.txt:1` 均**整份重定义** `east_asian`/`tibetan_group`（列全所有原成员+新成员） | 往 east_asian 加新文化必须整份重定义该组，否则原成员丢失 |
| 原版 `00_cultures.txt` 是 **CP1252/Latin-1 + 特殊转码中文**混合，非 UTF-8（人名 ê/ö/ü 是单字节 0xEA/0xF6/0xFC） | 原版 `00_cultures.txt` 整体 UTF-8 解码失败（position 1252 `0xed`） | 生成 cultures 覆盖文件要用 latin-1 读+写（字节无损），lint 需对 cultures 目录用 latin-1 |
| 麓川（孟卯）= 原版 `MMA`（MongMao），**原版**开局拥德宏 2166 + 西双版纳 660，1449.1.1 转归 MNG；开局君主已是思任发（`name=Renfa dynasty=Si`） | `common/countries/MongMao.txt`、`history/countries/MMA - Mong Mao.txt`、`history/provinces/2166 - Dehong.txt` | 不用新建国家，原版已有；monarch_names 随机池是缅甸人名（Thadominbya 等），要改思氏。**本仓库已改**：660 归明（`tools/split_luchuan.py`），2166 切成干崖司/陇川司/孟卯 |
| `check_variable` 的 value 只能字面常量，**不能引用另一个变量**（全原版 0 例 `value = @var`） | 全原版 `common/` grep `check_variable`，value 均为字面数字 | 引擎无「变量对变量 clamp」，容量夹取只能用写死的档位 if 链 |

| **`position` 是「层号」，不是序号**：同一层的任务必须写**相同** position，引擎才会横向并排；层内顺序由定义先后决定 | 原版 `DOM_Chinese_Missions.txt` 84 个任务：`chi_independence` 的三个后继 `conquer_xinan/conquer_north_china/conquer_south_china` 全是 `position = 2`；`qng_ten_grand_campaigns` 的三个后继全是 14；`mng_censorate` 的两个后继全是 8 | 写成 1/2/3/4 会把本该并排的同层任务拆成两行，面板上表现为「全挤在最左一列纵向堆成一串」（2026-11-11 实测截图） |
| **`trigger` 里没有 `every_country` / `every_province` / `every_owned_province`**，这三个是 effect 作用域；trigger 对应的是 `all_country` / `any_country`、`all_province` / `any_province`、`all_owned_province` / `any_owned_province` | 2026-11-11 实测 error.log：`Unknown trigger type. Key: every_country, near line: 7574` → `Failed to create trigger` → 后面整个 `lixue_sanxuanliuwei` 被丢弃 | 「所有都满足」用 `all_`，「存在一个满足」用 `any_`。effect 里的 `if = { limit = { … } }` 的 limit 同样是 trigger 上下文，也受这条约束 |

## 已核（2026-11-11，on_action 覆盖语义）

| 事实 | 出处 | 备注 |
|---|---|---|
| EU4 从 **1.36 起**，同名 on_action 跨文件**合并执行**（不再互相覆盖） | EU4 wiki On_Actions 页：「As of version 1.36, On Actions will combine like in CK2. In versions before 1.36, the latest On Action will override the previous ones」 | 本 mod `supported_version="1.37.*"`，所以 `zz_lixue_on_actions.txt` 与 `zz_lixue_exp_fullstate.txt` 各自定义的 `on_startup` 会一起跑，也会和原版的一起跑，谁也不盖谁。修复任务单 B3 的「覆盖风险」在 1.37 上不存在 |
| 事件 trigger 用 `is_year = N`（「≥ N」），不是 `year = N` | EU4 wiki Triggers 页：`is_year`「Returns true if the current year is at least X」；原版 `common/religions/00_religion.txt` 里 `is_year = 1539` 等用例 | 中文语法表把 `year` 记为 `is_year` 的别名。本项目 `lixue_heir.1` 原写 `year = 1447`，2026-11-11 按用户拍板改为 `is_year = 1447` |

## 已核（2026-11-11，任务面板）

| 事实 | 出处 | 备注 |
|---|---|---|
| **没有 `any_war` 这个触发器**；「战争分数」要用 `is_in_war = { attacker_leader/defender_leader = TAG  war_score = N }` | `missions/DOM_Chinese_Missions.txt:2549-2554`（四参数写法）、`missions/AFR_Kongo_Missions.txt:827-832`（攻守各写一个 is_in_war 再 OR）；反证：2026-11-11 实测 error.log「Unknown trigger type. Key: any_war, near line: 7538」 | 解析错误会**级联**：一个坏触发器让解析器失步，后面整段任务被丢弃（本次丢掉了安抚缅甸/三宣六慰），表现为「任务面板只显示了一部分」。查任务问题第一站是 `Documents/Paradox Interactive/EU4/logs/error.log` |
| 原版通用任务占 **slot 2/3/4**（`military_missions` / `diplomatic_missions` / `administrative_missions`），`generic = yes` 的 series 只要 potential 为真就显示；原版注释原文「if a mission without generic = yes wants this slot then it overrides this」 | `missions/00_Generic_missions.txt:5-8`、`:193`、`:430` | 只给自己 series 写 `slot = 1` **不会**关掉通用任务，面板上照样出现军事/外交/内政三条。要关掉必须整份复制原版文件、给三条 series 的 potential 各加排除（`tools/make_generic_missions_blank.py`）；`generic = no` 只说明「本系列不是通用任务」，不具排他作用。另有一条 `Asian_Missions.txt`（`asian_missions`，slot 5，`generic = yes`，potential 只要求首都在亚洲）——大明会看到「香料贸易 / 丝绸之路」，同样要单独关 |

| **任务面板的「列」= series 的 `slot`，不是 `position`**。一个 series 内部无论 position 怎么给，都只排一列；要横向多列，必须按列拆成多个 series 并分别给 slot | 原版自己的注释：`00_Generic_missions.txt` "slot = 2 #ie, second upper left column"；Mission Forge 导出也是把 json 的 `col` 直接映射成 `slot` | 面板宽度还要配套改 `interface/countrymissionsview.gui`：`countrymissionsview_missions_gridbox_listbox` 的 `size.x`（518）、`maxWidth`（512）、`max_slots_horizontal`（5）三处，否则窗口变宽但任务仍挤在一列 |
| **trigger 里的 `all_country` / `all_province` 不带 `limit`**：条件直接写在块内。`limit` 是 effect 版才有的参数，写进 trigger 会报 `Unknown trigger type. Key: limit` 并把后面整段任务解析废掉 | 2026-11-11 实测 error.log:「Key: limit, near line: 7577 / 7584」→ 三宣六慰整块丢失 | 对比：effect 里的 `every_country = { limit = { … } … }` 是合法的 |

## 已核（2026-11-11，地图流水线）

| 事实 | 出处 | 备注 |
|---|---|---|
| `tools/rebuild_han.py` 只重建**原版 owner=MNG 的 103 个汉地省**，范围外四省（承德 703 / 德宏 2166 / 西双版纳 660 / 玉门 707）原样留给原版 | `rebuild_han.py:han_ids()` 按 `owner == "MNG"` 过滤 | 所以麓川本土（MMA 的 2166）不在重建范围，只能另起一支 `tools/split_luchuan.py` |
| `tools/build.sh` 现在三步，顺序不能换：`rebuild_han.py` → `split_luchuan.py` → `build_module.py --all` | `tools/build.sh` | 前者拿原版 `provinces.bmp` **整张重画**，先跑后者会被抹掉。`split_luchuan.py` 起步检查 definition.csv 有没有 id_start 以上的 id，有就报错退出。第三步不能省：rebuild 会按原版重算 `mod/common/tradenodes`，而源码在 `src/state/`，不补 build_module 就会缺新省 |
| 同一个省 id 存在两份 `history/provinces/<id> - *.txt` 时，游戏按文件名顺序读，两份都生效/后者覆盖，没有一个确定的"只读一份"保证 | 实测踩坑：`660 - Sibsongbanna.txt`（旧，owner=MMA）与 `660 - Xishuan Banna.txt`（新，owner=MNG）并存 | 改名/改属必须把旧文件名那份挪走（`_local/trash_stale`），否则省份归属看着随机 |
| `mod/common/tradenodes/00_tradenodes.txt` 是 **state 模块产物**，`build.sh` 现算之后还会被 `build_module.py` 用 `src/state/...` 覆盖 | `data/modules.json` + `build_module.py --check` | 新省要手工加进 `src/state/common/tradenodes/00_tradenodes.txt` 的 `members`，只加 mod 下那份会被下次 build 冲掉 |
| 新省必须同时进 area / region / climate / continent / terrain / positions / definition / default.map(`max_provinces`) / history / loc，缺一项就表现为"死省"或"兵种漂到海上" | `split_luchuan.py` 逐项写入 | `max_provinces` 小于最大 id 时，超出部分直接不加载 |

| **删掉一个 area，会把整份引用它的脚本文件解析废掉**：原版用作用域形式 `NAME_area = { type = all … }` / `NAME_area = { add_permanent_claim = ROOT }`，area 不存在时报 `Unknown trigger type` / `Unknown effect type`，解析器**失步**，紧接着把该文件后面所有 mission / event 当垃圾丢弃（`DH_Mughal_missions.txt` 因此丢了 10+ 条，日志里一串 `Unexpected token: mug_*`） | 2026-11-11 实测 `logs/error.log:744-800` | **这与 lint 无关**：本项目 lint 只查括号与编码，查不出「名字不存在」。删 area 后必须看 error.log，或跑 `tools/make_area_stubs.py` 对差集自查 |
| 同一个不存在的 area，**参数形式不报错**：`OR = { area = yun_gui_area }`、`give_claims = { area = yun_gui_area }` 静默失效，日志 0 条 `Unknown area` | 同上，`events/disaster_ming_crisis.txt:340`、`missions/WoC_Mughal_Missions.txt:2723` | 静默失效比报错更危险——大明「明末危机」灾难的触发条件里就有 `area = yun_gui_area`，漏了这一支不报错、只是范围变小 |

## 待验证

| 说法 | 怎么验 |
|---|---|
| 给被删 area 写**同名 scripted effect / scripted trigger** 可以让作用域形式被解析器认出（调用块内容当未声明参数忽略），从而止住级联报错 | 方案实现见 `tools/make_area_stubs.py` → `src/missions/common/scripted_{effects,triggers}/zz_lixue_removed_areas.txt` | **待验证**：还没进游戏实测。不生效的退路是整份覆盖原版任务文件、把引用行改成新 area/region 写法 |

## 未核（不许当依据）

| 说法 | 状态 |
|---|---|
| 原版「夷夏归一」那个选项原本给「人力 + 虔诚」 | 搜过 `events/` 全部 `add_piety`，没找到同时给人力与虔诚的一段。已从 `zz_lixue_yearly.txt` 注释里删掉 |
| `check_variable = { which = X value = 0 }` 的语义是「X ≥ 0」，未设置变量按 0 算 | 推断，未在脚本里找到直接用例。初始化已改成国家 flag 写法，不依赖这条 |
| `has_variable` 是否可作为触发器 | 原版脚本里零用例，未采用 |

## 怎么用

1. 想写「原版就是 X」→ 先在本文件找；没有就当场 grep，找到后补进上表。
2. 找不到 → 写「未核实」或标 `[AI 猜测]`，不许写成陈述句。
3. 发现上表某条错了 → 直接改表，并在 `AI-ERRORS.md` 记一条。
