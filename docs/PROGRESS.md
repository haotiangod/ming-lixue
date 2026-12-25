# 当前进展

> 每次会话结束更新这一页。它是**唯一的「现状」文件**：进展、卡点、下一步、文档地图、排期都在这。
> 历史细节看 `DECISIONS.md`、`AI-ERRORS.md` 和 git log；不要再往这里堆。

**最后更新**　2026-12-25（D-0082）：「南北治河」两处 `NOR = { … }` 改为 `NOT = { OR = { … } }`（`NOR` 是挪威国家作用域），修复任务奖励不调用、事件自身 trigger 也拦住 `lixue_zhihe.2` 的问题；全仓仅此两处逻辑 `NOR`。静态检查通过；未实跑；提交推送 `origin/local/schools-018` 并同步上传工坊 0.1.8（D-0082 补充）。此前 2026-12-25（D-0081）：教士（士人）阶层移除原版「神职大臣」（对儒教给 `yearly_harmony`）特权，新增「加强典籍」（每月民心 +1）与「调和矛盾」（每月民心 −1）两项特权；效果由 `lixue.62` 月度结算调用 `lixue_privilege_qiancheng` 实现。静态构建/本地化/lint/canon/实体/接口/Forge/范围对账通过；未实跑；提交推送 `origin/local/schools-018` 并同步上传工坊 0.1.8。此前 2026-12-24（D-0080）：本朝德运「定本朝服色」金德改白（`{235 235 225}`、文案「尚金德，色用白」），删去 `lixue_dynasty_color.2.white`「尚素德，色用白」，六色缩为五色（金白/土黄/黑/红/绿）。静态构建/本地化/lint/canon/实体/接口/Forge/范围对账通过；未实跑；未提交未推送。此前 2026-12-23（D-0079）：按用户「改天命要能读我们的任务一条鞭法，覆盖掉它」，整份覆盖原版 `common/imperial_reforms/01_china.txt` 到 `src/state/common/imperial_reforms/01_china.txt`（`data/modules.json:77`、`.gitignore:44`），在 `codify_single_whip_law_decision` 的 trigger OR 内第 102 行加 `mission_completed = forge_task_byff9c`，保留原版 `mng_single_whip_law`、经济理念组与 `reform_level = 7`；同文件海禁两处原版任务引用未动。静态构建/本地化/lint/canon/实体/接口/Forge/范围对账通过；未实跑。提交并推送 `origin/local/schools-018`，同步并上传工坊 0.1.8 包。此前 2026-12-23（D-0078）：第六层「合议团体」（`deliberative_assembly`，议会制度所在层）新增改革 `lixue_tingtui_reform`「廷推法」——启用议会（DLC 守卫 Common Sense/Domination）、`all_estate_influence_modifier +10%`、`all_estate_loyalty_equilibrium +10%`、置 `mng_enable_3_grand_coordinators_offices_flag` 解锁直属州原版三司（布政司/按察司/都司，卸下清除）；本地化新增廷推法与描述。水德『定本朝服色』颜色由蓝 `{60 100 180}` 改黑 `{0 0 0}`，文案改『色用黑』。只读查证：原版天命改革 `codify_single_whip_law_decision` 只认原版任务 `mng_single_whip_law`/经济理念/7 项改革，当前读不到 `forge_task_byff9c`；模组未覆盖 `common/imperial_reforms`。静态构建/本地化/lint/canon/实体/接口/Forge/范围对账通过；未实跑，未提交未推送。此前 2026-12-23（D-0077）：「洞庭粮仓」（`forge_task_qv94xj`）筛选范围由 `changsha_area`＋`hengyong_area` 扩大为再含 `wuchang_area`（武昌府、汉阳府、黄州府、承天府、德安府、武昌卫）与 `jingzhou_area`（荆州府、夷陵州、襄阳府、郧阳府）；四处条件同改，完成门槛仍为 5 省有生产建筑且基础生产 ≥5；任务描述与奖励提示扩写为「长沙、衡永、武昌、荆州」。静态构建/本地化/lint/canon/实体/接口/Forge/范围对账通过；未实跑；未提交未推送。此前 2026-12-23（D-0076）：天朝称谓统一：新增 `src/state/common/government_names/00_a_lixue_government_names.txt`（trigger `has_reform = celestial_empire`，文件名 `00_a_` 先于原版 `00_government_names.txt`/`01_` 匹配），统治者男女均为「天子」、储君男女均为「太子」、配偶女「皇后」男「亲王」；本地化键加在 `_local/zz_lixue_reforms_l_english.yml:58-62`。「召唤幼猫」决议 `lixue_summon_youmao` 内固定生成配偶（`define_consort`）：猫猫一族女性、15 岁、三才 5/5/5，名「«【恋蝶】寻梦»」、dynasty «猫猫»，生成前若有旧配偶先 `remove_consort`。只读查证：`lixue_heir.3` trigger 不要求君主性别，但 `define_heir` 写 `male = yes`（固定男性继承人），未改。静态构建/本地化/lint/canon/实体/接口/Forge/范围对账通过；未实跑，未提交未推送。此前 2026-12-23（D-0075）：按截图修正「摧毁神风」前置为 `{ 整饬倭寇, 保护琉球 }`（原把朝日鲜明当倭寇线前置），朝日鲜明→整饬倭寇，再与保护琉球合流；琉球同列（slot 8）下一行（position 6）新增任务 `forge_task_penghu`「澎湖巡检司」（前置保护琉球；台湾三省已殖民 `is_empty = no` → 转国教 ROOT、文化转闽 chimin、基础税收/人力/生产各 +1）；保护琉球追加台湾三省奖励（未殖民 `create_colony = 500`；已殖民且属明三项各 +1；已殖民非明 `add_permanent_claim = ROOT`）。`check_forge.py` 新增用户授权覆盖白名单（其余按快照守卫，107 任务）。静态构建/本地化/lint/canon/接口/Forge/范围对账通过；未实跑，实机面板连线与 `create_colony` 表现待测；工坊包与本地测试目录已同步。此前 2026-12-23（D-0074）：修复「触发册封朝鲜后朝鲜不是附庸」「保护琉球完成后琉球不是附庸」：两处原来在对方已是明属国时调用 `change_subject_type`，缺 `has_dlc` 守卫被引擎拒绝（`error.log:281/285`，Context `lixue_northeast.3.a`）；现照西南线改为直接 `create_subject = { subject_type = lixue_vassal subject = KOR / RYU }`。`lixue_northeast.4` 删除 `override_country_name`，朝鲜不再改名，仍叫「朝鲜」。静态构建/本地化/lint/canon/接口/Forge/范围对账通过；未实跑，旧存档已触发事件不会重跑；工坊包与本地测试目录已同步。此前 2026-12-23（D-0073）：查最新存档 `明1481_01_26.eu4`，「朝日鲜明」（册封朝鲜 A2 路）完不成的脚本原因是「历史友邦」条件写了 `has_opinion_modifier = … historical_friend`（查好感修正），而模组只用 `add_historical_friend` 写入 `historical_friends` 名单，不生成该修正；三处已改判原版触发器 `historical_friend_with = ROOT`。同存档实测朝鲜对明好感 +200（cached_sum 186 + 联姻）、信任 100、历史友邦名单含明均满足，唯明 `meritocracy = 66.655` 未达 80 门槛（属正常条件，需提升天命）。静态构建/本地化/lint/canon/Forge/范围对账通过；未实跑；工坊包与本地测试目录已同步。此前 2026-12-23（D-0072）：嫡长诞辰（`lixue_heir.3`）trigger 删去 `NOT = { has_country_modifier = lixue_heir_chance_test }`，使测试决议的 `heir_chance +20.0` 可触发事件并按 ≥4.00 档折算 MTTH 24 月（未开测试 buff、heir_chance 0 时为 120 月）；「西讨不庭」选项提示补充遣使马穆鲁克、抗命获「大圣战」宣战理由与三地核心。只读查证：嫡长 MTTH 无 `num_of_royal_marriages` 代码，按 `heir_chance` 修正值 29 档映射。构建、本地化、lint、canon、Forge 与范围对账通过；未实跑；0.1.8 工坊包与本地测试目录已同步。此前 2026-12-23（D-0071）：修复「天下之大→西讨不庭」未触发马穆鲁克事件链（补 `MAM = { country_event = lixue_oir.15 }`，并把 `.15` 回书 `.16` 与选项二纳贡改到 `MNG` 作用域）；「元统之论」任务完成追加对金帐 GLH、大帐 GOL、喀山 KAZ、诺盖 NOG 的强迫朝贡 CB 各 600 月（50 年）；乌斯藏都司 UTD 与奴儿干都司 NUR 建国时转为不占外交关系的 `lixue_vassal` 而非朝贡；两都司的并入建国与逐国问去就删掉硬编码国家名单，改为按首都所在区域（tibet_region／manchuria_region）遍历 `every_country`；「朝日鲜明」的信任与历史友邦修正改判朝鲜（KOR）侧。继承人 MTTH 只查证未改动：工坊 0.1.8 版有 `lixue_heir.1`（MTTH 1 月）与 `lixue_heir.3`（基础 120 月、29 档修正），条件见 TRACE。构建、本地化、lint、canon、接口、实体、Forge 与范围对账通过；未实跑，事件链与附庸类型待实机确认；0.1.8 工坊包与本地测试目录已同步热修复。此前 2026-12-22（D-0070）：修复「严查漂没」等任务的行政顾问判定无法识别本模自建行政顾问（【首辅】张居正、海瑞、张璁）的问题：原版 `has_adm_advisor` 系列只列 7 种原版类型，新增 `src/court/common/scripted_triggers/zz_lixue_advisors.txt` 同名覆盖 `has_adm_advisor` / `_2` / `_3` / `_of_level`，保留原版 7 种并追加三种 `monarch_power = ADM` 顾问；完成「南北治河」（黄河，`forge_task_19xavyp`）与「治理长江」（长江，`forge_task_8hz7ev`）后，原版 `flavor_mng.46` / `flavor_mng.48` 泛滥主事件经 `mission_completed` 取反不再触发。静态构建与工程检查通过；未实跑，未提交、未推送；0.1.8 工坊包已重新打包并上传（条目 3855011197，Steam result=1，无需额外协议确认，发布校验 460 个文件，相对上一版仅新增 `common/scripted_triggers/zz_lixue_advisors.txt` 并修改 `events/flavorMNG.txt`）；本地测试目录已同步。 此前 2026-12-22（D-0069）记录：修复「南北治河」完成后未唤起「治河方略」事件，删除 `lixue_zhihe.2` 调用处的 `days = 0` 并改为即时触发；「申明旧敕」改为向科尔沁发送 `lixue_krc.1` 归附事件，唯一选项 100% 选择并以 `create_subject` 立刻转为不占外交关系的明附庸，任务奖励面板新增 `lixue_forge_tt_krc_vassal` 提示。静态构建与工程检查通过；未实跑，未提交、未推送；0.1.8 工坊包已重新打包并上传（条目 3855011197，Steam result=1，无需额外协议确认，发布校验 459 个文件），公开页缓存刷新待确认。此前 2026-12-21 记录：查明本地测试未更新的根因是启动器仍激活旧 `自己的Mod` 播放集，现已切回「大明理学 · 三学本地测试 0.1.8」并把本地版排首位。新增天朝第二至第五层、行政官僚、经济事务与合法性辩论政府改革，共九个改革块（D-0066）；合法性层为天命论／德性论／道统论三选一；「藩王优待」「内阁制度」按用户初版数值改写（D-0067）。新增天朝专属 buff「君才配天」：统治者行政、外交、军事各以 3 为基准，每高一点每年天命 +0.05、每低一点 −0.05（D-0067）。构建、本地化、lint、canon、接口、学校模型与 Forge 检查通过；实机界面、切换与天命年增长待测。九项改革说明键按原版约定改为 `*_reform_desc`，用户已在本地版实测文案正常；0.1.8 工坊包已重新打包并上传（条目 3855011197），缩略图同步为本地「理」字图；除按工坊要求保留名称、版本与 `remote_file_id` 的 `descriptor.mod` 外，两包 455 个共同文件哈希一致（工坊包另含 `LICENSE`）；改革切换、界面布局与天命年增长仍待实测。 随后（D-0068）按新指令完成：`lixue_prince_favor_reform` 与 `lixue_grand_secretariat_reform` 均设 `lock_level_when_selected = yes`，采用后禁止切换同级；「藩王优待」人力加成由 +15% 提至 +20%；「亲亲之忧」前置要求已采用藩王优待，「内阁辅政」前置要求已采用内阁制度；「罢黜伪元」的瓦剌、蒙古条件放宽为各自已亡或为明非朝贡属国。静态构建与工程检查通过（土木静默守卫按预期返回 exit 2）；改革锁定、任务前置显示与任务触发待实机确认。工坊包已重新打包并上传（0.1.8，条目 3855011197，Steam result=1，无需额外协议确认）；相对上一版工坊包仅 `common/government_reforms/zz_lixue_celestial.txt` 与 `missions/zz_lixue_missions_forge.txt` 两个文件哈希变化；上一版目录保留为 `publish\ming_lixue_0.1.8_workshop_before_round4_20261221`。

**2026-12-18**　本地测试版为淮河天险五段、京杭大运河自建七段各配一幅图。「理在何方」新增三帧灾难图标和爆发事件专图。原版运河四段继续使用游戏自带贴图。开局最低自治度对照见 [本轮核查](TRACE/2026-12-18.md)，本轮配图尚未发布到工坊。

**2026-12-17**　三学本地版已修正西南线提前发放宣称的问题。分支规则见 [D-0062](DECISIONS.md#d-0062-西南线的缅甸宣称)，测试见 [T9](TEST-01.md#t9-十列任务树)。

**版本与定位**　0.1.8 测试版。仅用于 1444.11.11 大明。以 0.1.8-local 为基础发布，工坊对照基线为 0.1.7。

**当前阶段**　M1 保留十列 106 个任务的名称、位置和前置关系，全部重写叙事。相对工坊有 67 项地图提示、27 项效果或说明、8 项图标键、1 项达成条件调整，分类有重叠。沿用现版朝堂、28 座开局堡垒及 37 处贸易中心。M2 先试三学会讲、取士定本和三年覆议。见 [D-0061](DECISIONS.md#d-0061-三学会讲与任务精修)、[史料](../ref/sources/ming-religion.md) 和 [核查记录](TRACE/2026-12-17.md)。

**验证边界**　独立本地播放集、439 个装包文件与生成目录逐一核对。三学模型覆盖 4,536 组选择及 98 组任务省份检查，另验 27 教与华夷阈值。三派同组改奉后游戏是否原样保留合流组、中心传习表现、贴图裁切、旧档补入口、存读档后覆议均列 [TEST-01](TEST-01.md) 等待实机。此前合流测试记录只适用于当时版本。

**大礼议与司礼监**：小宗入嗣后可逐次颁布中旨，贤能与天命代价各递增十点，稳定度代价由一点增至六点。第三和第四道可分别提前召议称号与祔庙。皇权超过二十且稳定度为正进入重塑朝堂的事件检定。皇权连续低于二十满十年则由士人胜利，结算六点稳定度，溢出每点换五十行政点。披红权由司礼监事件授予，「钳制宦官」决定撤回或允其继续。两种结局给永久修正，并认定继承礼法已定。大礼议开启后封闭「定继统之礼」决议路线。已结案可补领大礼议任务，颁过中旨仍可起用张璁。另有七条独立风味事件。见 [本轮留痕](TRACE/2026-12-12.md)。

**工程结构**：religion、missions、state、court 四个模块的手写源统一维护于 `src/<模块>/`。构建映射以 `data/modules.json` 为准，生成 `mod/` 的命令为 `python tools/build_module.py --all` 和 `python tools/build_loc.py`，静态同步用各自的 `--check` 验证。

**2026-11-30**：淮河天险 5 段（归德/徐州/凤阳/淮安/扬州，开局 3 级）+ 京杭大运河 11 段
（原版杭州/苏州/镇江/南京 + 自建北京/河间/济南/兖州/徐州/淮安/扬州，全部 3 级）；
黄河决堤/治河事件（1489 后、未完成「南北治河」，MTTH 3 月；南流毁淮河天险 5 段，北流毁北京—济南段 3 节点，
需「再起海运」或「还都南京」）。详见 `TRACE/2026-11-30.md`，设计裁定 D-0059。

**北线 2026-11-25**：`lixue_oir.20` 改两选项（愿为藩属＝朝贡好感>0、独立<50 或已是附庸，转 `lixue_vassal`；否则明宣战）；
`雪耻渭桥` 描述据《资治通鉴》卷二二三、《旧唐书·吐蕃传》改写为广德之耻。详见 `TRACE/2026-11-25.md`。

**2026-11-26 晚**：
- 合并东北线 `9e521a3`（朝日鲜明 A2 改「朝鲜对明好感」+ 8 条产物忽略补登），merge `a6712fd`。
- 「召唤幼猫」：名字改「【幼猫】梦蝶」（半角 `[` 是 loc 命令语法，故用全角）、`female = yes`、年龄 6；
  `src/court/decisions/zz_lixue_summon_cat.txt`。
- 「小宗入嗣」：撤 `add_legitimacy = -10`，改挂「中枢动荡」行政效率 −10%（`lixue_zhongshu_dongdang`）；
  选项内 `+10 正统 / +10 威望` 亦按用户 11-27「别的撤销」删除，只留 `lixue_daliyi_bucong` flag。
  见 `TRACE/2026-11-26.md`。
- 现行文档路径归位：`AI-PROMPTS.md` / `M1-CONTRACT.md` / `PARALLEL-WORK.md` 与仓库外 skill 的仓库路径
  统一改为 `C:/Users/MI/Desktop/eu4mod本地/ming-lixue`；`TRACE/` 历史留痕保留原样。

**2026-11-27**：
- 君主名/王朝汉化：EU4 的 `history/countries` 与 `define_ruler`/`define_heir` 的 `name`/`dynasty`
  **不走 localisation**（实测写 loc 键会原样显示键名）。改用 `«中文»` 标记，
  由 `tools/build_module.py` 调 `tools/eu4_bytes.py` 编成双字节补丁字节（同补充汉化包 1999055990）。
  已落：明 1444 在位君主（祁镇 / 朱）、「召唤幼猫」（【幼猫】梦蝶 / 猫猫）；其他国家未动。
- **姓前名后**：照搬「天朝日不落」（1728520255）的纯 mod 做法——`dynasty` 的编码字节前加 `0xBF`，
  `name` 只写名。天朝日不落与风云世纪两千年（2935149060）的 MNG history 均为此写法
  （`bf 10 31 67` = 朱），游戏内显示「朱元璋」；基础汉化包无此字节，显示「元璋 朱」。
  已落 `tools/eu4_bytes.py`：`dynasty = "«…»"` 自动加 `0xBF`。
- 「召唤幼猫」年龄/亲政：`define_ruler` 的 `age` 被引擎忽略（实测 20 岁），改走
  `define_heir`（`ConsortEvents.txt:2413` `age = 6`）+ `kill_ruler`，6 岁即位；
  `kill_ruler` 掉 1 稳定，决议 `add_stability = 1` 补回。
- **天朝自定义政府类型（2026-11-27 实测通过）**：新建 `lixue_celestial`，其
  `lixue_celestial_mechanic` 不写 `monarchy = yes`（保留 heir/queen/royal_marriage），
  MNG 改 `government = lixue_celestial`。天命、天朝改革、王朝、联姻均正常，
  幼主 6 岁直接执政**不进摄政**，且只影响天朝。
  王朝靠 `celestial_empire` 的 `maintain_dynasty = yes` 保持，不依赖 monarchy。
  **设计结论**：自定义 government type + basic_reform 可绕开原版硬编码（摄政判定绑在
  `monarchy = yes`），不必改全局 defines、不必碰天命。
  `AGE_OF_ADULTHOOD` 已按用户 2026-11-27 指令恢复 **15**；天朝幼主靠政府类型免摄政，
  其余国家回到原版未满 15 摄政。
- **召唤逐香（2026-11-27 第 3/5 项）**：新决议 `lixue_summon_zhuxiang`，`define_ruler`
  直接生成「猫猫【姐姐】逐香」15 岁女性 6/6/6；小宗入嗣改由逐香调取，
  幼猫决议不再触发小宗入嗣。
- **幼主临朝（2026-11-27 第 4/6 项）**：新事件 `lixue_youzhu.1/.2` + 修正
  `lixue_youzhu_linchao`（叛乱度−1、建造花费−10%、宣战稳定影响+1、专制度上限−20、
  士人影响力+10%）。继承时 `NOT = { ruler_age = 15 }` 触发挂修正，满 15 岁由
  `on_yearly_pulse` 检查移除（`on_new_monarch`/`on_yearly_pulse` 复制原版全文后追加）。
  文本取周公辅成王、霍光辅汉昭帝、明隆庆托孤张居正三例。
- 「小宗入嗣」：描述写「廷议已哗／交章互劾／人情汹汹」的动荡场景；
  修正挂到 **option**（悬停选项即见「获得中枢动荡」，点下去才生效），事件正文不列数值。
  已知遗留：幼猫显示「梦蝶I」，`I` 是引擎给继承人的罗马序号，defines/cultures 无开关，
  `define_heir` 也不支持 `monarch_name`。
- `docs/diagnosis-2026-11-14.md` 归档到 `docs/archive/`，不再作为必读/现行依据。

**2026-11-28**：
- **名臣改事件投放**：`src/court/events/zz_lixue_ming_dachen.txt` —— 张居正 `.1`（year ≥ 1547，MTTH 12 月）
  / `.2`（幼主临朝 `lixue_youzhu_linchao`，MTTH 1 天）/ 海瑞 `.3`（year ≥ 1560 或君主「清正廉洁」，MTTH 12 月）；
  全部 `fire_only_once = yes` + 各自 country_flag，顾问用 `define_advisor` 固定名（天然「姓 名」）。
  其余名臣归档，等点名再做。
- **任务树整条分支平移**：按参考编译包把「清查卫所」5 节点与「开设武科」6 节点全部对齐
  （移动 4、新增 5 个空占位；`src/missions/missions/zz_lixue_missions_forge.txt`）；其余节点未动。
- **新增拓扑机器闸** `tools/check_forge.py` + `data/forge_topology.json`（106 节点快照），
  接入 `AGENTS.md` §7.1 第 9 条与 `commit-msg`；参考包换代用 `--update --ref <zip>`。
- **汉化方法定稿**：`ref/notes/localization-names.md`（编码链路、历史姓名、名字池、固定名臣、失败史、边界），
  随机顾问姓名顺序按用户结论接受现状（D-0058）。
- **事件配图**：给 55 个可见自定义事件补/改 `picture`——西南 3、任务分支选择 5、理学与合流年度 44、
  北线 3；全部用官方（含 Mandate of Heaven DLC）键名，按各事件文案与教派配图。
  原 `MYSTIC_IN_PRAYER_eventPicture`（官方无定义）与北线小写图名一并改正。`build_module --check`
  一致、`lint` 0 错、29 个图名全部能在官方 gfx 里查到。**未进游戏实跑**，见 `TRACE/2026-11-28.md`。
- **待验证**：进游戏看两条分支的列位/连线、张居正幼主临朝 1 天事件、海瑞事件与顾问投放；
  再看本轮补图的 55 个事件弹窗左侧是否有图。

---

## 1 一句话

宗教已有三派（理学/心学/经学）、灾难「理在何方」、华夷五档、实学 buff；
合流走**单教镜像**路线：原版 9 组不拆，另建 27 个 `lixue_he_<教>_group`（每组一个镜像宗教），
融一教只改该教省份、不牵连同组（D-0050）；省份改奉由战和/吞并/整合/月度钩子实时同步（D-0051）；
「合流诸端」正文用 customizable localization 按 flag 动态拼接，已合流诸教逐条列出（D-0052）；
省份已按 CHGIS 1820 府界**整份重建**（一府一省 + 代表卫所，汉地 **233 省 = 108 个保留原版 id + 125 个新 id（4942–5066，5053 已由 2026-11-24 重建的雅州占用）**，
其中开局归明 **227 省**（2026-11-24 重建后逐个读 `history/provinces` 的 `owner = MNG` 数出）；
`data/ming_units.json` 记 226 个设计单元、`data/dev_table.json` 设计 dev 合计 2510；
5051/5052 是麓川切分省，归 MMA；未进游戏重测），
麓川本土另由 `split_luchuan.py` 切成干崖司/陇川司/孟卯三块（西双版纳归明），
area 重划为 56 个（2–7 省一区）；上一版的「逐块切分 243 省」已停用，见 `DECISIONS.md` D-0015；
`events/` 现 **71 个** `country_event`（2026-11-15 实测 `grep -c '^country_event = {' src/*/events/*.txt`：
`lixue.` 49 + `lixue_oir.` 13 + `lixue_heir.` 1 + `lixue_sw.` 3 + `lixue_test.` 5），
静态校验全绿；宗教主线已在游戏内实跑，北线（瓦剌—西域）任务链已基本实测（`[用户 2026-11-17 21:34]`「北线如今任务基本测试完了」），西南线仍以加载期检查为主。
**当前重点是按 §5 把剩余事件链点通**，不是继续加内容。

AI 犯过的错看 `AI-ERRORS.md`；用户说过什么看 `AUTHORITY.md`。

---

## 2 该读哪份（文档地图）

| 你想干什么 | 读这份 |
|---|---|
| 知道规则：能做什么、不能做什么、怎么写 | `../AGENTS.md`（唯一规则文件） |
| 知道用户到底说过什么（唯一依据） | `AUTHORITY.md` |
| **看现在做到哪、卡在哪、下一步** | **本文件** |
| 按清单验一遍 | `TEST-01.md` |
| 查事件 ID / 触发条件 / 控制台命令 | `EVENTS-INDEX.txt`（【A】是两级分类索引） |
| 查源码放哪、产物怎么生成 | `../AGENTS.md` §7.1 + `../data/modules.json` |
| 查 AI 犯过的错、踩过的坑、引擎误解 | `AI-ERRORS.md` |
| 知道某个决定为什么这么定 | `DECISIONS.md`（D-0001 起，一条一节） |
| 查原版代码 / 别的 mod 怎么做的 / 史料 | `../ref/`（只读，不当设计依据） |
| 查引擎／原版事实（带文件行号） | `../ref/notes/ENGINE-FACTS.md` |
| **写任务 / 改任务面板** | `../src/missions/README.md`（结构映射、已验证的坑、三步验证） |
| **多会话怎么分线、同一 slot 的两支怎么写** | `PARALLEL-WORK.md`（文件/slot/符号三层所有权、甲类乙类、worktree、实测复盘） |
| **push 前、合并前怎么审** | `REVIEW-CHECKLIST.md`（九项判据 + 可直接粘贴的审阅 prompt） |
| **玩家报 Bug 后的排查、热修复、推送与工坊同步流程** | `WORKFLOW-HOTFIX.md`（2026-12-23 四轮热修复实际操作记录） |
| 查原版数值/公式 | `../ref/notes/eu4-numbers.md` |
| 查能改哪些原版文件 | `../ref/notes/eu4-interfaces.md` |
| 查某条设计的史实依据 | `../ref/notes/history.md` |
| 查「理学结构性撕裂」的史料与机制依据 | `HISTORY-LIXUE-TENSION.md` |
| 查后期要做什么、史料底稿 | `../ref/notes/BACKLOG.md` |
| 试过但没采用的路 | `../experiments/log.md` |
| 查历史流水（已完成的日期条目、旧版本表、已完成临时排期） | `archive/CHANGELOG.md` |
| 旧设计稿（**只读，不当依据**） | `archive/` |

**不再有** `INDEX.md` / `PLAN.md` / `PRINCIPLES.md` / `PROJECT_RULES.md` / `STYLE-TEXT.md` /
`CONTRIBUTING.md` / `EVENTS.md` / `pitfalls.md` / `install.md`——内容已并入本文件、
`../AGENTS.md`、`AI-ERRORS.md`、`EVENTS-INDEX.txt`、`../README.md`；
`decisions/` 目录也已撤销，全部并入 `DECISIONS.md`（2026-11-09 整理）。

---

## 3 现状快照（持续更新，当前测试版本见页首，旧树见 §3.8）

### 3.1 各层落点（宗教层已实跑，地图层未实跑）

| 模块 | 文件 | 说明 |
|---|---|---|
| 宗教改名「理学」 | `localisation/replace/zzzz_lixue_override_l_english.yml` | v0.1.2 已见效果 |
| 三宗教：理学 / 心学 / 经学 | `common/religions/00_religion.txt`（整份覆盖，`lixue_group` 内） | 各自有国家修正、`uses_harmony`、`uses_piety`、互转 |
| 宗教图标 太极 / 明镜 / 竹简 | `src/religion/gfx/school_icons/`、`tools/make_religion_icon.py` | 用透明母图重建 64 和 32 像素图集。理学第 9 帧、心学第 30 帧、经学第 31 帧。 |
| 1444 开局堡垒 | `data/starting_forts.json`、`tools/rebuild_han.py` | 大明直属 235 省有 28 座堡垒，含辽东继承的原版堡垒。 |
| 1444 开局贸易中心 | `data/starting_trade_centers.json`、`tools/rebuild_han.py` | 随地图生成 37 处贸易中心，北京、杭州、广州、西安、玉门、成都节点均有分布。 |
| 发布包校验 | `tools/package_release.ps1`、`tools/package_release.py` | 打包前检查茶马高亮、开局堡垒与贸易中心。对照完整构建和订阅目录校验文件清单及 SHA-256。 |
| 两层分离 | `scripted_effects/zz_lixue_effects.txt` 头注释 | 意识形态层 `lixue_yishi`（−100~100，只算时间/档位）／行动层 `piety`（只在融合/转教时扣） |
| 华夷五档 | 同上 + `event_modifiers/zz_lixue_guoshi.txt` | < −60 夷夏归一／−60~−20 蛮夷有礼／−20~20 华夷有别／20~60 华夷应防／≥60 华夷大防 |
| 融合年数 | `lixue_set_fuse_years` | 3 / 10 / 20 / 40 / 200 年（意识形态五档，按 20 年基准反解 `harmonization_speed`，见 `AUTHORITY.md` C3） |
| 合流倒计时 | `lixue_tick_fuse` + `lixue.50–55`、`lixue.68–88` | 选目标 → 每年 −1 → 归零才真正 `add_harmonized_religion`；进度在决议 tooltip 可见 |
| 单教合流全链 | `00_religion.txt` 的 27 个 `lixue_he_<教>_group` + `zz_lixue_effects.txt` 的 `lixue_sync_he_provinces` | 融一教只改该教省份、不牵连同组；27 个完成事件 + 开局预融大乘镜像；省份由 5 个 on_action 钩子 + 月度兜底实时改奉（D-0050/D-0051） |
| 合流诸端正文 | `customizable_localization/zz_lixue_he_list.txt` + `lixue.65` | 29 个 `defined_text`（prefix + 27 教 + none）+ 单键 `desc = lixue.65.d.list`，正文按 flag 输出「已合流：A、B、C。」（D-0052） |
| 转教按档位 | `lixue_convert_tier` | 0 / 2 / 4 / 6 / 10 个接壤省份 |
| 经学七项（所尊之经） | `decisions/` 的 `lixue_change_jing` + `lixue.5`/`lixue.6` | 十年冷却 |
| 理学僵化 | `events/zz_lixue_yearly.txt`（`lixue.1`） | 开局 40，每年 +1，上限 120 |
| 心学出现 | `lixue.2`（月度掷骰）→ `lixue.10` | 僵化 ≥100 每月 2%，≥120 必发；`enable_religion` + 转省 + `add_reform_center` + `religious_conversions` 块（2026-11-09 补） |
| 灾难「理在何方」 | `common/disasters/zz_lixue_disasters.txt` | 照原版 `religious_turmoil` 逐字改写，文件头有对照 |
| 灾难四选一 | `lixue.12` | 言之有理（转心学）／返于注疏（需经学已现）／异端（格物 ≥10）／理学正道（格物 ≥20） |
| 经学出现 | `lixue.20`，MTTH 120 月 | 出现时转一个省 + `enable_religion = jingxue` + `add_reform_center = jingxue` + `religious_conversions` 块（2026-11-09 补） |
| 实学（不是宗教） | `lixue.21` + `event_modifiers/zz_lixue_paths.txt` | 格物 ≥20 挂 `lixue_shixue` 永久修正 |
| 第二时代条件 | `common/ages/00_default.txt`（整份覆盖） | `can_start` 读 `has_global_flag = lixue_xinxue_appeared`；**无年份门槛** |
| 决议五条 | `decisions/zz_lixue_schools_decisions.txt` | 查僵化／华夷面板／重定经学／加强向外探索／用夏变夷 |
| 云贵切省（第一批） | `tools/gen_province_map.py` + `data/province_plan.json` | 云南 7→16 省、贵州 3→7 省，新增 id 4942–4954，dev 137 不变 |
| 四川切省（第二批） | 同上 | 10 省 → 23 省（9 源省切开 + 泸州不切），新增 id 4955–4967，dev 183 不变 |
| 湖广切省（第三批） | 同上 | 9 省 → 21 省（8 源省切开 + 黄州不切），新增 id 4968–4979，dev 193 不变 |
| 江南切省（第四批） | 同上 | 18 省 → 28 省（8 源省切开 + 10 不切），新增 id 4980–4989，dev 546 不变。补的是原版缺的府：松江、常州、太平、池州、广德、湖州、严州、台州、衢州、处州 |
| 北方+江西切省（第五批） | 同上 | 37 省 → 70 省（30 源省切开 + 7 不切），新增 id 4990–5022，dev 1577 不变。北直隶补天津卫/通州/顺德府/山海…；山东补登州/东昌/沂州；山西补阳和/偏头/汾州/蒲州/泽州；河南补陕州/裕州/信阳；陕西补榆林/庆阳/潼关/兴安；甘肃补沙州/酒泉/山丹/庄浪/河州/中卫/靖虏/泾川/岷州；江西补瑞州/临川/袁州/南安/广信，南昌 1212 px 切三 |
| area 重划（第二次） | 同上 | 再拆 6 个 area（jiaodong/datong/shaanbei/hexi/longyou/gannan），16 个受影响 area 全部落在 3–6 省 |
| 广西切省（第六批） | 同上 | 5 省 → 12 省（4 源省切开 + 南宁/泗城两区各 6 省），补 7 府：平乐、庆远、浔州、思恩、太平、思明、镇安。guangxi_area 拆成东西二区，泗城州由 664 改名 |
| 云南切省（第七批） | 同上 | 46 省 → 55 省，补 9 府：澄江、楚雄、蒙化、鹤庆、广西府、镇沅、顺宁、永昌、元江。新拆 dianxi / diandong 两个 area |
| area 重划（第三次） | 同上 | 广西拆东（guangxi_area）/西（guangxi_west_area）；云南拆出 dianxi（滇西，6 省）/ diandong（滇东南，4 省），diannan 收到 6 省 |
| 湖广豫北（第十批） | 同上 | 湖广 6→12 省（承天、德安、岳州、宝庆、靖州、郴州；新拆 xiangbei / xiangxi）；河南 8→11 省（彰德、卫辉、汝州；新拆 yubei）；北直隶 14→17 省（广平、保安州、延庆州；新拆 xuanfu / hejian）；山西 6→8 省（沁州、辽州；新拆 shannan）。顺带修正 671/2173/2174 三处切分轴与地名顺序不符 |
| 九边卫所（第十二批） | 同上 | 北直隶 +蓟州（顺天府切三段：顺天/通州/蓟州）、+山海卫（永平府东端切出）；山西 +代州（宁武关切三段：偏头关/宁武关/代州）；山东 +威海卫（莱州府切三段：莱州/登州/威海卫）。汉地 239→243，dev 2365→2366 |
| 南直广东陕西（第十一批） | 同上 | 南直隶 +滁州、和州（庐州切三段）；广东 +南雄、高州（韶州、廉州各切二段）；陕西 +临洮（兰州切三段）。汉地 234→239 |
| 川黔补遗（第九批） | 同上 | 四川 23→26 省（补叙州、夔州、潼川州；新拆 minjiang_area 岷江三府）；贵州 7→10 省（补思州、石阡、安顺；新拆 qiandong_area 黔东 6 省，guizhou_area 收到 4 省）。松潘/龙安/马湖落在横断山—岷山（不可通行省）与康区，未动 |
| 闽赣浙切省（第八批） | 同上 | 福建 4→9 省（补福宁、兴化、漳州、延平、邵武，拆闽北 fujian_area / 闽南 minnan_area）；江西 10→13 省（补南康、建昌、临江、九江，建昌从建宁府西段切出、九江从黄州南段切出，新拆 gan_dong_area）；浙江 11→12 省（补嘉兴，从绍兴北段切出，台州改挂 nan_zhejiang_area） |
| 被删 area 的忽略层（止血） | `tools/make_area_stubs.py` → `src/missions/common/scripted_{effects,triggers}/zz_lixue_removed_areas.txt` | 地图重建删了 20 个旧大区名，原版脚本仍以作用域形式引用（`NAME_area = { … }`），报 `Unknown effect/trigger type` 后解析器失步、**整份文件后续内容被丢弃**。脚本按「原版 area.txt − mod area.txt」求差集，给其中真被作用域引用过的 12 个写同名空 scripted effect / 恒假 scripted trigger。**这是止血不是修复**：原版任务条件恒假、效果空转，要真生效得逐处改成新 area/region |
| 关掉大明的通用任务 | `tools/make_generic_missions_blank.py` → `src/missions/missions/00_Generic_missions.txt` | 原版通用任务占 slot 2/3/4，`generic = yes` 有 potential 为真就显示；大明只写 `slot = 1` 的西南链，其余槽位被军事/外交/内政三条通用任务占满，看着像「我们的任务书没显示全」。整份复制原版 `00_Generic_missions.txt`，三条 series 的 potential 各加 `NOT = { tag = MNG }` |
| 麓川本土切分（西南战役前置） | `tools/split_luchuan.py` + `data/luchuan_units.json` | 2166 德宏按纬度切三段：5051 干崖司 / 5052 陇川司 / 2166 孟卯（保留 id——`history/countries/MMA` 里 capital = 2166）；4405 Katha 保持原名「杰沙」归麓川（1438「思任发略取孟养地」，原主阿瓦留核心；孟养宣慰司治所在 582 莫宁，不是本省）——**注意杰沙与德宏之间隔着 4402 高黎贡山（不可通行省）与 583 兴威，是飞地**，守不住就丢，属史实地形。麓川 dev 3 → 22（4 省）。660 西双版纳改属明（原版归 MMA，与「南接车里」的史料不符，也让麓川在地图上被拉成南北两截）。新省同步 area/climate/continent/terrain/positions/history/loc + `src/state` 的成都节点 members。`tools/build.sh` 变成三步（rebuild_han → split_luchuan → build_module --all），顺序不能换 |
| 北线（瓦剌—西域） | `src/missions/missions/zz_lixue_missions_oir.txt` + `src/court/events/zz_lixue_oir.txt` + `src/court/common/event_modifiers/zz_lixue_oir.txt` | **9 个任务节点**：col1（slot 6）征伐瓦剌 p1 → 斡难河源 p2 → 罢黜伪元 p3 → 西出阳关 p4 → 夷灭瘸跛 p5（slot 6）／确立王化 p5（slot 7，单开一列并列）；col3（slot 6）惩戒德里 p6（req 确立王化，potential 判 `lixue_oir_xizheng`）；col1b（同 slot 6，靠 `lixue_oir_tumu_fired` 与 col1 互斥）土木之变 p1 → 周公称王 p2。**14 个事件** `lixue_oir.1–.14`（声罪西讨 = 原「夷灭瘸跛」，与任务撞名后改名；重返中亚；明使到来；天下之大 = 确立王化完成后拉起的路线分叉，选项一给印度西北六区宣称、选项二授「外王之道」特权；恒河立碑 = 惩戒德里完成后立碑，天命 +0.1／年、威望 +1／年；兴灭继绝 = 夷灭瘸跛完成且帖木儿为属国时择一改 tag：PBS（波斯都督府／圣火坛旗／祆教／卑路斯·萨珊）或 KJU（康居都督府／康居旗／理学／徐氏随机名），核心随 tag 转授；明使前来（.8）与明使到来（.11）各三选项：维持现状／屈从明使或愿为藩臣／拒绝）。任务链已基本实测（`[用户 2026-11-17 21:34]`）；`lint.py` 与 `build_module --check` 通过 |

> 以下历史细节（id 位置号、2026-11-10 更正／共用随机数流／省界弧度）已移至 `archive/CHANGELOG.md`，逐字搬运。
> 省界观感量化对比、四条可选路线与 B（地形分区）落地（2026-11-10）已移至 `archive/CHANGELOG.md`，逐字搬运。
> B 已落地的流程、实测数据与结论（2026-11-10）已移至 `archive/CHANGELOG.md`，逐字搬运。

| area 重划（第一次） | `gen_province_map.py` + plan 的 `new_area_region` / `area_moves` | 7 个新 area（guizhou/diannan/chuandong/jianchang/jingxiang/xiangnan/nan_zhejiang），17 个 area 全部落到 3–7 省 |
| 汉地 dev 重算 | `tools/gen_dev_rebalance.py` + `data/dev_targets.json` | 107 省等比 ×2.1983 → 合计 2350（`[AI 数值]`） |
| 事件总表 | `docs/EVENTS-INDEX.txt` | 事件数以 EVENTS-INDEX 登记为准（会漂移，不写死），分 A–H/Z 九档 + 决议/灾难/效果/flag 清单 |
| 清空原版中国任务树 | `missions/Chinese_Missions.txt`、`DOM_Chinese_Missions.txt` | 未验证；153 KB 整份副本是当前最大包袱 |

### 3.2 加载期验证（2026-11-09 02:34 那次运行，读 `logs/error.log`）

**通过**：无解析错误、无缺本地化 key、无未定义事件 id、无未定义学派/脚本效果（另跑静态互查确认）。

**待处理**（发现但没动，等拍板）：

| # | 问题 | 证据 | 影响 |
|---|---|---|---|
| 1 | 13 个事件缺 `picture` | `error.log`: lixue.1/2/3/4/5/6/41/50–55 `missing picture` | 弹窗左图空白（1、2 是 hidden，无所谓） |
| 2 | 两个修正名引擎不认 | `guoshi.txt:36 improve_relations_power`、`paths.txt:15 missionary_strength`；游戏 `common/` 下前者 0 命中 | 那两行静默失效 |
| 3 | 新省缺形容词 | `error.log`: `Missing province adjective! ID: 4942…4954`；现已扩到 4942–4979（38 条） | 省份形容词显示异常 |
| 4 | ~~大陆分派表漏省/重分~~ **2026-11-10 已修** | 根因在 `gen_province_map.py` 的 `block_spans`：用去注释后的位置去切原文，`continent.txt` 注释密集处索引错位，切出重复片段。改成等长遮罩后重跑，4232 归位、#4/#232 不再重复 | 已消除 |

原版噪音（不要去修）：字体重复字符 410 行、`Two areas have the same name`、
`Missing Icon 'remove_parliament'`、`localisation/replace` enumerate 报错（改前就有）。

> §3.3 2026-11-09 修的三件已移至 `archive/CHANGELOG.md`，逐字搬运。

### 3.4 死代码 / 待清

| 项 | 位置 | 状态 |
|---|---|---|
| 个人神祇 | `common/personal_deities/zz_lixue_jing.txt` | 2026-11-11 起生效（三宗教块均 `personal_deity = yes`，六学说由它承载） |
| 测试事件 | `events/zz_lixue_test.txt` | `lixue_test.1` 测虔诚用，交付前删（连同 loc 四条） |

> §3.5 2026-11-10 晚按府界重建已移至 `archive/CHANGELOG.md`，逐字搬运。
> §3.6 2026-11-10 深夜行政容量／自治度等项已移至 `archive/CHANGELOG.md`，逐字搬运。
> §3.7 2026-11-11 凌晨虔诚／朱见深等项已移至 `archive/CHANGELOG.md`，逐字搬运。
> §3.8 2026-11-15 宗教合流线收口已移至 `archive/CHANGELOG.md`，逐字搬运；下方静态校验为当前状态。
当前静态校验：`lint.py` 0 错 0 警告（**12 个 yml 源**；txt 数随并行线变动，以当轮输出为准）；`build_module --all/--check` 全部一致；`build_loc` 12 源全写入；`check_canon.py` **10/10 PASS**（C1 理学组 / C2 原版 7 组 / C3 27 教全链 / C5 年数 / C6 动态文本三向 / C7 事件 id）。交付前**七条**命令见 `AGENTS.md` §7.1（第 7 条 `check_iface.py` 查符号断链），审阅见 `docs/REVIEW-CHECKLIST.md`。

---

### 3.8 任务树总账（2026-12-11）

Forge 参考树共 106 个任务节点、10 列及 5 个分支组，按 `data/forge_topology.json` 核验位置和前置关系。任务标题、描述、图标、条件及奖励已经过多轮补充，现阶段为初稿，数值与实际玩家体验还需继续调整。手写任务源为 `src/missions/missions/zz_lixue_missions_forge.txt`，本地化源为 `_local/zz_forge_l_english.yml`。

- 参考原版及其他 Mod 的永久奖励、地区奖励、大学、奇观升级、军制奖励与属国奖励，扩展任务回报。
- 治河、格物致知及国本系列已补具体事件与奖励。嫡长房之制永久增加三项君主能力各 1，国本不易解锁每任继承人一次的东宫讲读，额外分配三点继承人能力。
- 亲亲之忧补充宗禄整顿的长期奖励。多轮修改记录及静态检查见 `TRACE/2026-12-11.md`。
- 下一步复测任务显示、事件分支、条件难度和奖励强度，继续细化理心之辩、华夷观等机制。

2026-11-20b 至 11-23 的拓扑骨架、空位与界面修复过程留在 Git 历史中。

大明皇嗣现增加两条在位期间的取得途径。无储君时可发生「嫡长诞辰」，由王室联姻数缩短 MTTH。君主满 45 岁且有皇后时，亦可用「立嗣」择子入继中宫。参数和游戏内验证状态见 `TRACE/2026-12-12.md`。

## 4 卡在这里（等用户拍板）

| # | 事项 | 卡住的原因 |
|---|---|---|
| 1 | **终局几条、叫什么** | 用户只说过「几个不同路线」，数目与命名未定 |
| 2 | ~~甲轴两档还是五档~~ | **已定** `[用户 03:00]`：五档（−60/−20/+20/+60） |
| 3 | **乙轴速率** | ±1/年满值 100 年，与 1540 窗口冲突 |
| 4 | **译经耗时** | 34 年/宗教，多宗教国家 1560 前译不完 |
| 5 | **四性之间的优先级** | 时间已定压过其余，另外三者之间没排 |
| 6 | **中文补丁实测** | 版本匹配、双字节怎么写、失效怎么办 |
| 7 | ~~内阁扩权的起点~~ | **已定** `[用户 02:18]`：内阁即事实上的宰相之权；三变量拉锯是 `[AI 建议·未批准]` |
| 8 | **威尼斯线三个待定** | 入口、中介、是否标架空 |
| 9 | **宗教设计问题**（部分已定） | 已定：harmony 保留（只为融合）、三教＝三个真宗教、「僵化→心学→灾难」、实学是 buff。未定：度牒决议、册封 vs 毁淫祠、土司宗教 |
| 10 | **相权反弹怎么用** | 用户 02:33 说「以后讨论」 |
| 11 | **全球层做不做** | 要分「军事征服／外交交涉」；宗教覆盖到美洲还是只做「远夷」一档 |
| 12 | **还缺的七项挑哪几个** | 白银泰西、征服整合、朝贡运作、海禁开海、宗室财政、卫所崩坏、灾荒赈济 |
| 13 | ~~土木战略轴怎么落到任务树~~ **已移出排期** | 「守内虚外／扩张」影响所有任务树，是骨架问题。2026-11-17 转不定时排期（§7.6），不再挡当前排期 |
| 14 | **§3.2 四类报错改不改** | 已给证据，等用户定优先级 |
| 15 | ~~AUTHORITY 缺 11-07 晚～11-09~~ **2026-11-13 已收口** | 台账断档实际是 `11-10 13:16` 起到 11-13。11-13 盘出**窗口内 33 处引用、16 个源文件**（`DECISIONS.md` 9、`zz_lixue_jing.txt` 5、`HISTORY-LIXUE-TENSION.md` 3 …），已集中到 `AUTHORITY.md`「待确认区」；11-13 那批 7 处标记已逐行降级为 `[待确认]`，其余按窗口规则统一按未核处理；规则写进 `AGENTS.md` §15（交接与仓库自足）。**仍待你补原话**：补上后从待确认区删行、标记改回 `[用户 …]` |

旧稿细节（`archive/spec-*.md`）里标 `[待定]` 的条目不再逐条搬进来，需要时去 `archive/` 查。

---

## 5 下一步

1. **继续点未实跑的事件链**（`TEST-01.md` + `EVENTS-INDEX.txt` §0）：
   `lixue.5` → `lixue.10` → `lixue.12` → `lixue.3` → 看决议里的数值。任一条不成立 → 先修链路。
   合流线（D-0050～D-0052）已游戏内实跑通过（含「合流诸端」正文 2026-11-15 截图确认），不在本项范围。
2. **修 §3.2 剩下的报错**（顺序建议 3→2→1：省份显示 > 静默失效 > 图框）。
3. **M2 地图细化继续**。`[用户 11-10 13:16]` 定下的口径：**先核史料，再看其余 mod 的汉地省数，印度只作参考**，
   不以印度的 368 px/省 当目标。
   `[用户 11-10 13:40]` 定档：**府 + 重要直隶州 + 边镇重要卫所**，标准是「重要地点体现」。
   现状 **232 省**（108 保留原版 id + 124 新 id；其中开局归明 226，2026-11-22 实测；未进游戏重测）；
   对照：原版 110、万方景明 273、天朝日不落 304、风云世纪 332。
   边镇卫所山海卫、蓟州、代州（雁门）、威海卫已按 `[用户 11-10 17:31]` 补入。
   还缺 2 个：四川**龙安府、松潘卫**，卡在两处，均已核过、**未动**：
   - 地形不是障碍（2026-11-10 复核，见 §3.1 更正）：松潘/龙安所在的色块是 **2170**，
     它在原版 `map/terrain.txt` 里属 `highlands`（丘陵，可通行），不是不可通行的 4403。
   - 真正的问题是这个色块**已经被占用了名字**：2170 现在叫「顺庆府」，4977 叫「蓬州」，
     而顺庆（南充 106.08E/30.80N）、蓬州（蓬安 106.4E/31.0N）实际都在东边盆地里。
     按投影反算，2170 覆盖 102.5–105.0E / 31.4–33.0E，正是松潘—茂州走廊；
     4977 覆盖 102.1–104.9E / 32.8–34.1N，是松潘以北的草地。
   - 要补松潘/龙安，就得把 2170、4977 这两个名字让出来，改挂松潘卫与龙安府；
     顺庆、蓬州要补回盆地，需要对「已切出的块」再切一次，脚本目前不支持嵌套切分。
     三条路都要用户拍板，见 §5 下方。
   西南战役（麓川）与黔国公要等省份与开局战争设计。

次要（随时可做）：

- 修复任务单（2026-11-11 静态审阅）执行状态：B1 文档口径、B2 朱见深防重（D-0022/D-0023）已改，
  B2 补改 `is_year`、B3 记引擎事实消掉、B5 两条 D-0019 连锁改号、B8 按建议，**均未实跑**；
  A1（dev 统一 2415）、A2（事件数改 37）、A3（主神已生效）、A4/A5/A6 已改；D2（CLAUDE.md + requirements.txt）、
  D3（本地化明文源入 `_local/`）已做；排期注释、过时文件标注已补。dev_table 2414 vs history 2415 差 1 待查（D-0024）。

- 验 `ref/game/plang-notes.md` §2①：任务书能否只用小文件覆盖 1 个 series（省掉 153 KB 副本）
- 跑一次 `python tools/mirror_ref.py`，确认新会话能复原上下文
- `tools/lint.py` 跳过原版副本，减噪音

---
> §6 已完成版本表（v0.1.1–v0.1.3）已移至 `archive/CHANGELOG.md`，逐字搬运。

## 7 里程碑 M1–M4（2026-11-20 重排）

`[用户 2026-11-20 03:26]` 原话：「现在重新编写排期……M1:完成任务数组干和必要风味事件，
M2:增补任务数和细化西南土司等，M3：其余风味事件等，M4：其余国家适配问题等。」

| 阶段 | 内容 | 出口条件（`[AI 建议]`） |
|---|---|---|
| **M1** | **任务树主干收口 ＋ 必要风味事件** | 106 节点全部有 trigger／effect／loc（初稿已填，待实测精修）；进游戏无 `lixue` 报错；风味事件试点 3 条；可发测试版 |
| **M2** | **增补任务树 ＋ 细化西南土司 ＋ 宗教细化** | 继续精修各任务分支；理心之辩、华夷观、心学／经学／儒教其它可能性细化；西南土司按 `docs/spec-tusi.md` 一司一省 |
| **M3** | **其余风味事件** | 美食 6 ＋ 工艺 7 全量；号段登记 `docs/EVENTS-INDEX.txt`；无重复 id |
| **M4** | **其余国家适配** | 越南／美洲／日本／东南亚等 tag 可玩；土木、守内虚外若重启排在此期 |

> 2026-11-07 版「M1 宗教实验／M2 地图细化／M3 帖木儿／M4 三司／M5 其它」已废止，旧表在 git 历史里。
> §7.1–§7.6 的细则仍有效，阶段归属按本表重排：心学／经学 → M2，西南土司 → M2，
> 内阁／三司／宗室 → M2，守内虚外 → M4（若重启），越南／美洲 → M4；
> 帖木儿已在 106 节点主干内 → M1；土木仍为不定时（§7.6）。

### 7.1 心学 / 经学 / 儒教其它可能性细化（M2）

> `[用户 2026-11-20 22:07]`：「细化心学和经学以及儒教其它可能性落在M2期写入」。

> `[2026-11-20 重排]` 阶段编号改为 **M2**（增补任务树）；下列用户原话保留不改。

`[用户 2026-11-08 03:22]`：「心学经学细化作为M3。（理论应该继承意识形态）暂时不做跑通就行。」

三学共用华夷偏向与民心。心学以善恶簿、乡约和知行案展开，经学可在野、受官助或立为正学。0.1.8-local 对照条件见 D-0061。

### 7.2 守内虚外是唯一的时间例外

`[用户 02:52]`：「因为种田玩家耐心多，游戏是1444-1821」

这条线可以越过 1560，甚至每 100 年给一次内容；但它是少数玩家的路线，细化放到 M5，现在不投入。
`[AI 判断]` 这不是放宽铁律，是给不同玩家类型不同的时间表。

### 7.3 土木是全局分叉，不是局部分支

`[用户 02:52]`：「土木之变我不是说要做任务和分支，还有守内虚外和扩张分支（这是重大分歧，
土木的结果和外界选择影响所有任务数问题）」

| 层 | 内容 | 状态 |
|---|---|---|
| 结果轴 | 被俘（史实）／胜利（架空） | 有规格（`archive/spec-missions-opening.md` §4） |
| **战略轴** | **守内虚外** ／ **扩张** | **未设计。影响所有任务树，是骨架问题。2026-11-17 随土木一并转不定时排期（§7.6）** |

`[AI 建议·未批准]` 任务树可能要在顶层分成两套（或一套树 + 两套条件）。原定 M2 要先定；
2026-11-17 土木转不定时排期后不再挡 M2／M3，但重启时仍须先定（§7.6）。

### 7.4 依赖关系（`[AI 判断]`，可改）

```
M1 宗教实验
  └→ M2 宗教契合（依赖 M1 的字段结论）
M2 地图细化
  ├→ M2 西南战役（开局战争需要地图）
  ├→ M3 越南 / 美洲（需要地图 + range）
  └→ M4 内地三司（需要省级区划）
土木问题（不定时，见 §7.6）
  └→ 战略轴影响所有任务树的结构；已移出排期，不再挡 M3
M4 宗室问题（等地图细化）
M4 洪武型财政（与宗室、三司同属财政结构）
```

原「最紧的一条」是土木战略轴须早于 M3。2026-11-17 土木转不定时排期（§7.6）后该约束失效；
代价如实记：战略轴日后重启时，M3 已完成的线可能返工 `[AI 判断]`。

### 7.5 排期读法（`[用户 02:56 纠正]` 后固定）

排期不是「模块清单串行打勾」，而是「同一主题跨阶段加深」。经学不单独占一格：
M1 做实验，M2 做契合（含经学），它是宗教层的一部分。

### 7.6 不定时排期（2026-11-17 立）

`[用户 2026-11-17 21:34]`：「动排期，土木作为不定时排期，因为玩家几乎不游玩。」

| 项 | 内容 | 状态 |
|---|---|---|
| 土木问题 | 结果轴（被俘史实／胜利架空，规格在 `archive/spec-missions-opening.md` §4）＋ 战略轴（守内虚外／扩张） | **不定时**：不进 M1–M5 任何一格，不占排期位，也不作为别条线的前置 |

不定时不等于删除：已有规格原样保留，重启时单独立项。`[AI 判断]` 战略轴若日后重启，
M3 已完成的线可能需要重排——这是不排期的代价，不是待办项。

---

## 8 规则提醒

- 1560 铁律：核心机制 1540 前可玩，精华 1560 前可玩，上限 1600（`../AGENTS.md` §1.2）。
- 任何新设计先问：**它能不能在 1560 前被玩家玩到？** 不能就砍。
- 本文件是唯一写「现状」的地方；别的文件只链接，不重复。
- 新增文档前先说清「为什么不能改现有文件」（`../AGENTS.md` §11.3）。

---

## 13 待排期清单

规则见 `../AGENTS.md` §15（交接与仓库自足；原挂在仓库外的 `~/.workbuddy/AGENTS.md` §12，2026-11-13 抄进仓库）。**只增不改，做完标「已做（日期）」，不删行。**

| 现象 | 影响 | 判定（不会崩的理由） | 建议里程碑 |
|---|---|---|---|
| 20 个旧 area（fujian/zhejiang/yun_gui…）保留成空块，原版任务里的区域作用域条件恒真、效果空转 | 日/朝/越/莫卧儿/奥地利等原版任务的条件偏松，宣称类效果不生效 | 不崩：已实测 mission 重叠从 11641 降到 0，面板正常 | M3（越南线动到这几片 area 时一起改成新 area/region） |
| `events/disaster_ming_crisis.txt` 等用 `area = yun_gui_area` 参数形式引用旧 area | 大明「明末危机」灾难范围略小 | 不崩：其余两个 area 仍在，灾难仍可触发 | M2 宗教契合（改灾难时顺手换 region） |
| 原版 `DH_Mughal` / `WoC_Mughal` / `Korean` / `Japanese` 等文件里 66 处 `area = XXX` 参数引用 | 静默失效 | 不崩：日志 0 条 Unknown area | M3（帖木儿线） |
| 事件缺 picture（lixue_sw.1/2/3、lixue.1/62 等） | 事件弹窗无配图 | 不崩：只有 eventmanager 提示 | M2 收尾美化 |
| `common/on_actions/zz_lixue_exp_fullstate.txt` 里 `make_state` 未知 effect | experiment 模块，加载期报 1 条 | 不崩：实验文件 | **已做（2026-11-13）**：实测新 area 开局自动成州（D-0032），`make_state` 无用，文件 + experiment 模块已删 |
| 三宣六慰的 `trust = { who = ROOT value = 80 }` 是裸写；原版一律套 `if = { limit = { has_dlc = "Leviathan" } }` | 未装 Leviathan 时该条行为未测 | **不修**：用户 2026-11-11 定论「不维护 DLC 不全玩家」（D-0027） | 结案，不排期 |
| 西南土司细分（把云南边地的宣慰司/宣抚司/长官司切成独立省份与属国） | 云南边地只有「府」；`type=司` 的仅 6 个（永顺/石砫/酉阳/永宁/小金川/水西），且都不在滇西南 | **已定方案**：`[用户 2026-11-14 00:03]` 落在 M3；**一司一省、与卫所同粒度**（卫所已是省一级：18 卫 1 所 8 司 1 堡）。设计稿 `docs/spec-tusi.md`，含新属国类型 `lixue_tusi` 与改土归流路径 | **M3**（先定名单再切省，见 spec §7） |
| 理学机制外溢到儒教组其它国家：朝鲜/满洲/缅甸诸国跟着涨僵化、出心学、爆灾难；儒教国（含明自己）不再满足「夺取天命」CB 的宗教组条件 | 其它国家玩法被顺带改变；观感不可控 | **不修**：用户 2026-11-13 定「不影响运行就排 M6，我们不服务其它国家扮演者」 | M6（只保留「不影响运行」这一层兜底） |
| 形容词键一个都没有：`_local/zzzz_lixue_provinces_l_english.yml` 里 `PROV_ADJ*` **0 条**（省名 `PROV*` 227 条 = 汉地 219 + 边地 8，见 D-0036） | 句子里形容词位空着，启动日志逐条提醒 | 不崩：只影响文案 | **M2 收尾**（和城市名一起重跑一次地图，别单独跑）。2026-11-13 用 `tools/save_query.py` 解析存档实测：新省 111 个，缺的就是这 111 条 |
| 自定义属国类型缺 `lixue_vassal_long_desc` / `lixue_vassal_is_our` | 外交面板「这种附庸是什么」「X 是我们的附庸」显示成键名 | 不崩：只影响文案 | **M2**（西南线正在用这个属国，收尾一起补） |
| 任务面板背景图参数 | 三种尺寸的九宫格背景已移除引擎报错的 `transparencecheck` | 生成器与产物已核对 | 游戏内显示待验 |
| **111 个新省**的 `capital` 城市名是英文拼音（面板「黄州府」下写 Huangzhou）。旧版这里写「219 个」是把「省名键 219 条」当成了新省数，实测新省只有 111 个 | 城市名不随汉化；主汉化包与工坊补充包 1999055990 都覆盖不到我们的省 | 不崩：只影响显示。`capital` 不走本地化，只能在生成 history 时写转义编码中文 | **M2 收尾**（与形容词同批重跑；参考工坊 1999055990 的做法，但只做我们自己的省，不写整份补充包）。实测 111/111 全是拼音，一条中文化的都没有 |

> §13.1 已完成（临时）已移至 `archive/CHANGELOG.md`，逐字搬运。
