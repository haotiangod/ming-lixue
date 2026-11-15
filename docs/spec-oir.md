# 征伐瓦剌（北线）设计与落地

**状态**：2026-11-14，**首个任务与首个事件已落代码**（未进游戏实跑）。
**代码落点**：`src/court/events/zz_lixue_oir.txt`、`src/court/common/event_modifiers/zz_lixue_oir.txt`、
`src/missions/missions/zz_lixue_missions_oir.txt`、`_local/zz_lixue_oir_l_english.yml`。

**出处标记说明**：本文件凡写 `[待确认 2026-11-14]` 者，原话取自用户当日会话/任务书
（`docs/prompt-oir.md` 同文）。原话真实，但**尚未登记进 `AUTHORITY.md`**（该文件不在本轮允许改动的
范围内），按 `AGENTS.md` §15.2 还不能当依据，故降级标记；登记后应改回 `[用户 2026-11-14]`。

---

## 1 口径（用户已给，本稿不改）

| 项 | 内容 | 出处 |
|---|---|---|
| 时间窗 | 1449 土木之变起，**1454 也先被杀为止**；此后再写「寇边」不合史实 | `[待确认 2026-11-14]` |
| 视角 | 明廷视角；可贬瓦剌（狼子野心、邀求赏赉无有餍足），**不写**「朝廷失察」「边臣玩忽」 | `[待确认 2026-11-14]`；D-0034 §二 |
| 宣战写法 | `declare_war_with_cb` + `cb_imperial`，不走常规找 CB | `[待确认 2026-11-14]`；D-0034 §一 |
| 「属国」 | 默认含朝贡国；确实不含才显式写「不含朝贡」 | `AGENTS.md` §10.1 |
| 界面术语 | 面板那条叫「人心所向」，条里的数叫「民心」 | `AGENTS.md` §10.3 |
| slot | 6 / 7 | `[待确认 2026-11-14]`；D-0041 §二 |

---

## 2 原版已经占了哪些坑（我们不重写）

原版 `events/flavorOIR.txt` 是一条完整的土木链（文件头自注 `# Tumu Crisis by Daniel Tolman`），
由瓦剌视角驱动，和我们的线**共用同一场战争**：

| 原版事件 | 行号 | 干什么 | 我们怎么处理 |
|---|---|---|---|
| `flavor_oir.1` | `flavorOIR.txt:7-43` | 明在**与瓦剌交战中**、君主 MIL<2、非摄政、男君 → 君主转将领（fire 1/shock 0），挂 `mng_militry_incompetence` | **不碰**。这是土木的前置，正是我方 `lixue_oir.1` 宣战之后才会满足的 |
| `flavor_oir.2` | `:46-73` | 君主亲领的部队战败（触发器 `on_battle_lost_unit`，`00_on_actions.txt:827-848`）→ 英宗被俘 | **不碰** |
| `flavor_oir.3` | `:76-111` | 明侧通知：天命 −20（若为中国皇帝）、稳定 −1、太子与君主流亡、立 2/2/2 摄政 | **不碰** |
| `flavor_oir.4` | `:114-183` | 1825 天后：太子流亡在外则复位，否则另立新君 | **不碰** |
| `flavor_oir.5 / .6` | `:186-240` / `:243-282` | 也先攻北京（省 1816）→ 索降，明失华北控制权、天命 −50 | **不碰** |
| `flavor_oir.7` | `:286-322` | 上皇在囚中死，MTTH 120 月 | **不碰** |
| `flavor_oir.8` | `:325-372` | 1600 年后准噶尔登场 | 与本线无关 |

**之后的剧本不维护**（AGENTS §0 P0 铁律，用户 2026-11-14 17:31）：本 mod 只管
1444.11.11 开局，原版 `history/` 里的日期君主条目不读、不查证、不作为设计依据。

原版 `flavor_oir.3`（`flavorOIR.txt:76-111`）在土木之后会 `define_ruler` 立一个
`regency = yes` 的 2/2/2 摄政；用户 17:08 要「废除原版摄政，改立朱祁钰」，故
`lixue_oir.6` 用 `define_ruler` 覆盖它。原版后续「再立新君」由 `.3` 清
`mng_emperor_captured` 静默（见 §3.3）。

原版任务树里另有两个对瓦剌的任务，同属 `DOM_Chinese_Missions.txt`（整份复制、不许加东西）：
`mng_tumu_crisis`（`:18`，slot 1）、`mng_nomadic_frontier`（`:2709`，slot 3）。

---

## 3 事件链（现行，2026-11-14 定）

早稿（我 11-14 半夜提的「京师戒严 / 上皇南还 / 也先僭号 / 也先伏诛」四环）**作废**：
用户当日改口径，改由任务「征伐瓦剌」的 A2 路径引出「兵甲已足」。四条未进代码，不留残迹。

| id | 标题 | 谁触发 | 状态 |
|---|---|---|---|
| `lixue_oir.1` | 瓦剌寇边 | MTTH 月事件，1449 ≤ 年 < 1454 | 既有（D-0034），本轮只加两个 flag |
| `lixue_oir.2` | 兵甲已足 | 任务 `lixue_zhengfa_wala` 的 A2 路径 | **已落** |
| `lixue_oir.3` | 土木之变 | 读原版置的 `mng_emperor_captured` | **已落**（新，2026-11-14） |
| `lixue_oir.4` | （隐藏）组织崩溃摘除 | 修正还在且未与 OIR 交战 | **已落**（新，2026-11-14） |

### 3.1 `lixue_oir.1` 的两处改动（只加不换）

| 改动 | 为什么 |
|---|---|
| `immediate = { set_country_flag = lixue_oir_koubian_fired }` | A2 要判「寇边事件已触发」，任务侧必须读得到 |
| 选项 b 加 `set_country_flag = lixue_oir_south_first` | A2 专指「择南事方殷」这条路，A1/A3 都不需要 |

### 3.2 `lixue_oir.2` 兵甲已足（已落）

`is_triggered_only = yes`，唯一选项「简阅京营」。

**这条是架空线**：`lixue_oir.1` 的「王于兴师」走史实线（开战 → 原版土木链可能触发）；
本事件只由 A2 路径（选「南事方殷」、未立刻开战）拉起，所以正文**不得出现「土木之后」**
这类既成事实，改写成「朝议以虏势方张，未可轻出；乃简…团练」。

效果全部按用户 2026-11-14 原话：

| 效果 | 实现 | 依据 |
|---|---|---|
| 陆军士气 +5%，**持续到统治者结束** | 修正 `lixue_oir_bingjia_yizu`（`land_morale = 0.05`）用 `add_ruler_modifier` 挂到君主身上，君主一死自动消失 | 原版 `flavorOIR.txt:68-71` 同法（`oir_captured_mng_emperor`）；修正可放 `common/event_modifiers`（`00_event_modifiers.txt:11436`） |
| 行政 +1，满 6 转换 | `if = { limit = { NOT = { adm = 6 } } change_adm = 1 } else = { add_adm_power = 100 }` | 原版 `99_Hansa_Missions.txt:339-345` 的范式；换算值用户 2026-11-14 定为 100 |
| 特质「鼓舞」 | `add_ruler_personality = inspiring_leader_personality`（汉化名「鼓舞人心」），**直接加、不判槽**（用户 2026-11-14：满了自动不上，交引擎） | `common/ruler_personalities/00_core.txt:1908`；裸写法见 `FlavorPirates.txt:103` |

### 3.3 `lixue_oir.3` 土木之变（已落，2026-11-14）

定位：**被俘方（明）的组织崩溃**。原版 `flavor_oir.2`（瓦剌侧）与 `flavor_oir.3`（明侧通知）
描述与效果一个字不动；本事件只读原版置的 `mng_emperor_captured`（`flavorOIR.txt:60`）——
这就是用户说的「原版土木条件不变」：不复制条件，也不放宽。

| 效果 | 实现 |
|---|---|
| 陆军士气 −20% | 修正 `lixue_oir_org_collapse` 的 `land_morale = -0.2` |
| 募兵时间 +100% | 同修正的 `global_regiment_recruit_speed = 1.0`（该字段正值 = 更慢） |
| 失去 50k 人力 | `add_manpower = -50`（负值原版有用例，`CanalEvents.txt:779`） |
| 持续到与瓦剌战争结束 | 修正挂 `duration = -1`，由隐藏事件 `lixue_oir.4` 在 `NOT = { war_with = OIR }` 时摘除 |

**为什么用隐藏事件兜**：引擎没有「和平即失效」的修正时长；挂 `on_peace_actor` 要新增
`common/on_actions` 文件，不在本线允许改动范围。代价是停战后最晚一个月才摘，肉眼难辨。

**为什么玩家几乎不会触发**：原版土木要求明君主 MIL<2、非摄政、男君，且**君主亲领的部队战败**
（`flavorOIR.txt:15-22`、`00_on_actions.txt:827-848`）。大明玩家极少把皇帝送上前线；
这条是留给 M6 演周边、扮演瓦剌时看的。

**「特质不满上」不再处理**：全库搜 `num_of_ruler_personalities` **0 命中**，引擎没有「槽是否已满」的触发器；
用户 2026-11-14 定「不用管，满了自动不上」——直接加，槽满时由引擎自行忽略。
本事件 `fire_only_once`，同一君主只加一次，不存在重复。

---

## 4 任务树

### 4.1 树形（用户 2026-11-14 给的 Mission Forge 草稿）

```
征伐瓦剌（分支任务）
 ├─ 斡难河源 → 罢黜伪元      ← 默认走这条（三条均已落）
 └─ 土木之变 → 周公称王      ← 仅 lixue_oir.3 触发后替换（2026-11-14 16:00 已落）
```

「再临北海」已改名，草稿里不再有该节点。

**默认走左支，只有土木之变触发才整段替换**（用户 2026-11-14 定）。

### 4.2 已落：征伐瓦剌（`lixue_zhengfa_wala`）

`slot = 6`、`position = 1`、`required_missions = { }`、`icon = mission_chinese_general_riding`。
判词逐条对应（用户原话「以下条件至少满足之一」）：

| 组 | 用户判词 | 代码 |
|---|---|---|
| A1 | 与瓦剌交战 | `war_with = OIR` |
| A2 | ① 事件瓦剌寇边已触发 ② 选了「南事方殷」③ 人力 ≥ 50k ④ 陆军 ≥ 150k ⑤ 已轻蔑侮辱瓦剌 | ①② 合成一句 `custom_trigger_tooltip` 包两个 flag；③ `manpower = 50`；④ `army_size = 150`（原版用例 `DOM_Chinese_Missions.txt:975`）；⑤ `OIR = { has_been_insulted_by_root = yes }`（原版脚本触发器 `00_scripted_triggers.txt:1289`，任务用例 `DOM_Ottoman_Missions.txt:234`） |
| A3 | ① 瓦剌不存在 ② 本国拥有蒙古地区所有省份 | `NOT = { OIR = { exists = yes } }` + `mongolia_region = { type = all  owned_by = ROOT }`（region 存在：`map/region.txt:645`） |

奖励：**A1、A3 → 100 金币**；**A2 → 事件 `lixue_oir.2`**。
判定次序：**A2 优先**（用户 2026-11-14 定）。A1 与 A2 同时成立时按 A2 走、弹事件；
只剩 A1/A3 才给钱。实现上 `effect` 里把 A2 条件重述一遍——触发器是 OR，取反写不出来。

### 4.3 分支怎么落：同 slot 两段，potential 互斥（方案 A，用户 2026-11-14 定）

```
lixue_oir_col1   slot = 6   potential = { tag = MNG  NOT = { has_country_flag = lixue_oir_tumu_fired } }
    征伐瓦剌 p1 / 斡难河源 p2 / 罢黜伪元 p3

lixue_oir_col1b  slot = 6   potential = { tag = MNG  has_country_flag = lixue_oir_tumu_fired }
    土木之变 p1 / 周公称王 p2
```

`lixue_oir_tumu_fired` 由 `lixue_oir.3` 的 `immediate` 置（`src/court/events/zz_lixue_oir.txt:178`）。

**2026-11-14 16:00 已落地**：两段同批写完，`col1` 的 `NOT flag` 与 `col1b` 一起加，
不再有「撤了没得补」的空窗（原先的顾虑见 git 历史）。

**原版三处同一机制**：

| 原版 | 做法 |
|---|---|
| `DOM_Britain_Missions.txt:706 / :932` | 大不列颠线与安茹线**同 slot 2**，靠 `eng_took_gbr_branch` / `eng_took_ave_branch` 互斥；续段 `:1167 / :1231` 同法 |
| `AFR_Mali_Missions .txt:43 / :127 / :180` | 三段同 slot 1，多一个「问号占位段」（`icon = mission_unknown_mission`） |
| `DOM_Chinese_Missions.txt:4698 / :4833` | 明自己的海禁任务，同 slot 4 position 4，靠 `mng_dynamic_1` / `mng_dynamic_2` 三态切换 |

**为什么不用马里的问号占位**：马里与海禁的分支是**玩家点任务选**出来的（`selectable_mission_trigger_tt`），
我们没有这个动作——分支由事件给，玩家无从选。征伐瓦剌本身就占着分支前的位置，不必再叠一个占位任务。

**两段不需要拓扑等价**（用户 2026-11-14 问）：原版安茹线 3 条、大不列颠线 5 条，position 3/5/6 对 3/5/6/8；
马里三段 1/1/2 条。`position` 只在本段内部有意义，一段有几层、同层并排几条，都不影响另一段。

**两处代价**：

1. 右段**不跨段写 `required_missions`**。若写 `required_missions = { lixue_zhengfa_wala }`，一旦征伐瓦剌未交
   而左段已消失，两条路同时锁死。跨段引用未经实测；但**段内引用是原版标准写法**，所以
   `lixue_zhougong_chengwang` 写了 `required_missions = { lixue_tumu_zhibian }`，不冲突。
2. 土木之变一触发，左段整段撤下，**征伐瓦剌若还没交就一起没了**。概率低（土木要求明君主亲征被俘，
   那时 A1 早已满足、随时可交），但确实存在。

### 4.4 已落：斡难河源（`lixue_wonanheyuan`，slot 6 position 2）

用户 2026-11-14 定的任务名。**「忽里勒台」不能当任务名**——它是蒙古军政大会，不是地名；
1206 年铁木真在斡难河源开忽里勒台、称成吉思汗，取「斡难河源」正是为了那句对比：
「昔尔祖先由此兴，今尔子孙如羊群」。

| 项 | 内容 |
|---|---|
| 前置 | `lixue_zhengfa_wala` |
| A1 | 与瓦剌交战 + 控制 `2190`（哈拉和林）+ 控制瓦剌都城 + 控制蒙古汗国都城（KHA 大库伦） |
| A2 | 瓦剌不存在 + 蒙古全境归明 |
| 效果 | **A1 优先**：弹 `lixue_oir.5`「前进」；只剩 A2 则蒙古全境 `add_separatism = -10` |

**坐标与译名的坑**：游戏里没有「斡难河」这一省，目标省取 `2190 Qaraqorum`（哈拉和林，蒙古旧都）。
中文补丁把 2190 译作「巴彦洪戈尔」，与哈拉和林对不上，所以三处控制点全部用
`custom_trigger_tooltip` 写死面板文字（`lixue_oir_tt_karakorum` 等），指路靠 `provinces_to_highlight`。

**KHA 必须加 `exists`**：蒙古汗国可能被灭，灭国后 `capital_scope` 会让解析器失步
（ENGINE-FACTS 记的那个坑：一个坏触发器废掉后面整段）。

### 4.5 已落：罢黜伪元（`lixue_bachu_weiyuan`，slot 6 position 3）

| 项 | 内容 |
|---|---|
| 前置 | `lixue_wonanheyuan` |
| 条件 | 瓦剌不存在 + 蒙古（KHA）不存在 + 蒙古全境由明或其**非朝贡**属国持有 |
| 效果 | 军事 +2（君主满 6 则折 100 点）；`lixue_oir_bachu_weiyuan` 永久，天命每月 +0.1 |

**「属国不含朝贡」怎么落的**：用引擎内置触发器 `country_or_non_sovereign_subject_holds = ROOT`
——「非主权属国」不含朝贡国（朝贡是主权国家）。原版用例 `events/flavorTIM.txt:670`、
`AlcheringaEvents.txt:18`。

**这条同时补了前面的漏**：用户 2026-11-14 指出「前面没允许属国持有」。征伐瓦剌 A3 与斡难河源 A2
的 `owned_by = ROOT` 已一并换成上面的触发器；提示键也从 `lixue_oir_tt_mongolia_all_owned`
改为 `lixue_oir_tt_mongolia_held`（「蒙古诸省尽属国朝或藩属」）。

**天命时长待定**：用户只说「每月 +0.1」，没给期限，暂定永久（`duration = -1`）。要限期改一处。

### 4.6 已落：土木之变线（col1b，2026-11-14 16:00）

用户判词：`条件：触发了土木之变`（series potential）；`周公称王：条件当前统治者是朱祁钰，
与瓦剌处于战争状态；效果：获得 50 贤能值，国家人力修正 +20% 持续 5 年`
（「正统性」于 17:08 由用户改为贤能值——天朝制不用正统）。

| 任务 | position | 条件 | 效果 |
|---|---|---|---|
| `lixue_tumu_zhibian` 土木之变 | 1 | `has_country_flag = lixue_oir_tumu_fired` | 触发事件 `lixue_oir.7`「南渡之议」 |
| `lixue_zhougong_chengwang` 周公称王 | 2 | `has_ruler = "Qiyu"` + `war_with = OIR` | `add_meritocracy = 50` + `lixue_oir_zhougong`（`global_manpower_modifier = 0.2`，1825 天） |

`Qiyu` 是朱祁钰（景泰帝）在游戏里的名字。本线不查证之后的剧本；
所以 p2 的 `has_ruler` 不再只靠历史脚本。`has_ruler` 的原版任务用例见
`EMP_Burgundian_Missions.txt:1840`、`KoK_Qara_Qoyunlu_Missions.txt:1930`。
**中国式 `monarch_name` 是否影响匹配，未实测**，见 §7。

**两个配套事件**（编号已登记在 `docs/EVENTS-INDEX.txt` [42] / [43]）：

- `lixue_oir.6`「郕王登基」——用户要求「立刻触发（只要点击蒙尘）」，由 `lixue_oir.3` 的
  选项 `country_event` 同日拉起。17:08 起不再纯叙事：`define_ruler` 立 Qiyu(3/3/4)
  覆盖原版摄政、特质与年龄随机；`add_meritocracy = -100` 再 `= 10` 把贤能值定为 10。
  正文后两段保留「周公称王」文本，前两段补「监国不可久摄 → 三上笺劝进 → 即皇帝位、
  遥尊上皇、改元景泰」；选项「奉笺劝进，即皇帝位」。
- `lixue_oir.7`「南渡之议」——由 p1 任务触发；文本自拟（本《明史·于谦传》徐珵请南迁、
  于谦「言南迁者，可斩也……独不见宋南渡事乎」）；选项「言南渡者，斩」；
  效果 `lixue_oir_nandu`（陆军士气 +5%，1825 天）。

**触发时机已确认**（用户 2026-11-14 17:00）：「南迁南渡都行，由任务触发」。
`lixue_oir.7` 挂在 p1 任务上、点完分支第一条即弹；「南渡淮河？」的问号销项。
「点蒙尘立刻弹」的只有 `lixue_oir.6` 郕王登基，两条不混。

### 4.7 slot > 5 已验（2026-11-15）

引擎认 slot 6：用户 2026-11-15 进游戏开任务面板，本线 col1 在 slot 6 成列显示
（征伐瓦剌 → 斡难河源 → 罢黜伪元），与西南链 slot 1/2 同时在列；slot 3/4/5 因通用任务
对 MNG 关闭而空。面板 gui 的 `max_slots_horizontal = 10`
（`src/missions/interface/countrymissionsview.gui:327`）即本节上限，无需再退回
「与西南链共用 1/2、potential 互斥」的方案。记录见 `ENGINE-FACTS.md`「任务树结构」。

---

## 5 与西南链：单向让路，不做双向互斥

两条线都是对外用兵，玩家不可能同时打两场；但**西南链的文件不在本线允许改动范围内**
（`zz_lixue_missions_sw.txt` 归西南线独占），所以互斥只能由北线单方面承担：

1. **事件层分叉**：`lixue_oir.1` 的选项 b 就是「南事方殷」，选它即「先南后北」，并置
   `lixue_oir_south_first`——这正是 A2 路径的入口。
2. **任务层让路**：北线后续节点凡要动兵，条件里带「未与麓川交战」；本节点的 A2 本身要求
   先择「南事方殷」，即南边已了。
3. **不改西南链**：它的触发器是 `war_with = MMA`，只在打麓川时推进，不会因北征白送奖励。

要做硬互斥（选北线就锁死西南）得改西南文件，需要另行授权。

---

## 6 数值表（全部 `[AI 数值]`，待调）

| 位置 | 数值 | 说明 |
|---|---|---|
| 任务 A2 | 人力 ≥ 50k、陆军 ≥ 150k | 用户给定，照抄 |
| 任务奖励 | A1/A3 100 金币 | 用户给定 |
| 事件效果 | 陆军士气 +5%（`land_morale = 0.05`） | 用户给定 |
| 事件效果 | 行政满 6 折 **100** 行政点 | 用户 2026-11-14 定 |
| 修正 `lixue_oir_bingjia_yizu` | 无条件、随君主 | 用户给定「持续到统治者结束」 |
| 任务「斡难河源」A2 | 蒙古全境分离主义 −10 年 | 用户 2026-11-14 定 |
| 事件「前进」 | 省份战争分数花费 −10%，730 天 | 用户给定「两年」 |
| 事件「前进」宣称 | 整个 `mongolia_region`，跳过已属己有的省 | 用户 2026-11-14 定 |
| 任务「罢黜伪元」 | 军事 +2，君主满 6 折 100 点 | 用户 2026-11-14 定 |
| 修正 `lixue_oir_bachu_weiyuan` | 天命每月 +0.1，永久 | 数值用户给定；**时长未给，暂定永久** |
| 事件「南渡之议」 | 陆军士气 +5%，五年 | 用户 2026-11-14 定 |
| 任务「周公称王」 | 贤能值 +50、国家人力 +20%，五年 | 原写「正统性 +50」，用户 17:08 改为贤能值 |
| 事件「郕王登基」 | Qiyu 固定 3/3/4、贤能值定为 10、特质随机 | 用户 2026-11-14 17:08 定；贤能值用 `add_meritocracy = -100` 再 `= 10` 两步 |

---

## 7 待验与风险

| 项 | 状态 | 怎么验 |
|---|---|---|
| `slot = 6` 引擎是否认 | **未验** | 进游戏看面板列数 |
| 整条任务是否出现在面板、条件红绿是否正确 | **未验** | 开大明，看 slot 6 首格是否「征伐瓦剌」 |
| A2 路径能否走通（flag → 资源 → 侮辱） | **未验** | 控制台：`event lixue_oir.1` 选 b，再补人力/陆军、对瓦剌侮辱 |
| `has_been_insulted_by_root` 在 OIR scope 读 ROOT 是否正确 | 有原版同型用例，未实跑 | 同上；侮辱后点任务看是否转绿 |
| `custom_trigger_tooltip` 包两个 flag 的显示 | 未验 | 看条件行是否显示成一句中文而非键名 |
| 事件 `add_ruler_modifier` 是否显示为君主修正 | 未验 | 触发后看君主面板 |
| 「特质槽已满」 | **引擎无该触发器**（全库 0 命中） | 不处理：直接加，槽满由引擎忽略（用户 2026-11-14 定） |
| `declare_war_with_cb` + `cb_imperial`（既有事件） | 仍未实测 | 见 D-0034 |
| 同 slot 两段 `potential` 是否真的互斥 | **未验** | 置 `lixue_oir_tumu_fired` 前后各看一次面板；两段并排挤在一起就说明方案 A 不成立 |
| 分支事件的触发链（.6 同日 / .7 由任务） | **未验** | 见 `docs/UNVERIFIED.md` D10–D14、E1–E5 |
| `add_meritocracy = -100` 是否被钳到 0 | **未验** | 看 `lixue_oir.6` 选项点完后贤能值是否恰为 10；若溢出或无效，改用脚本效果或直接给 |
| `define_ruler` 是否真的覆盖原版摄政 | **未验** | 点「乘舆蒙尘」后看君主是不是 Qiyu 3/3/4、有没有摄政标记 |

---

## 8 需要你拍板的

已拍板并落地：A2 优先、满 6 折 100 点、特质直接加不判槽、默认走左支只有触发才替换、
分支两条判词与两个事件文本、南渡之议由任务触发、郕王登基改立 Qiyu(3/3/4) 并把
「正统」换成贤能值、之后的原版剧本不维护（P0）。

仍待你定的：

1. **「贤能值设为 10」的写法是否成立**：引擎没有 `set_legitimacy` / `set_meritocracy`，
   按你给的「先 -100 再 +10」用 `add_meritocracy` 两步实现，负数是否被钳到 0 未实测。
   若不成立，只能改脚本效果或接受近似值。另：`define_ruler` 未写 `age` / `claim` /
   `personality`（用户只给了三维与「特质随机先」），年龄与宣称强度交引擎随机；
   若要固定年龄说一声。
2. **slot 6 的验证**——要你开一次游戏，我跑不了。
3. **`AUTHORITY.md` 是否补登**今天的口径。

按 P0 铁律，1444.11.11 之后的剧本、历史脚本、原版后续事件不列为待办或待验证项
（原版「再立新君」已按你要求静默，见 §3.3 / `UNVERIFIED.md` D14）。

---

## 9 落地顺序（余下）

**两条支线已全部写完**（默认支三条、分支两条 + 四个配套事件）。接下来只剩验证：

1. 开游戏先验 E1 / E3（整列替换是否成立）与 B2（slot 6 是否认）——这两条不成立，
   后面所有任务位置都要重排，别先测细项。
2. 再走一遍闭环：点「乘舆蒙尘」→ 郕王登基（换君 3/3/4、贤能值 10）→ 分支出现
   → p1 → 南渡之议 → p2 → 周公称王（贤能值 +50）。
3. 结果回填 `docs/UNVERIFIED.md` §7；按不通过项改代码。
4. 每步跑四条命令；`EVENTS-INDEX` 只追加本线条目。
