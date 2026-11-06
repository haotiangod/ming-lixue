# 奥地利任务书拆解（`WoC_Austrian_Missions.txt`，59 任务）

> `[AI 2026-11-07]` 这是**读取结果 + 我的分析**，不是设计决定。数字由 `tools/mission_dump.py` / `tools/mission_stats.py` 从文件算出，可复算。
> 出处：EU4 1.37.5 `missions/WoC_Austrian_Missions.txt`（Winds of Change）。

## 0 三句话结论

1. **它不是树，是 5 列 × 14 行的棋盘**：47 个格子有任务（其中 6 格是三变体），23 格是空的。
2. **分岔只有 3 格宽**：三个 batch 各占 1 格，选完立刻合流回主干。HRE / 德意志两条路的差异只有 6 个任务。
3. **它系统性地不写"失去"**：整棵树 0 次时限、0 次灾难、0 次叛乱、0 次战争状态、0 次稳定度。维也纳只在两处出现，都是"你拥有它"。

## 1 结构：列 = 地理方向，不是主题

| slot | 覆盖方向 | 任务数 | 位置 |
|---|---|---|---|
| 1 | 中欧（帝国内政、南德、克罗地亚、蒂罗尔） | 12 | 2,3 + 5,8,9,11,12,13 |
| 2 | 中欧南线（意大利、匈牙利、巴尔干、维也纳） | 17 | 1 + 2,3 + 4–13 |
| 3 | 中欧东南（那不勒斯、多民族、骑士、AEIOU） | 11 | 2,3 + 5,8,9,12,14 |
| 4 | 西线 + 海外（法国、波希米亚、波兰、印度、中国、澳洲） | 11 | 2–11,13 |
| 5 | 西南 + 海外（勃艮第、尼德兰、西班牙、西里西亚、中国） | 8 | 1–4,6,7,9,12 |

**关键判断**：奥地利**没有按主题分列**（内政/外交/军事）。slot 2 里同时塞了意大利、匈牙利、巴尔干、阶层、大学。列只表示"往哪个方向打/经营"。

→ 这跟我们的计划（内政/外交/军事/经济四列）是两种不同的分列逻辑。**不是一个对一个错，是两种读法**：按主题分列，玩家知道"我现在想做内政"；按地理分列，玩家知道"我现在想往西打"。

规模：4251 行 / 59 任务 = **72 行每任务**；31 个专属修正；本地化 235 行（`hab_*` 156 + `HAB_*` 79）。

## 2 分岔：三格宽，选完就合流

三个 batch，各占 slot 1/2/3 的 **pos 2–3**，共 6 个格子：

| 格 | HRE 分支 | 德意志分支 |
|---|---|---|
| slot1 pos2 | `hab_imperial_borders`（帝国边界） | `hab_switzerland`（瑞士） |
| slot1 pos3 | `hab_imperial_capitals`（帝国都城） | `hab_develop_southern_germany`（经营南德） |
| slot2 pos2 | `hab_a_holy_empire`（神圣帝国） | `hab_bavaria`（巴伐利亚） |
| slot2 pos3 | `hab_true_holy_roman_emperor`（真正的罗马皇帝） | `hab_unify_germany`（统一德意志） |
| slot3 pos2 | `hab_imperial_ascendancy`（帝国优势） | `hab_brandenburg`（勃兰登堡） |
| slot3 pos3 | `hab_a_roman_empire`（罗马帝国） | `hab_prussian_officers`（普鲁士军官团） |

**语义很干净**：HRE 分支 = 制度路线（帝位、帝国改革、宗教统一）；德意志分支 = 领土路线（瑞士、南德、巴伐利亚、勃兰登堡、军事改革）。

机制实现（三层）：

1. **分岔点** `hab_secure_electors`（slot2 pos1）：
   - 条件分两支：你是皇帝时查 `calc_true_if { all_elector { preferred_emperor = ROOT; has_opinion = { who = ROOT value = 75 } } amount = 4 }`（4 个选帝侯支持你）；不是皇帝时查南德 20 省。
   - 效果：`ai = yes` 时 `random_list { 50 = {设 hre flag} 10 = {设 germany flag} }` → 40% 什么都不选。玩家走 `enable_branching_mission_review_without_ai = { key = HAB }`。
   - 顺带送波希米亚 PU CB，或波希米亚/厄尔士/摩拉维亚的永久宣称。
2. **未选状态**：三对 series 的 `potential` 都是"两个 flag 都没有"，里面只有占位任务 `hab_branching1`–`hab_branching6`，`trigger = { custom_trigger_tooltip = { tooltip = ... always = no } }`，永远不能完成，效果只有一句 `custom_tooltip`。本地化：`"This is a §YBranching Mission§!. Complete §YSecure Electors§! Mission to preview each branch."`
3. **选完**：`swap_non_generic_missions = yes` 刷新，series 按 flag 切换。旗标由 `common/scripted_effects/02_scripted_effects_preview_missions.txt:1445` 设置（不是任务文件自己设的）。

**成本**：接这套原生 UI 要吃三个文件共 **3357 行**框架（`scripted_effects` 1892 + `scripted_triggers` 997 + `custom_gui` 468）。不想吃就退回 flag 三态（经纬万邦的做法，零框架成本，但没有预览界面）。

## 3 奖励语法：奥地利最特别的是"奖励不浪费"

| 用法 | 次数 | 说明 |
|---|---|---|
| `add_country_modifier` | 34（31 个独立修正） | 常态 |
| **自适应奖励**（`add_prestige_or_monarch_power` / `add_army_tradition_or_mil_power` / `add_mercantilism_or_monarch_power`） | **14** | 满值时自动换成点数。对照组：奥斯曼 3 次、英国 6 次 |
| `give_claims`（按 region） | 10 | 整区宣称 |
| `add_permanent_claim`（按 area/省） | 14 | |
| `country_event` | 9 | 把选择权从任务挪到事件 |
| `define_advisor` | 4 | 造历史人物 |
| `set_country_flag` | 19 | 当状态机用 |
| `add_province_modifier` | 13 | 按省，不按国 |
| `change_government_reform_progress` | 3 | 推进改革 |
| `add_great_project_tier` | 2 | 奇观 |
| `is_emperor`（作为条件） | 27 | 全树最常用的单一条件 |

**最优样本：`hab_von_raab`（slot2 pos13）**

- 条件：贵族影响力 < 40（或没有贵族阶层）+ 总发展度 ≥ 1000
- 奖励：`define_advisor = { type = treasurer name = "Franz Anton von Raab" skill = 3 cost_multiplier = 0.25 }`
- 再给一个二选一事件：**镇压**（首都刷 6 队贵族叛军，解锁"限制贵族特权"）／**安抚**（贵族 +15 忠诚，改"王权至上"特权）

→ 这是"奖励 = 新动词 + 代价"的标准样本：不给数字，给一个能永久改变内政格局的开关，并且**两条路都要付钱**。

另一个样本：`hab_secure_electors` 的 trigger 自带两支（皇帝版/非皇帝版），同一个任务对不同局面的玩家问不同的问题。

## 4 它绕开了什么（逐条给证据）

### ① 完全不写"失去"

```
completed_by     0
has_disaster     0
num_of_rebel     0
is_at_war        0
stability        0
```

**维也纳（省 134）在这棵树里只出现两次，都是"你拥有它"**：`hab_vienna_waltz` 要求 134 的发展度和建筑数达标；`hab_vienna_university` 要求 134 建大学。

**1485 马加什·科尔温攻占维也纳、1490 才收复，整段不存在**（`events/FlavorHAB.txt` 里也没有：搜 `Corvinus`/`1485` 无结果；维也纳相关的只有 `hab_plague_of_vienna` 瘟疫修正）。

**反向对照**：匈牙利树里全都有——`hun_weaken_the_habsburgs`（削弱哈布斯堡）、`hun_overshadow_austria`（压过奥地利）、以及"布达发展度超过维也纳"的比较任务（`higher_development_than = 134`）。

→ **系统只给"向上"的方向写任务，"向下"交给灾难系统；而奥地利没有灾难。** 这是它的树看起来"顺"的根本原因，也是最容易加内容的地方。

### ② 不写"分家"：下奥地利 / 上奥地利 / 前奥地利，一个都没有

`[用户 03:29 确认]` 「三家」= 下奥地利、上奥地利、前奥地利（哈布斯堡的各支），以及 1521 年分五、1564 年分三这两次分家。

搜索整棵树的结果：

```
further_austria   0      inner_austria   0      upper_austria   0
lower_austria     0      styria          0      carinthia       0
carniola          0      graz            0      innsbruck       0
tirol             2（hab_tirol_silver_mine）
```

**唯一的落脚点是蒂罗尔，而且只当矿。** `hab_tirol_silver_mine`（slot1 pos11）的条件是 `gold_income = 5` + 省 73 `base_production = 7`；奖励是省 73 的永久修正 `hab_tirol_mine` + 触发 `flavor_hab.11`（施瓦茨银矿事件）。

蒂罗尔正是"前奥地利"的核心领地，但在这棵树里它**没有领地层面的意义，只有产出层面的意义**。施蒂里亚、克恩顿、卡尼奥拉（内奥地利的三块）零提及。

**为什么绕开**：EU4 没有"把国土分给兄弟"的机制。哈布斯堡的分家是**同一个家族在不同领地各自为政**，不是独立国家——引擎只能表达成"独立国家 + 联姻 + PU"，而那样一表达，奥地利的"统一"就变成了"吞并自己人"，跟游戏的其他机制冲突。所以它索性整块不写，用 `valid_for_personal_unions_trigger` + `cb_restore_personal_union`（5 次 `add_casus_belli` 基本都是这个）把一切合并都压成"联姻继承"。

### ③ 不写法理细节

选帝侯政治被压成"4 个选帝侯好感 ≥75 且 `preferred_emperor = ROOT`"。没有贿选、没有帝国议会投票过程。
宗教改革被压成两个开关：`hre_religion_locked`、`is_all_concessions_in_council_taken`。

### ④ 不写长期消耗

打奥斯曼 = `hab_beat_up_ottomans`（给 CB + 触发事件）+ `hab_crusade_ottomans`（给整区宣称 + 军队专业化）。没有 1529／1532／1683 的围城，没有两线作战的资源压力。

### ⑤ 不写小人物

59 个任务只有 4 次 `define_advisor`。除 von Raab 外基本是制度与领土。

### ⑥ 德意志三大诸侯缺一个

巴伐利亚（`hab_bavaria`）、勃兰登堡（`hab_brandenburg`）各有任务，**萨克森/维丁没有**——维丁只以图标名出现一次（`icon = spread_the_von_wettins`，被 `hab_spread_dynasty` 借用了这个名字）。

## 5 复现骨架（语法样板，不是设计）

三变体分岔，最小可运行形态：

```
WoC_austria_2 = {                       # 未选择：占位
    slot = 2
    generic = no
    potential = {
        tag = HAB
        NOT = { has_country_flag = hab_hre_branch }
        NOT = { has_country_flag = hab_germany_branch }
    }
    hab_branching1 = {
        icon = mission_unknown_mission
        position = 2
        required_missions = { hab_secure_electors }
        trigger = { custom_trigger_tooltip = { tooltip = HAB_this_is_a_branching_mission always = no } }
        effect  = { custom_tooltip = HAB_this_is_a_branching_mission }
    }
}

WoC_austria_2_holy_roman_empire = {     # 选了 A
    slot = 2
    potential = { tag = HAB  has_country_flag = hab_hre_branch }
    hab_a_holy_empire = {
        icon = holy_state
        position = 2
        required_missions = { hab_secure_electors }
        trigger = { ... }
        effect  = { ... }
    }
}

WoC_austria_2_germany = {               # 选了 B（同位置）
    slot = 2
    potential = { tag = HAB  has_country_flag = hab_germany_branch }
    hab_bavaria = {
        icon = duchy_of_bavaria
        position = 2
        required_missions = { hab_secure_electors }
        trigger = { ... }
        effect  = { ... }
    }
}
```

单条任务的完整字段（奥地利实际用到的）：

```
xxx_mission = {
    icon = <gfx/interface/missions 里的图标名>   # 可借用无关图标，奥地利借了 spread_the_von_wettins
    position = <行号>                             # 同一 slot 内唯一；多 series 靠它错开
    required_missions = { <前置任务> }            # 空 = 起点
    provinces_to_highlight = { <高亮哪个省/区> }
    trigger = { <完成条件> }
    effect = { <奖励> }
    ai_weight = { factor = 250 }                  # 可选
}
```

本地化三件套（缺一个界面上就是键名）：
```
hab_von_raab:0 "冯·拉布改革"
hab_von_raab_desc:0 "……"
hab_von_raab.tooltip:0 "……"        # 只在需要时
```

## 6 我能写 / 不能写（诚实自评）

**现在能直接写出来的**：series 骨架、`potential`/`trigger`/`effect` 的组合、17 种奖励字段、flag 状态机、三变体分岔、`give_claims` 批量化、事件挂接、本地化键、用 `tools/lint.py` 自检。

**还不能确定、必须进游戏验的**：

| 项 | 为什么 |
|---|---|
| 原生分支 UI 在 1.37.5 玩家端真的弹不弹 | 只有 15 个文件各用 1 次；`..._review` 与 `..._review_without_ai` 两个名字语义与行为是否真如字面，未验 |
| 分支 flag 必须写进 `02_scripted_effects_preview_missions.txt` 吗 | 那是原版文件，我们的 mod 要覆盖它就得跟版本绑死 |
| 8 列 / 40 行在 UI 上是否需要配套 | 经纬万邦只改了一个 gui，但可能有别的配合 |
| `completed_by` 过期是消失还是变灰 | 文档说消失，没实测 |
| 中文编码 + `§Y` 颜色码在这套界面里能不能显示 | 我们的本地化是三字节位图编码，tooltip 里的颜色标记是否被正确解析，未知 |

**结论**：数据层的写法我学会了，可以直接产出能过 lint 的文件；界面层（分支、列数、tooltip）必须靠第 0 步的实测，不能靠读代码推断。

## 7 你指的两处，核对结果

| 你说的 | 我核到的 |
|---|---|
| 维也纳被匈牙利控制（1485 马加什占，1490 收复） | **成立**。奥地利树 0 处；匈牙利树有 `hun_weaken_the_habsburgs`、`hun_overshadow_austria`、"布达发展度超过维也纳" |
| 上下奥地利、前奥地利（哈布斯堡各支） | **成立**。整树只有蒂罗尔，且只当银矿（`hab_tirol_silver_mine`）；施蒂里亚/克恩顿/卡尼奥拉/内奥地利零提及 |
| 三次分家（1521 分五、1564 分三） | **成立**。零表达；一切合并都走联姻—PU |

**三条合起来是同一个原因**：它们都是"同一家族的领地怎么分"的问题，而引擎只有"国家"这一种容器。分家要写成独立国家，那"统一"就变成"吞并自己人"；失去首都只能写成被占领，那任务就变成教玩家怎么失败。**所以这两类被整体放弃，不是遗漏，是引擎与体验的双重约束。**

→ 对我们最直接的含义（`[AI]` 判断，非方案）：如果要在明朝做同类内容（宗室、藩王、两京），**不能指望"领土分封"这类表达**，得用"同一国家内部的状态变量 + 修正 + 事件"来承载，而不是真的分裂国家。
