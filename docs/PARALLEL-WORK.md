# 并行开发协议

> 起因：`[用户 2026-11-14 00:22]`「我是不是应该学习一下子代理技术，就像现在你审查文件我停止开发了。
> 但是事实上开发新的如征伐瓦剌是可以独立进行的。是否，需要，以及怎么做」
>
> 本文回答三件事：**要不要**（要，但不是学工具）、**边界在哪**（实测文件表）、**怎么开工**（任务书模板）。

> **现行口径（2026-11-24 用户定）**：西南（云南、西藏）＋原瓦剌已合成**一条北疆线**（即现在写的线，工作树 `ml-oir` / 分支 `feat/oir`）。旧「单独瓦剌线／瓦剌—西域独立线」表述已过时，下文相关处加注保留原文；西南目前任务太少，暂附在北疆线里，未来任务够了可再细化独立。**旧独立瓦剌线已废除。**

---

## 1 先分清两件事，别混

| | 解决什么 | 你现在的用法 | 瓶颈 |
|---|---|---|---|
| **多会话**（你开两个对话） | 两条**独立开发线**同时推进 | 一个会话在审阅，你就只能等 | 文件冲突 |
| **子代理**（我在一个会话内开） | 一个任务内部的**并行探查**（比如同时查 5 个文件） | 我审阅时已经这么用 | 上下文隔离，不解决「两个功能同时做」 |

你说的痛点——「你审查文件我停止开发」——是**第一种**。子代理解决不了它：
子代理跑在我的会话里，我看完才整合，你仍然只能等这一轮结束。

所以要学/要建的不是「子代理技术」，是**把任务切到文件不重叠**。
切开了，你开两个会话各自干，仓库当同步点；切不开，开十个会话也是互相踩。

---

## 2 什么时候可以并行：三个判据

一条开发线能独立开工，须同时满足：

1. **文件不重叠**：它要改的文件，另一条线一个都不碰（见 §3 的所有权表）。
2. **不抢台账**：它不需要改 `DECISIONS.md` / `AUTHORITY.md` 的同一处（台账规则见 §4）。
3. **不依赖未定决策**：它用的数值、口径都已定。若依赖「待你审判」的条目，就还不能开工。

三条都满足 → 可以开第二个会话；缺任一条 → 串行。

**反例**（不可并行）：
- 「改六经数值」——要动 `DECISIONS.md` 的 D-0021/D-0035，还要动宗教层与 loc，和「审阅宗教层」完全重叠。
- 「重跑地图」——动 `mod/history`、`mod/map`、`provinces` loc，牵一发动全身，且必须整份重生成。

**正例**（可并行）：
- 「征伐瓦剌」——只碰 court 模块的 2 个 oir 文件 + 任务树 1 处 + 自己的 loc 文件。
- 「西南土司（M3）」——碰 missions 模块与地图，与瓦剌线不重叠（但两者都动任务树，要分先后，见 §5）。
  > **过时注（11-24）**：「瓦剌线」已并入北疆线；西南目前也附在北疆线里（任务太少，未来可再独立）。二者不再是需要排先后的两条独立线。

---

## 3 文件所有权表（2026-11-14 实测）

### 3.1 独占区：一条线的私有文件，别人不许碰

**一条线 = 一组文件 + 一个 slot + 一组符号前缀。三样都占住了才算独占**（2026-11-15 补两列，
原来只有文件列，导致没人知道 slot 6 已被谁占）。

| 开发线 | 私有文件 | 占 slot | 命名空间（事件 id ／ flag ／ 修正键） | 现状 |
|---|---|---|---|---|
| **北疆线**（原「北线：瓦剌—西域」，11-24 并入西南后改称；文件名沿用 `oir` 前缀） | `src/missions/missions/zz_lixue_missions_oir.txt`（614 行）<br>`src/court/events/zz_lixue_oir.txt`（709 行）<br>`src/court/common/event_modifiers/zz_lixue_oir.txt`（97 行 / 10 键）<br>`_local/zz_lixue_oir_l_english.yml`（89 键） | **6（col1）** | `lixue_oir.*` ／ `lixue_oir_*` | 8 节点 + 11 事件，未进游戏 |
| **土木支**（北线的第二支，不是第四条线） | 待建四件：`court/events/zz_lixue_tumu.txt`、`court/common/event_modifiers/zz_lixue_tumu.txt`、`_local/zz_lixue_tumu_l_english.yml`、`missions/zz_lixue_missions_tumu.txt`（T2 才建） | **借 6（col1b）** | `lixue_tumu.*` ／ `lixue_tumu_*` | 未建；判别标签 `lixue_oir_tumu_fired` 只读（§3.4.1） |
| **宗教层**（三派／六经／华夷／融合／灾难） | `src/religion/**` 21 个源（**除** `event_modifiers/zz_lixue_southwest.txt`，那 2 个键归西南线）<br>`src/religion/customizable_localization/`<br>`_local/zz_lixue_religion_l_english.yml`（177 键，2026-11-15 拆出）<br>`_local/zz_lixue_schools_l_english.yml`（42 键，六经）<br>`_local/zz_lixue_he_l_english.yml`（179 键）<br>`_local/zzzz_lixue_piety_l_english.yml` | 无 | `lixue.*` ／ `lixue_harmonized_*`、`lixue_fuse_*` ／ `harmonized_*`、变量 `lixue_yishi` 等 | 已实跑（D-0050～D-0052） |
| **西南任务链** | `src/missions/missions/zz_lixue_missions_sw.txt`（301 行）<br>`src/court/events/zz_lixue_southwest.txt`（182 行）<br>`src/religion/common/event_modifiers/zz_lixue_southwest.txt`（16 行 / 2 键）<br>`_local/zz_lixue_sw_l_english.yml`（38 键，2026-11-15 拆出） | 1 ／ 2 | `lixue_sw.*` ／ `lixue_sw_*` | 4 条任务，未进游戏；卡 M3 名单 |
| 内政 ／ 平衡 | `src/court/decisions/zz_lixue_balance_decisions.txt`、`src/court/events/zz_lixue_heir.txt`<br>`_local/zz_lixue_heir_l_english.yml`（3 键）、`_local/zz_lixue_test_l_english.yml`（20 键，测试用） | 无 | `lixue_balance*`、`lixue_heir.*`、`lixue_test.*` | 已写 |
| 地图 ／ 省份 | `tools/rebuild_han.py`、`tools/split_luchuan.py`、`mod/history`、`mod/map`、`_local/zzzz_lixue_provinces_l_english.yml` | 无 | 省名 ／ 形容词键 | 整份重生成，做时全员停 |
| 全部线的 loc 编码 | `tools/build_loc.py`（只读 `_local/`、只写 `mod/localisation/`） | — | — | 幂等，人人可跑 |

### 3.2 共享区：**只能追加，不能改写**

| 文件 | 用法 | 冲突风险 |
|---|---|---|
| `docs/DECISIONS.md` | 追加新 D 条目（编号先占位，见 §4） | 两条线同时追加 → 尾部冲突，好解 |
| `docs/AUTHORITY.md` | 按日期节追加原话 | 同上 |
| `docs/PROGRESS.md` | 改里程碑行 / 追加台账行 | 改同一行会真冲突，**开工时先占行** |
| `docs/EVENTS-INDEX.txt` | 表头数字 + 事件条目 | 表头数字两边都要改，**由收口方统一改** |
| `data/modules.json` | 新增手写文件要登记 | 一行，冲突好解 |
| `.gitignore` | 新增产物路径要登记 | 一行 |

### 3.3 冲突高发区：**必须排先后**

| 文件 | 为什么危险 | 规矩 |
|---|---|---|
| ~~`src/missions/missions/DOM_Chinese_Missions.txt`~~ | **2026-11-14 已解除**：西南链已拆到 `zz_lixue_missions_sw.txt`，该文件恢复为纯原版内容（7500 行），谁都不许往里加东西 | 新链一律新建 `zz_lixue_missions_<线>.txt` |
| `src/religion/common/scripted_effects/zz_lixue_effects.txt` | 全库被 10 处引用，融合 / 虔诚 / 华夷都调它 | 同上 |
| ~~`_local/zz_lixue_schools_l_english.yml`~~ | **2026-11-15 已解除**：按命名空间拆成 5 个源（religion 177 / schools 42 / sw 38 / heir 3 / test 20，见 §6），每线只碰自己那个 | 新线一律新建自己的 `zz_lixue_<线>_l_english.yml` |

### 3.4 任务链怎么并行（2026-11-14 实测后定）

**先说结论：不要按「上下游」切给两个 AI。** 上下游是链上耦合最强的两点——
上游任务给的条件、奖励、写的变量，下游任务立刻要读。拆给两个人，等于先要
把接口（任务 id、依赖关系、给了哪些 flag/变量/修正）全部定死再开工，稍有变动就双边返工。
一条链的上下游，**由同一个 AI 连写**，上下文才连得上。

**正确的切法是按 series（分支）切**，一条链一个 AI：

| slot | 现在是谁 | 归属（文件:行） |
|---|---|---|
| 1 | 原版 `Chinese_Missions` + 我们的 `lixue_sw_col1`（石烂江枯） | 西南线 `zz_lixue_missions_sw.txt:30` |
| 2 | 原版通用军事 + 我们的 `lixue_sw_col2`（四讨／安抚／三宣） | 西南线 `:74` |
| 3 / 4 / 5 | 原版通用（行政／外交）+ `asian_missions` | 原版，别动 |
| **6** | **两支共用**：`col1` 瓦剌（`zz_lixue_missions_oir.txt:44`）／`col1b` 土木（`:540`），靠 `lixue_oir_tumu_fired` 互斥 | 北线独占 slot 号，写法见 §3.4.1 |
| **7** | **北线 `col2`**：确立王化（`zz_lixue_missions_oir.txt` 末段），与 col1 的 p5 同行并列；与 col1 同 potential（土木一来一起撤下） | 北线；2026-11-15 实测渲染 |
| 8–10 | 空 | 新链用这里 |

面板 gui 的 `max_slots_horizontal = 10`（`src/missions/interface/countrymissionsview.gui:327`）。

> **已实测（2026-11-15）**：引擎认 slot 6。用户进游戏开任务面板，`zz_lixue_missions_oir.txt`
> 的 col1 在 slot 6 成列显示（征伐瓦剌 → 斡难河源 → 罢黜伪元），与西南链 slot 1/2 同时在列；
> slot 3/4/5 因通用任务对 MNG 关闭而空。见 `ENGINE-FACTS.md`「任务树结构」。
> 仍余一条未验：**跨文件**同 slot 是否被接受——本线不需要（两个 series 同文件），暂不追。

**文件级隔离已做**（2026-11-14）：
`src/missions/missions/zz_lixue_missions_sw.txt` 装着西南链两条 series（303 行），
`DOM_Chinese_Missions.txt` 回到纯原版 7500 行。两条任务线从此各改各的文件。

> 注意：`required_missions` 可以在同一 series 内跨 slot 引用（`lixue_duhelibei` 在 slot 1
> 依赖 slot 2 的 `lixue_siwailuchuan`），但**跨文件**引用未经实测。所以一条链的所有
> series 要放在同一个文件里，别把同一条链拆成两个文件。

#### 3.4.1 同一个 slot 的两支怎么写（土木 × 瓦剌，2026-11-15 定）

分支任务不是「两条线」，是**一个 slot 的两种实现**，靠判别标签互斥：
`slot6 = col1(瓦剌) | col1b(土木)`，标签 = `lixue_oir_tumu_fired`。
所以它俩能一起写，但**只有一个写者能管 slot 声明和标签的写入**。

| 做法 | 怎么分 | 代价 | 什么时候用 |
|---|---|---|---|
| **T1 单写者合入** | 土木支只写事件／修正／loc，另交一张**节点规格表**（节点名／前置／条件／奖励／触发事件／loc 键），北线贴进 `col1b` | 面板那 40 行串行；土木支看不到自己节点在面板上的样子 | **跨文件**同 slot 未验前的保底方案（slot 6 本身已实测可渲染，见上） |
| **T2 各写各的文件** | 土木支新建 `zz_lixue_missions_tumu.txt`，写 `slot = 6` + `potential = { has_country_flag = lixue_oir_tumu_fired }` | 依赖「跨文件同 slot 被引擎接受」，未实测 | 判定通过后 |

**T2 的先例**（实测，不是推断）：本仓库已有跨文件同 slot——`Chinese_Missions.txt:2` 与
`DOM_Chinese_Missions.txt:2` 都写 `slot = 1`，加载期无报错；同文件内同 slot 更普遍
（`DOM_Chinese_Missions.txt` 里 `slot = 1` 出现 6 次、`slot = 2` 出现 12 次）。

**30 秒判定（第一个 commit 就做，别等写完）**：把 `col1b` 原样搬到新文件 →
`python tools/build_module.py --all` → 进游戏看任务面板第 6 列是否还在、`error.log`
有没有 mission 相关报错。绿了往下写两节点；红了退回 T1，损失十分钟。

**T1／T2 都要守的两条**：

1. `lixue_oir_tumu_fired` 的**写方只有一个**（`zz_lixue_oir.txt:178`，北线）；土木支只读，
   开发期用控制台 `set_country_flag = lixue_oir_tumu_fired` 测自己那支。
2. 土木支开工先建三大件（`events`／`event_modifiers`／`_local`）并登记 `data/modules.json`
   与 `docs/EVENTS-INDEX.txt`，否则 `build_module --check` 与 `check_canon` 的 C7 会拦。

### 3.5 跨线符号契约（2026-11-15 定）

文件不重叠只解决第一层。真正会让奖励**静默消失**的是第二层——**符号**：flag、变量、修正键、
`scripted_effect` 名、属国类型。引擎遇到不存在的修正名不报错，只是那一条没效果
（`PROGRESS.md` §3.2 #2 已记两个实例），所以只能靠契约 + 对账，靠不了日志。

三层耦合，处置各不相同：

| 层 | 例子 | 能并行吗 | 手段 |
|---|---|---|---|
| 文件 | `src/court/events/zz_lixue_oir.txt` | 能 | worktree + §3.1 表 |
| 引擎资源 | mission slot、事件 id 序列 | **不能** | §3.4 排号 + §3.4.1 |
| 符号 | `lixue_yishi`、`harmonized_catholic`、`lixue_oir_qianjin` | 能，但**定义方唯一** | 本节 |

#### 3.5.1 两类需求，判据一句

**判据：这个键的「定义」在谁的文件里。** 在自己文件里 → 自己写；在别人文件里 → 走需求单。

| | 甲类：自用（约九成） | 乙类：要动别人的系统 |
|---|---|---|
| 典型 | 任务给「+10% 人力恢复」 | 任务要「民心 +5」「融合年数 −5」「意识形态推到某档」 |
| 做法 | 在自己线的 `event_modifiers` 里定义 `lixue_oir_*`，自己 `add_country_modifier` | 填需求单 → 定义方落键 → 自己只写引用 |
| 要谁批 | 不需要 | 定义方回执键名 |
| 现状 | 北线 10 个修正全这么写（`zz_lixue_oir.txt`） | 目前 0 个（任务线对宗教符号引用实测 = 0） |

#### 3.5.2 需求单（六行，贴在本节下方即可）

```text
需方：<线>｜节点：<任务 id 或事件 id>
要什么：<效果，不写键名>
触发：<何时生效>
期限：<合并前 / 可延后>
键名：由定义方定（需方不自起名——两边各起一个就等于没合同）
回执：<定义方填：已落 lixue_iface_xxx>
```

**键名由定义方定**是硬规则。需方自己起名、定义方另起一名，等于两份合同，
静默失效就是这么来的。

> **收件箱**：单据填在 `docs/IFACE-REQUESTS.md`（2026-11-15 建）。本文只留规则与模板，
> 实际单据往那个文件追加。典型分界：任务给的天命／朝贡点数属甲类（北线自己的
> `event_modifiers`）；**「升级后诗经的数值」属乙类**——`lixue_jing_shi_up` 定义在
> `religion/personal_deities/zz_lixue_jing.txt`，归宗教层，北线只负责「升诗」这个动作。

#### 3.5.3 冻结面：改它必须三步签字

宗教线对外的**公共接口面**（2026-11-15 实测）：变量 5 个（`lixue_yishi`／`lixue_qiancheng`／
`lixue_rigidity`／`lixue_gewu_count`／`lixue_fuse_left`）、`lixue_*` 修正 18 个、
`scripted_effects` 13 个、`lixue_*` flag 约 80 个、属国类型定义。

改这张表里的名字走 **expand–contract 三步**，不许一步改名：

1. **加**新键（旧键不动），两条线都还能跑；
2. **迁**引用（谁引用谁改，改完各跑一遍 §5 的六条命令）；
3. **删**旧键（全库 `grep` 0 引用才删）。

任何一步停下，仓库都是可运行的。**直接改名 = 另一条线静默失效**，而日志不会说话。
（对账脚本已落地：`tools/check_iface.py`，交付前第 7 条命令，审阅清单 A9 用它；它只判「块定义被删仍被引用」与「同名键两处定义」，变量／flag／loc 键仍要看 diff。）

#### 3.5.4 串行点清单：只有这五处

| # | 串行点 | 谁独占 |
|---|---|---|
| 1 | 同一 slot 的 series 声明 | slot 归属线（slot 6 = 北线） |
| 2 | 判别标签的**写方**（`lixue_oir_tumu_fired`，`zz_lixue_oir.txt:178`） | 北线；土木支只读 |
| 3 | 乙类键的定义 | 定义方（宗教线） |
| 4 | `scripted_effects/zz_lixue_effects.txt` | `AGENTS.md` §16.2：一次一条线 |
| 5 | 游戏实测窗口 | 主目录（`.mod` 只指一个目录，§8.2-1） |

### 3.6 M1 分工：10 包 / 3 波 / 5 工作树（2026-11-20b）

> 依据：`ref/mission-forge/mng-draft-2026-11-20b/`（100 节点 / 103 边）。
> 已实现 11（北线 7 ＋ 西南 4），**待写 89**。
> 切法：按**前置闭包**切块，不按节点切、不按 Forge 的 `col` 切。

**为什么是「块状」**：89 个待写节点里，包内节点的 `requires` 都在包内；
包与包之间只有 **2 条边**——

| 切边 | 谁等谁 |
|---|---|
| 南洋前哨（P6 海外）← 疏通珠江（P1 河漕） | P6 等 P1 |
| 重塑道统（P9 礼制）← 本朝做注（P3 理学） | P9 等 P3 |

其余全是包内边，或指向已实现的北线／西南。所以切成 10 块后，只有这两处必须排先后，
其余可以同时开工。

#### 3.6.1 10 个包

| 包 | 待写 | 内容 |
|---|---|---|
| **P1 河漕＋养老** | 15 | 两都悬滞→南北治河→恢复北方；治理长江→洞庭→江南转业→重申废奴；复兴淮河→严查漂没→**再起海运**；恢复川蜀；疏通珠江；养老 3 |
| **P2 北疆＋西陲＋河套** | 10 | 申明旧敕／元统之论／前宋之亡／元之儒臣／远征金帐／七世之仇＋三大法王／再起茶马／雪耻渭桥＋**河套复汉** |
| **P3 理学** | 10 | 理在何方→{心外无物／尽去佛老／格物致知}→{四书／五经}→本朝做注→{缓易其俗／礼辖宗教／德化四方} |
| **P4 军制** | 5 | 清查卫所→卫募结合→营哨→{车营／空心敌台} |
| **P5 内政＋宗室** | 10 | 内阁辅政→{票拟相权／督抚三司／章奏考满／钳制宦官}→君子不党→平衡朝野；亲亲之忧→嘉靖定额→海外封建 |
| **P6 海外** | 10 | 改革海禁→静海归家→再下西洋；南洋前哨；册封暹罗→再访马六甲→永固中南；保护侨民；安抚澜沧 |
| **P7 财赋** | 8 | 折银代物→一条鞭法→{广开银源／重铸铜钱／立信宝钞}→三币并行；清丈田亩→整肃投献 |
| **P8 科举** | 4 | 推广义学→复兴社学→书院讲学→文教之盛 |
| **P9 礼制＋国本** | 9 | 天命靡常→{武王非圣／殿兴继统}→重塑道统；大礼议→荀子之祀；祭如在；嫡长房之制→国本不易 |
| **P10 东北＋日本** | 8 | 保卫辽东→分而治之→奴儿干都司→朝日鲜明→整饬倭寇→摧毁神风→伪号僭越；保护琉球 |

合计 89。P1 最大（15），进度卡住时可拆「河工 12 ＋ 养老 3」，
但必须同一写手连写，不拆给两个人。

#### 3.6.2 3 波

| 波 | 同时开工 | 节点 | 前提 |
|---|---|---|---|
| 1 | P1、P2、P3、P4 | 40 | 契约表冻结、4 个工作树建好 |
| 2 | P6、P9、P5（P1 写手转助收口） | 29 | P1、P3 已合进 main |
| 3 | P7、P10、P8 | 20 | 无跨波依赖 |

4 个写手、5 个工作树（`main` ＋ `ml-a/b/c/d`），工包 10 个；2026-11-28 起 `ml-b` 已删，现为 `main` ＋ `ml-a/c/d`。写手与包的对应：

| 工作树 | 波 1 | 波 2 | 波 3 |
|---|---|---|---|
| `ming-lixue`（main） | 收口 | 收口 | 收口 |
| `../ml-a` | P1 河漕 15 | 助合并／实测 | P7 财赋 8 |
| `../ml-b`（2026-11-28 已删） | P2 北疆 10（已并入 main） | P6 海外 10 | P10 东北 8 |
| `../ml-c` | P3 理学 10 | P9 礼制 9 | P8 科举 4 |
| `../ml-d` | P4 军制 5 | P5 内政 10 | — |

> 2026-11-28：P2 北疆已收口，`ml-b` 与 `feat/p2-north` 已删除（无独有提交，脏改是 11-20 被注销的旧尝试）；本节保留为 11-20 分工记录。需要重开北疆时从 main 重建。

#### 3.6.3 为什么是 4 个写手、5 个工作树

- **不是按包数开人**：10 个包不等于 10 个并发。一个人在同时段只看一份 diff；
  4 包／波已有约 7,000 行，5 包就逼近 9,000 行，评审会先崩。
- **工作树是「检出」，不是「任务」**：4 个写手最多同时用 4 个；第 2、3 波在同一棵树上
  `git checkout -B feat/<包> main` 换分支即可。建 10 棵树要 10 份 `mod/` 产物，
  只有一份 `.mod` 指向 main，其余都是空转。
- **收口必须独立**：main 负责合并、进游戏实测、改台账；它一写业务代码，
  就没有人守闸门了。

**2026-11-23 流程变更（用户定，覆盖上表「文件不重叠」的具体形态）**：
拓扑骨架已由主程序画进共享模块 `zz_lixue_missions_forge.txt`，写手不再各建任务文件；
每个写手在共享模块里**只改自己负责的节点块**，且只填三样：① icon ② title/desc（写进共享 loc 明文源）③ trigger/effect。
`series/slot/position/required_missions/节点 id/branch potential/节点归属` 由主程序维护，写手不改。
硬约束从「文件不重叠」细化为「**节点块不重叠**」——同一节点两个写手不能同时填。
跨区问题（动地图、政府改革、宗教文件）由主程序处理，写手只汇报不自己改。
工具：`tools/_forge_fill.py` 可从参考包重建模块（含错位修正与描述迁移）。

#### 3.6.4 每波的门

1. **骨架 commit**：每包第一个提交只放 series ＋ slot ＋ 1 个节点 ＋ loc ＋
   `data/modules.json` 登记；收口 build 后进游戏，确认列出现、节点可点、`error.log` 无 `lixue`。
2. **写满**：其余节点按契约表写，事件号段先在 `EVENTS-INDEX.txt` 占号。
3. **交付**：7 条命令全 0 ＋ TRACE 的 `文件:行`；收口按 P1→P2→P3→P4→P6→P9→P5→P7→P10→P8 合并。
4. **实测**：每合两包进一次游戏；`.mod` 只指 main，实测窗口串行（§8.3-3）。

建树命令：

```bash
git worktree add ../ml-a -b feat/p1-canal main
cd ../ml-a && python tools/build_module.py --all && python tools/build_loc.py
```

---

## 4 台账规则（并行的真正瓶颈在这）

代码天然分离，文档是单点。两条线同时往 `DECISIONS.md` 追加，编号一定撞。规矩：

1. **开线先占号**：开工第一个动作是在 `DECISIONS.md` 末尾追加一条空条目：
   `## D-00NN（占位，<线名>，<日期>）` + 一行「待填」。另一条线看到占位就取下一个号。
2. **只追加不重排**：不许为了「好看」去移动、合并别人的条目。
3. **表头数字归收口方**：`EVENTS-INDEX.txt` 的「37 事件 / 8 决议」这类总数，只在合线时由收口方按实际数字改一次，不许两条线各改一次。
4. **`AUTHORITY` 只记原话**：AI 的推定不进正表（进 `ADJUDICATION.md`）。

---

## 5 瓦剌线开工任务书（可直接复制给另一个会话）

> **过时注（11-24）**：本节是旧「单独瓦剌线」的历史任务书，保留作记录。现行口径是西南＋瓦剌合成**北疆线**（`ml-oir`/`feat/oir`）；旧独立瓦剌线已废除，不要再按本节新开一条线。文件前缀 `oir`、`lixue_oir.*` 命名空间、工作树 `ml-oir` 沿用不变。

```text
【任务】征伐瓦剌（北线）开发
【仓库】haotiangod/ming-lixue
【开工位置】先建独立工作树（不要在 main 工作树里写）：
    git worktree add ../ml-oir -b feat/oir
    然后 cd ../ml-oir 开工；收工合并后再 git worktree remove ../ml-oir
    注意：游戏 .mod 一次只指向一个目录，实测需与另一条线约窗口（§8.3-3）
【只许改这些文件】
  - src/court/events/zz_lixue_oir.txt
  - src/court/common/event_modifiers/zz_lixue_oir.txt
  - _local/zz_lixue_oir_l_english.yml（+ 对应 mod/localisation 产物）
  - docs/spec-oir.md（新建，设计稿）
【不许改】
  - src/religion/**（宗教层归另一条线）
  - src/missions/missions/DOM_Chinese_Missions.txt（任务树排队，见 PARALLEL-WORK §3.3）
  - docs/DECISIONS.md 既有条目（只能末尾追加，编号先占位）
  - docs/AUTHORITY.md 正表（推定进 ADJUDICATION.md）
  - data/modules.json 既有条目
【必须遵守】
  - 新事件一律用 lixue_oir.* 命名空间，起始 id 接着现有的排（现值 lixue_oir.1）
  - 新 loc 一律写 zz_lixue_oir_l_english.yml，不许写回 zz_lixue_schools
  - 引用数值前先查 DECISIONS 是否已定；未定就写进 ADJUDICATION 待判，不许自己拍
【交付前必跑】命令列表见 `../AGENTS.md` §7.1（七条，唯一全文，此处不复述）。
  其中 `build_loc.py --check` 是产物同步检查：退出码非 0 说明你没编码。
  全部退出码都是 0 才算绿（不是「看起来没报错」）。
```

**为什么瓦剌线现在就能开**（过时注：11-24 起这条已并入北疆线，此理由仅记历史）：它需要的三样东西都齐了——
事件骨架（`lixue_oir.1` 已有）、独立命名空间、独立 loc 文件（本轮拆出）。
它不依赖任何「待你审判」的条目，也不碰宗教层。

**唯一要排队的**：如果它要在任务树里加「北伐瓦剌」任务，那一步要等 `DOM_Chinese_Missions.txt` 空出来
（现在西南链刚落地、还没进游戏验过，别两条线同时动它）。

---

## 6 loc 按线拆分（2026-11-15 已完成）

原来 `_local/zz_lixue_schools_l_english.yml` 一个文件装 **280 个键、5 个命名空间**，
两条线同时加字必然冲突。现按命名空间拆成 5 个源，键集合与拆分前**逐键一致**（无增无减，已校验）：

| 源文件 | 键数 | 内容 |
|---|---|---|
| `_local/zz_lixue_religion_l_english.yml` | 177 | 宗教层（三派／华夷／合流／灾难／术语页） |
| `_local/zz_lixue_schools_l_english.yml` | 42 | 六经（所尊之经、升级档、工具提示）——**保留原名**：六经即「学派」，文件名已经对得上 |
| `_local/zz_lixue_sw_l_english.yml` | 38 | 西南线（四讨／石烂江枯／安抚缅甸／三宣六慰、属国类型、缅甸文化名） |
| `_local/zz_lixue_test_l_english.yml` | 20 | 测试事件（交付前连同事件一起删） |
| `_local/zz_lixue_heir_l_english.yml` | 3 | 皇嗣 |

拆法：按命名空间整块切出 → 新文件写 `l_english:` + 三行头（出处／命名空间／编码）→
`python tools/build_loc.py` 重编码 → `--check` 确认同步 → `lint` 查重复键。
**新线一律新建自己的 `zz_lixue_<线>_l_english.yml`，不再往别人的文件里加键。**

**编码不再靠手跑**：2026-11-14 起用 `tools/build_loc.py`，它按文件名前缀把
`_local/zz_*.yml` 送到 `mod/localisation/`、`_local/zzzz_*.yml` 送到 `mod/localisation/replace/`，
一条命令编全部；`--check` 只比对不写，`--verify` 做无损自检。名字不以 `zz_`/`zzzz_` 开头的会直接报错，
防止随手起名导致产物落错目录。

---

## 7 出冲突怎么办

1. **先看是谁的文件**：按 §3 表判断归属，归属方改，非归属方退让。
2. **台账冲突**：保留双方条目，按编号排序，不许删任何一方。
3. **产物冲突**（`mod/**`）：产物是 gitignore 的，冲突就 `build_module.py --all` 重生成，不要手工合。
4. **不要用「我这边已经改好了」当理由**覆盖对方——仓库是唯一真相，没有「我这边」。

---

## 8 2026-11-15 实测复盘：分支隔离没落地，代价与修法

> 本节由宗教线（D-0050～D-0052 那一轮）与瓦剌线（11-24 起并入北疆线，旧称保留）并行时实测得出。§5 任务书里写了
> 「分支 feat/oir」，但两条线**实际都提交在 main**，下面是这次没执行带来的真实代价。

### 8.1 本轮实际状态（证据，可直接复跑）

| 偏差 | 证据 | 后果 |
|---|---|---|
| 分支隔离没执行 | `git branch -a` 只有 `main`；提交在 main 上交替：`730d5e7`(宗教) → `20e2acd`(OIR) → `058bcf6`(宗教) → `35a7ade`(OIR) | 两条线的历史缠在一起，没有「每条线一个可回滚点」 |
| 同一工作树，未提交改动混在一起 | 宗教线收口时 `git status` 有 6 个未提交文件：5 个属 OIR 线（oir loc×2、EVENTS-INDEX、HANDOVER、UNVERIFIED）、1 个属宗教线 | 每次 `check_scope` 都报「未授权改动」，要靠文件名/mtime 人工分辨归属；误用 `git add -A` 就会把对方文件卷进自己的提交 |
| 共享台账按行不可分离 | `git add <文件>` 只能整文件暂存。若对方正在改 `AI-ERRORS.md` 而本线同时追加，一次 add 会连带提交对方未完成的段落 | 本轮侥幸：对方 P33 已先提交，本线 P34 的 diff 才是干净的（31 行） |
| push 连带对方提交 | `058bcf6..730d5e7` 推送时把 `20e2acd`（OIR 三节点+三事件）一并带上 | 未经本线审阅/实测的提交直接进远端 |
| 实测归因不清 | `.mod` 指向主目录，游戏加载的是**两条线的合并态** | 测出问题时分不清是哪条线的改动 |

### 8.2 修法：每线一个 worktree（本项目适配）

```bash
# 主目录留当前线；给另一条线开独立工作树 + 分支（路径平级，不要放进仓库内）
cd /c/Users/MI/Desktop/eu4mod本地/ming-lixue
git worktree add ../ml-oir -b feat/oir

# 另一条线的会话从新目录开工，开工先自报身份：
cd ../ml-oir && pwd && git branch --show-current && git status --short
```

**2026-11-15 19:55 起已实际启用**（此前只建了目录、两条线仍在 main 上交替提交）：

| 位置 | 归属 | 不许出现 |
|---|---|---|
| `ming-lixue`（`main`） | 宗教线、工程、台账、审阅 | 北线的 `zz_lixue_*oir*` 未提交改动 |
| `../ml-oir`（`feat/oir`） | 北线：`missions/zz_lixue_missions_oir.txt`、`court/events/zz_lixue_oir.txt`、`court/common/event_modifiers/zz_lixue_oir.txt`、`_local/zz_lixue_oir_l_english.yml` | 宗教层与工程文件 |

搬法（两目录同属一个 `.git`，stash 可跨 worktree）：

```bash
cd ming-lixue && git stash push -u -m "<线>: <一句话>"
git -C ../ml-oir merge --ff-only main     # 两边基线必须同一提交，否则 pop 会冲突
git -C ../ml-oir stash pop
```

**三条本项目特有的注意点**（通用指南里没有，因为它们是 web 项目）：

1. **游戏只能加载一个 worktree**：`.mod` 的 `path=` 指向哪个目录，游戏就读哪个。
   所以**实测永远串行**，且要在 `HANDOVER` 里写明「当前实测的是 <目录>/<分支>」。
2. **产物要在每个 worktree 各自生成**：`mod/` 是构建产物，新 worktree 里没有。
   开工第一条命令就是 `python tools/build_module.py --all && python tools/build_loc.py`，否则游戏里缺文件。

   **2026-11-15 首次建 `../ml-oir` 实测的三条现状**（照抄即可，别当成故障）：

   | 现象 | 原因 | 处置 |
   |---|---|---|
   | `lint.py` 只报 **39** 个 txt（主目录报 264） | 主目录 264 里 **219 个是 `mod/history/provinces/`**（`rebuild_han.py` 现算，`mod/history/` 被 gitignore），另有若干模块产物。新 worktree 只有 39 个模块产物 | 正常。新目录的 39 = `src/` 的 39 个源，覆盖率不缺本项目的代码；要完整 264 需先跑 `rebuild_han.py`（见下条） |
   | `rebuild_han.py` 报 `ModuleNotFoundError: numpy` | 环境缺依赖（两目录 python 3.13.14 均无）。**2026-11-15 03:35 已解决**：按仓库 `requirements.txt` 装齐五个包（numpy 2.5.4 / pillow 13.0.0 / scipy 1.18.1 / pyshp 3.1.8 / pyproj 3.8.0），主目录与 `ml-oir` 的 `--dry-run` 均通过（212 单元 / dev 2415，与 `PROGRESS` 记录一致） | 已可重建。装的时候**必须指定官方源**：`python -m pip install --index-url https://pypi.org/simple -r requirements.txt`。本机 pip 全局配置指向清华镜像，走代理时只报 `Could not find a version that satisfies the requirement numpy (from versions: none)`（实测两个源 urllib 都返回 200，即网络正常、是镜像解析问题），换官方源立刻装上 |
   | `_local/chgis/`（7.9 MB，CHGIS 1820 府界）不存在 | 被 gitignore，不随 checkout 过来 | 已手工从主目录 `cp -r ../ming-lixue/_local/chgis ./_local/`；将来重建 worktree 同样要拷这一份 |

   结论：**依赖装齐后，新 worktree 可以做地图重建与完整 lint**（跑一次 `rebuild_han.py` 全量即补上 `mod/history/` 219 个文件，lint 从 39 变 264）。
   但**实测仍回主目录**——`.mod` 一次只能指一个目录，与 §8.3-3 的实测窗口约定一致。
3. **合并前跑 `../AGENTS.md` §7.1 七条 + 冲突处理**：台账类冲突（DECISIONS/AI-ERRORS/EVENTS-INDEX）保留双方条目按编号排序；
   `mod/**` 产物冲突一律重生成，不许手工合。

### 8.3 四条新增纪律

0. **审阅后可自行 commit，push 仍要逐次指令**（`[用户 2026-11-17]` 拍板，见 `../AGENTS.md` §8.5）：
   独立审阅 PASS 后，各 AI 在自己的分支／工作树自行提交；推送不在授权内，每次单独要指令。
1. **push 前看历史**：`git log --oneline origin/main..HEAD` —— 有别人的提交就要先问一句再推。
2. **编号占位扩展到所有带编号台账**：§4 只规定了 `DECISIONS` 占号，实际 `AI-ERRORS`（P 号）也会撞。
   凡 `D-` / `P-` 编号，开工先在末尾占一行。
3. **实测窗口**：谁要进游戏测，先在 `HANDOVER` 写明；其余线在这期间只改代码、不要求测、不往 main 合。
   这样 main 永远只有一个「待测态」，出问题能归因。
4. **worktree 清理**：合并后 `git worktree remove ../ml-oir` + `git worktree prune`；
   有未提交改动时**先看 status 再决定**，不许 `--force`。

### 8.4 外部共识（2026-11 检索，仅供参考，非本项目依据）

多个来源在「多 agent 并行」上给出同一组结论，与本项目实测吻合：

- **瓶颈会从「生成」转到「评审与合并」**：1 个 agent 是看进度条，4 个就是当审阅者；
  单账号/单人时，审核与决策能力才是真上限（这与「个人极限」的体感一致）。
- **3–5 个并发是甜点**，再往上协调成本超过收益。
- **worktree 只隔离文件与分支**，不隔离端口/数据库/凭证/外部副作用；依赖目录也要各自装。
- **共享契约（schema/接口）未定时不要 fork**——先定契约再分线。
- 主流工具已原生支持（如 Claude Code 的 `--worktree`、`.claude/worktrees/` 加 `.gitignore`、
  `.worktreeinclude` 携带被 gitignore 的环境文件）。
  来源：`agent.space/blog/git-worktrees-parallel-coding-agents`、
  `continuumcode.ai/guides/parallel-claude-code-sessions`、
  `noqta.tn/en/blog/git-worktrees-parallel-ai-coding-agents-guide-2026`。

---

## 9 一句话总结

并行不是技术问题，是**边界问题**：
> **代码按模块分，loc 按线分，台账只追加，任务树排队。**
> **符号归定义方，改键走三步（加—迁—删）。**

做到这五条，你随时可以在我审阅的同时开另一个会话写瓦剌；做不到，多开几个也只是互相覆盖。

> 2026-11-15 补：这四条之外还差一条执行——**每线一个 worktree + 分支**。
> 2026-11-15 再补：第五条是**符号**（§3.5）——文件和 slot 都分干净了，仍会因为
> 一个改名的修正键让别人的任务奖励静默归零。

## 10 提交与合并纪律（2026-11-24 定）

> 出处：`[用户 2026-11-24 17:41]`「我觉得写手自己提交是对的」「用 C（写手改动搬回各自树）」
> 「规则/工具改动允许了，新契约也允许了」「开始实行新流程」。
> 起因：11-24 当天北线 oir/forge、东北线 NUR/都司的改动都落在主树 main 工作区，
> 与 §8 复盘的情形重演——主程序只能靠文件名/mtime 人工分辨归属，无法代提交。

### 10.1 三条硬纪律（用户定）

1. **改动归位**：谁写的业务代码，就在谁的 worktree 提交。主树 main 只做收口五件
   （冻契约 / 验骨架 / 合并 / 实测 / 台账，`AI-PROMPTS.md §3`），**不写、不代提交业务代码**。
2. **主树零残留**：每次合并收口后 `git status --short` 必须干净。发现写手改动误落主树，
   按方案 C 搬回其 worktree（patch 或 ff 后拷文件），**不代提交**。
   **例外（11-24 事故）**：`build_module`/`build.sh` 生成的 `mod/` 产物是游戏运行必需，
   留在主树，由 `.gitignore` 忽略以保持 status 干净；**绝不为追求 status 干净而删产物**
   （11-24 误删 `mod/decisions` 等 4 目录导致开局决议面板全空，见 TRACE 11-24）。
   "零残留"指 git 跟踪文件的未提交改动，不包括 gitignored 产物。
3. **搬移不改写**：搬移只挪动已有改动到正确的树和文件（含把 loc 段放回本线文件），
   不改业务逻辑、不改数值。跨线共享文件（modules.json / EVENTS-INDEX / 台账）按行拆，
   不整文件搬。

### 10.2 提交前双闸（用户定的闸门，机械执行）

- **写手树**：七条命令全 0（权威版 `AGENTS.md §7.1`）＋ `check_scope --check --allow <本包文件>`，
  留痕写本树 `docs/TRACE/<日期>.md`，然后在本线分支 commit。
- **主树合并前**：先 `git merge --ff-only main` 对齐基线（写手树落后时），
  再跑七条 + check_scope 全仓对账全绿，才 `git merge --no-ff <线分支>`。
- 未对齐基线（写手树有独立提交且不能 ff）时，用 `git apply` 搬 patch，
  不整文件覆盖，避免把 main 的新内容混进写手分支。

### 10.3 合并方式：不用 PR，主程序本地合并（用户 2026-11-24 17:55 定）

`[用户 2026-11-24 17:55]`「那就不启用pr」。**唯一通道**：写手在自己分支提交并推 origin →
主程序本地 `git merge --no-ff <线分支>` → 验证后推 main。证据链在 commit message + TRACE。
不启用 GitHub PR。理由：`[AI 建议]` 仓库 CI 无游戏环境（lint 依赖 EU4_DIR），
PR 上的自动检查替代不了本地七条；网页审阅记录由 TRACE + commit message 承担。

本次 11-24 已执行：ml-oir `d31a24a`、ml-e `a03f0c5` 由主程序搬移并在写手树提交，
两分支已推 origin，尚未合并回 main（待各线验列通过后合并）。

### 10.4 工作树基线漂移（已知问题，待处理）

`[AI 建议]` 截至 11-24，写手树基线不齐：ml-a/b/c/d 多停在 `72ba956`，ml-e/ml-oir
落后 main 后又各自提交。每次合并前必须 `git merge --ff-only main`；不能 ff 的先查
`git rev-list --left-right --count main...HEAD`，按 §10.2 处理。`PARALLEL-WORK.md §8.3`
的「每线一个 worktree」已落地，但「基线对齐」这步此前缺失，本轮补上。

### 10.5 台账归属（用户 2026-11-24 17:59 批准）

`[用户 2026-11-24 17:59]`「Q2 批准」，即：
1. **写手在自己树的 `docs/TRACE/<日期>.md` 写本线留痕**（ml-oir/ml-e 已如此），
   不集中在主程序写。主程序不代写手记台账。
2. **主程序兼写手任务时**（如建立国家、地图改造这类落在主树的活），记在**主树 TRACE**，
   因为改动本身落主树。
3. 每棵树都有自己的 TRACE 目录（ml-a/b/c/d 有 11-16～11-20，ml-oir/e 有到 11-24；
   ml-tumu 无——该线已不在排期，按用户 17:59「ml-tumu 现在不在排期里了，不推」不再补。
   2026-11-28 用户补充：土木只**静默留档**——不删工作树/分支、不读不 grep，等用户说启用再恢复（`AGENTS.md` §17）。
