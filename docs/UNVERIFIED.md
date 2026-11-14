# 未验证清单 · 北线（瓦剌）

> **本文未确认。** 下面除「排期依据」外全部是 `[AI 整理]` 的待验项与建议做法，
> 判据、顺序、优先级都待用户拍板。本文只记「代码已写、行为没测」的项，
> 不记「代码还没写」的项（那些在 `docs/spec-oir.md` §4.6）。
> **2026-11-14 16:00 更新**：分支 `col1` / `col1b` 已同批落地，E 组从「测不了」改为「可测」；
> 新增 D10–D12（郕王登基 / 南渡之议 / 周公称王奖励）。以下全部仍待进游戏验证。
> **17:31 P0**：只维护 1444.11.11 开局；之后的剧本不读、不查证、不列为待测项（AGENTS §0）。
> **17:08 更新**：`lixue_oir.6` 改为真的换君（Qiyu 3/3/4、贤能值定为 10），
> 任务 p2 的「正统 +50」改为「贤能 +50」；新增 D13 / D14 并改写 D10 / D12。
>
> 建表缘起：`[用户 2026-11-14 15:42]`「按这个做我们开始吧，然后你把测试表放出来，我看看今天测试什么」。
> 排期依据：`docs/PROGRESS.md` §7 M2「土木问题」。

## 0 测前准备

| 项 | 做法 | 出处 |
|---|---|---|
| 日志基线 | 先看 `logs/error.log` 当前行数，测完只对比新增行；原版 DLC、字体、图片那几万行是噪音 | `[AI 整理]`；TEST-01 §2 T1 已有同样口径 |
| 只认根因行 | `Unknown trigger type` / `Unknown effect type` / `Parsing Error` 第一条；后面 `Unexpected token` 是级联噪音 | `[AI 整理]`；`docs/TEST-01.md:52-58` |
| 当前日志状态 | 文件存在（`2026-11-14 15:01`，61535 字节），末尾只有 DLC `supported_version` 噪音；本线关键词 `lixue_oir` / `wonanheyuan` / `bachu` / `zhengfa_wala` **0 命中** | `[AI 整理]`，读日志所得，非实测结论 |
| 本轮新增代码 | 分支两条任务 + `lixue_oir.6/.7` 两个事件 + 两条修正，均**未进游戏**；上面那条日志基线早于本轮改动 | `[AI 整理]` |

## 1 A 组：不用进游戏（静态基线）

| # | 测什么 | 怎么测 | 通过判据 | 出处 |
|---|---|---|---|---|
| A1 | 四条命令 | `build_module.py --all` / `build_loc.py --check` / `lint.py` / `build_module.py --check` | rc 全 0 | `[AI 整理]` |
| A2 | 本地化无损 | `eu4_loc.py decode` 产物，grep 四个新任务/事件键 | 键在、正文不乱码、换行还在 | `[AI 整理]` |

A 组已跑过 rc=0，测前再跑一次是因为别的线可能改了共享文件。

## 2 B 组：加载层（进游戏第一批）

| # | 测什么 | 怎么测 | 通过判据 | 不通过怎么办 | 代码位置 | 出处 |
|---|---|---|---|---|---|---|
| B1 | 脚本能解析 | 启动器加载 mod → 进一次 1444 大明 → 退出看 `error.log` 新增行 | 无本线文件的 `Parsing Error` / `Unknown effect type` | 按根因行定位；一个坏触发器会废掉后面整段 | `src/missions/missions/zz_lixue_missions_oir.txt`、`src/court/events/zz_lixue_oir.txt` | `[AI 整理]` |
| B2 | **`slot = 6` 被引擎接受** | 打开任务面板，数是不是多出第 6 列 | 第 6 列出现三条任务（默认支）；置 `lixue_oir_tumu_fired` 后变成两条（分支支） | **不认 → 四条任务全要挪位**，退回与西南链共用 slot 1/2 + `potential` 互斥 | `zz_lixue_missions_oir.txt:43`；D-0041 §二记着同一条待验 | `[AI 整理]`（D-0041 是仓库文档，按 §7.2 不当作出处） |

B2 是今天最要紧的一条：不成立的话，后面所有任务位置都要重排。

## 3 C 组：任务面板

| # | 测什么 | 怎么测 | 通过判据 | 代码位置 | 出处 |
|---|---|---|---|---|---|
| C1 | 三条任务都在 | 面板看 `征伐瓦剌` p1 / `斡难河源` p2 / `罢黜伪元` p3 | 三条纵向排列，无空白节点 | `:72` / `:167` / `:262` | `[AI 整理]` |
| C2 | 中文与换行 | 点开三条任务看标题和描述 | 显示中文，不是键名；段落换行正常 | `_local/zz_lixue_oir_l_english.yml` | `[AI 整理]` |
| C3 | 条件提示 | 点开任务看条件行 | 显示「控制哈拉和林」「控制瓦剌都城」「控制蒙古汗国都城」等，不露 flag 键名 | `:93` `:109` `:183` `:188` `:193` `:205` `:270` | `[AI 整理]` |
| C4 | 地图高亮 | 点开任务看地图 | 蒙古地区未归明的省份点亮 | `:79` `:172` | `[AI 整理]`；ENGINE-FACTS「待验证」也记了 `provinces_to_highlight` 未实测 |
| C5 | 属国持有判定 | 造一个明附庸持有蒙古省份的存档，看 A3 / A2 条件 | 附庸持有算数，朝贡国持有不算 | `:113` `:209` `:274` | `[AI 整理]` |
| C6 | 分支两条任务的中文 | 置 flag 后点开 `土木之变` / `周公称王` | 显示中文，不是键名；`周公称王` 描述与「郕王登基」事件正文同源 | `zz_lixue_missions_oir.txt` col1b；`_local/` 同文件 | `[AI 整理]` |

## 4 D 组：事件与效果（今天能测几条算几条）

| # | 测什么 | 怎么测 | 通过判据 | 不通过怎么办 | 代码位置 | 出处 |
|---|---|---|---|---|---|---|
| D1 | **蒙古各省 separatism 加速衰减** | 走「斡难河源」A2 路径（瓦剌已亡），完成任务 | 修正栏出现「漠北绥抚」（Years of Separatism −10）持续一年，日志无 `Unknown effect type` | 修正不出现 → 查 modifier 名拼写 / `add_country_modifier` 写法 | `missions/` p2 effect；`event_modifiers/zz_lixue_oir.txt` | `[AI 整理]`；原版任务同款 `01_mission_modifiers.txt:514/1352/1486` |
| D2 | **脚本指派 `cb_imperial` 真能开战** | 点「兵甲已足」唯一选项 | 真的对 OIR 进入战争状态，且 CB 显示可用 | 换 `cb_annex`（无前置、`war_goal = annex_country`） | `events/zz_lixue_oir.txt:133-140`；D-0034 §一有工坊实证但未进游戏 | `[AI 整理]` |
| D3 | 兵甲已足三条效果 | 同一次弹窗后看君主面板 | 士气 +5%（挂在君主身上）、行政 +1 或满 6 折 100 点、特质「鼓舞」出现 | — | `events/:109-122` | `[AI 整理]` |
| D4 | 前进事件 | 走「斡难河源」A1 路径（三地俱下） | 弹「前进」、给两年 `province_warscore_cost -0.1`、蒙古全境永久宣称 | — | `events/:237-259`、`:229` | `[AI 整理]` |
| D5 | 属国宣称 | 同上，看蒙古各省 | 未归明的省出现永久宣称 | — | `events/:254-258` | `[AI 整理]` |
| D6 | 罢黜伪元奖励 | 三条全满足后完成 | 军事 +2（满 6 折 100 点）、修正栏出现每月天命 +0.1 | — | `:282-290` | `[AI 整理]` |
| D7 | 土木之变（明侧） | 让明君主亲领部队战败被原版俘 | 弹「土木之变」，士气 −20%、募兵 +100%、人力 −50k | 玩家平时不触发属预期，不是失败 | `events/:160-191` | `[AI 整理]` |
| D8 | 组织崩溃摘除 | D7 之后与瓦剌停战，等最多一个月 | 修正消失 | 不消失 → 隐藏月度事件没跑 | `events/:204-223` | `[AI 整理]` |
| D9 | 寇边事件与两个 flag | 1449 年后等 MTTH 触发，分别选两个选项 | 事件只触发一次；选「南事方殷」才置 `lixue_oir_south_first` | — | `events/:24-78` | `[AI 整理]` |
| D10 | **郕王登基「立刻」触发 + 换君** | 触发 `lixue_oir.3` 并点「乘舆蒙尘」，再点 .6 的「奉笺劝进，即皇帝位」 | 同日弹出（不是隔月）；君主变成 `Qiyu`、三维 3/3/4、**无摄政标记**、特质随机生成；贤能值恰为 10 | 不弹 → 检查 `country_event` 是否需 `days = 0` 或改挂 `immediate`；君主仍是摄政 → `define_ruler` 未覆盖 `flavor_oir.3` | `events/:197`、.6；`flavorOIR.txt:76-111` | `[AI 整理]`；原版同型 `flavorOIR.txt:59-62` |
| D11 | 南渡之议 + 士气修正 | 完成分支 p1「土木之变」 | 弹「南渡之议」；点「言南渡者，斩」后挂 `lixue_oir_nandu`（士气 +5%，1825 天） | — | `events/` .7；`missions/` col1b p1 | `[AI 整理]` |
| D12 | 周公称王奖励 | 条件转绿后完成分支 p2 | **贤能值 +50**、国家人力 +20%（1825 天）；看贤能值栏不是正统性栏 | 若已接近 100 上限，涨幅被截断属正常；`add_meritocracy` 无效 → 换 `add_meritocracy_effect`（只给 +5，需多次） | `missions/` col1b p2 | `[AI 整理]`；`CultureandReligionEvents.txt:1941` 用例 |
| D13 | **贤能值两步法是否恰为 10** | 造一个贤能值较高（如 60）的存档，再走 D10 | 点完选项后贤能值 = 10 | `-100` 若未被钳到 0（溢出/无效）→ 只能改脚本效果或接受近似值；引擎无 `set_meritocracy` / `set_legitimacy`（全库 0 命中） | `events/` .6；`01_scripted_effects_for_empire_of_china.txt:163-198` | `[AI 整理]`；用户 17:08 给的实现法 |
| D14 | **原版后续链是否静默** | 走完 D10 后查 `mng_emperor_captured` 是否已清；必要时跳到五年后 | flag 已清；不弹「另立新君」`flavor_oir.4` | 仍弹 → 把 `clr_country_flag` 从 `.3` 的 immediate 挪到 `.6` 的 option | `events/` .3 immediate；`flavorOIR.txt:114-183` | `[AI 整理]`；用户 17:31 要求静默 |
| D15 | **西域归附触发链** | 完成「罢黜伪元」（OIR/KHA 已亡 + 蒙古全境持有） | 四国（若存在）次日各弹「明使前来」；desc 的 `$FROMCOUNTRY$` 显示「大明」、`$CAPITAL$`/`$MONARCH$` 为本国值 | 某国不弹 → 查 `exists` 判断或 tag 拼写；desc 变量显示错国名 → FROM 非大明（效果侧已绑 MNG 硬 tag，宣战不受影响） | `missions/` p3 effect；`events/` .8 | `[AI 整理]`；tag/CB 实证链见 `EVENTS-INDEX` [44] |
| D16 | **明使前来两选项** | 在四国之一弹出的「明使前来」里分别选 | 「屈从明使」：非朝贡国成为大明朝贡国、独立倾向 −10、好感 +；已是朝贡国则只降倾向加好感。「绝不」：大明以 `cb_annex`（吞并战争）宣战 | `create_subject` 无效 → 查 `subject_type` 名；`cb_annex` 被引擎拒绝 → 备选 `cb_conquest` 或改走和平选项 `po_become_tributary_state` | `events/` .8 两个 option | `[AI 整理]`；AI 倾向三条规则已按用户 2026-11-15 原话落地 |

> **2026-11-14 20:44 实测（D1）**：`logs/error.log:542` 报
> `Parsing Error. File: "missions/zz_lixue_missions_oir.txt", Error: Unknown effect type. Key: add_separatism: add_separatism, near line: 236`。
> 与 D1 原记的「原版 0 用例、属推定存在」相符，实测判据「日志无 `Unknown effect type`」不成立。
> 换 `remove_province_modifier = nationalism` 是原表写的退路，本轮未改代码，等用户另起指令。

## 5 E 组：分支（**本轮已落地，可测**）

2026-11-14 16:00：`col1` 已加 `NOT = { has_country_flag = lixue_oir_tumu_fired }`，
`col1b` 已新建（两条任务），两段同占 `slot = 6`、同批落地。现在可以走完整闭环：

```
控制台置 flag 或触发 lixue_oir.3
  → 点「乘舆蒙尘」  ─→ 同日弹「郕王登基」→ 换君 Qiyu(3/3/4)、贤能值 10（D10/D13/D14）
  → col1 撤下、col1b 出现
  → 完成 p1「土木之变」 ─→ 弹「南渡之议」→ 士气 +5% 五年（D11）
  → p2「周公称王」条件转绿 ─→ +50 正统、人力 +20% 五年（D12）
```

| # | 测什么 | 怎么测 | 通过判据 | 不通过怎么办 | 出处 |
|---|---|---|---|---|---|
| E1 | 整列替换 | 置 `lixue_oir_tumu_fired` 前后各看一次面板 | 之前是三条默认任务；之后只剩 `土木之变` / `周公称王` 两条 | 两段同时显示 → 同 slot 多 series 的 `potential` 互斥没生效，退回拆成 slot 6 / 7 | `[AI 整理]`；原版先例 `DOM_Britain_Missions.txt:706/:932` |
| E2 | 右列起点对齐 | 看 `土木之变` 在第几层 | 与默认支 p1 同层（position 1），不留顶部空格 | 有空格 → 把两条 position 改成 2 / 3 | `[AI 整理]` |
| E3 | 两段不会并排挤在一列 | 同 E1 | 一列里同时只出现一段的任务，不会五条挤一起 | 挤一起 → 说明引擎是拼接不互斥，方案 A 不成立 | `[AI 整理]`，**静态文件判不出，只能进游戏看** |
| E4 | p1 条件恒绿 | 分支出现后点开 p1 | `has_country_flag = lixue_oir_tumu_fired` 为绿，可直接完成 | — | `[AI 整理]` |
| E5 | **`has_ruler = "Qiyu"` 能否匹配** | 走完 D10（.6 自己立 Qiyu）且仍与 OIR 交战时看 p2 | 条件转绿；若 .6 未点选项而靠 11.23 历史换君，也要能转绿 | 匹配不上（中国式 `monarch_name` 干扰）→ 换 `ruler = { ... }` 或改判 `has_country_flag` | `[AI 整理]`；原版任务用例 `EMP_Burgundian_Missions.txt:1840` |

## 6 不成立时的处理顺序

0. **E1 / E3 不成立** → 分支方案本身要换（拆 slot 或改写 `potential`），先停手
1. B2（`slot = 6`）不成立 → 先停手，任务位置整体重排，别再往下测 C/D 组
2. **D13 不成立** → 换贤能值写法
3. D1 / D2 不成立 → 按各自「不通过怎么办」换写法，再跑四条命令
4. B1 出现 `Parsing Error` → 按根因行定位，修完重进游戏
5. 其余项记进结果表，不改代码

## 7 结果回填（测完填）

| 编号 | 结果 | 现象 / error.log 行 |
|---|---|---|
| A1 | | |
| A2 | | |
| B1 | | |
| B2 | | |
| C1–C6 | | |
| D1 | 已修待测 | 2026-11-14 20:44 `error.log:542`：`Unknown effect type. Key: add_separatism`。2026-11-15 改为 `years_of_nationalism` modifier 路径（原版任务同款 −10，`01_mission_modifiers.txt:514` 等），待游戏内验证 |
| D9 | 通过 | `[用户 2026-11-14 20:33]`「瓦剌寇边，没有问题，测试通过」 |
| D2–D8 / D10–D16 | | |
| E1–E5 | | |

> 记录口径：`docs/TEST-01.md` §3 —— 每项写「通过 / 不通过 / 现象」，不通过时贴 `error.log` 对应行。
> 结果同步 `docs/PROGRESS.md` 的 M2 卡点。
