# 测试 01：链路验证

> **2026-11-13 同步**：本文件原写于 2026-11-07（对应 v0.1.3），其中「任务面板一条任务都没有」「3 条国是 + 3 条学说」「事件 22 个」等表述已与代码不符，本次按当前代码重写。
> 本次同步**只读代码**，没有进游戏，§4 结果表仍为空。
> 事件逐条说明见 `EVENTS-INDEX.txt`（【0】三分钟上手），本文件不重复，只列「按什么顺序验」。

**版本**：`mod/descriptor.mod` v0.1.3（之后未打 tag）
**同步时的代码口径**：事件 37 个 id（含 5 个 `lixue_test.*`）、决议 8 条、任务 4 条（2 个 series）、汉地 212 省
**不在本文件范围**：地图观感、省份形容词、城市名拼音（见 `PROGRESS.md` §13）

---

## 0 开工前自查

| 项 | 怎么查 |
|---|---|
| mod 已挂上 | `~/Documents/Paradox Interactive/Europa Universalis IV/mod/ming_lixue.mod` 存在，`path` 指向本仓库 `mod/` |
| 只挂汉化 + 本 mod | 启动器播放集里确认没有别的任务/宗教 mod（会抢同一批文件） |
| 调试模式已开 | 启动器 → 游戏 → 启用调试模式，否则控制台 `event` 不认 |
| 非铁人档 | 铁人档打不开控制台 |

---

## 1 静态检查（可复现，仓库副本上已跑过）

```bash
python tools/build_module.py --all      # src/ → mod/
python tools/lint.py                    # 花括号 / BOM / 重复键 / 决议缺 title-desc / 文档硬对账
```

2026-11-13 实测结果（纯仓库副本，不含地图与 history 产物）：

| 检查 | 结果 |
|---|---|
| `lint.py` | **0 错 0 警告**（34 个 txt、6 个 yml） |
| 事件 / 决议硬对账 | `EVENTS-INDEX.txt` 的 `#@` 行与代码一致：37 个事件 id、8 条决议 |
| 本地化可复现 | 6 个 `_local/*.yml` 重新 `encode` 后与 `mod/localisation/` 产物**逐字节相同** |
| 修正字段合法性 | 我们的 `event_modifiers`/`static_modifiers` 全部字段都在原版词表内（0 个越界） |

> 这份环境跑出 34 个 txt，是因为 `mod/map`、`mod/history` 不在 git 里。
> 本机完整构建后数字会大得多，两边不可比，别拿 34 当「文件少了」的证据。

---

## 2 进游戏要看的（按顺序做，每项记「通过 / 不通过 + 现象」）

### T1 启动层

- 进游戏不弹 mod 冲突窗；启动器里 Ming Lixue 无红色感叹号。
- 退出后 `logs/error.log` 里没有我们文件的解析错误：

```bash
grep -E "lixue|Unknown modifier|Missing province adjective|not assigned to a continent" \
  ~/Documents/Paradox\ Interactive/Europa\ Universalis\ IV/logs/error.log
```

> 只认**根因行**（第一条 `Unknown trigger type` / `Unknown effect type` / `Parsing Error`），
> 后面的 `Unexpected token` 是级联噪音。字体、图片那几万行是原版噪音，不要去修。

### T2 宗教面板

- 国教显示 **理学**（不是 Confucianism），图标是太极图。
- 代码里三派的 `icon` 是 `confucianism = 9`、`xinxue = 30`、`jingxue = 31`；图集 32 帧。
- 三派都挂 `uses_harmony`、都**不挂** `uses_piety`（虔诚已改成自定义变量 `lixue_qiancheng`）。
  面板上虔诚条怎么显示，按 D-0026 是「隐去数值条」，**这一条只能实看**。

- 开局「已融合」列表应出现 **大乘佛教**：预设写在 `lixue.1`（`tag = MNG` + 未融合时 `add_harmonized_religion = mahayana`），2026-11-14 起不再依赖 `mod/history`。
- 上座部（`buddhism`）省份应**可以**派传教士。若灰掉，说明组结构又被并回 `eastern`（D-0042）。

> 名字不显示中文 → 查 `localisation/replace/` 是否有 `zzzz_lixue_override_l_english.yml`；
> 图标错 → 查 `countryview.gfx` / `ledger.gfx` 的 `noOfFrames` 是否还是 29。

### T3 决议（8 条，逐条点开看）

| 决议 | 点下去会怎样 | 门槛（代码里的写法） |
|---|---|---|
| 理学状态 | 弹 `lixue.63`，三个选项：僵化数值 / 华夷档位与所尊之经 / 合流详情 | 无 |
| 重尊经学 | 弹 `lixue.6` 六选一 | 无 flag 或离上次满 3650 天 |
| 加强向外探索 | 扣 50 行政点、格物 +5 | 需心学已出现（`lixue_xinxue_active`）且未成实学 |
| 用夏变夷 | 虔诚 −50，弹 `lixue.4` 转接壤省份 | 虔诚 ≥ 75 |
| 夷夏归一 | 虔诚 +50，弹 `lixue.3` 选合流目标 | 虔诚 ≤ −75 |
| Mod 介绍 | 弹 `lixue.64`（设计理由 / 游戏机制两段） | 无 |
| 平衡：原版（最低自治度 +25%） | 恢复原版惩罚 | 无 |
| 平衡：加重（最低自治度 +40%） | 加重惩罚 | 无 |

- 关键点：**「用夏变夷」「夷夏归一」是常态决议**（2026-11-13 起），不再是到阈值才冒出来的临时卡；
  门槛写在 `allow` 里，所以卡一直在、不可点时是灰的。
- 控制台备料：`add_adm_power 200`。

### T4 开局事件

- 开局（1444.11.11）应当弹 `lixue_sw.1`「讨伐麓川」二选一（挂在 `on_startup`）。
- `lixue.1` 也在 `on_startup` 上跑一次（隐藏），作用是先把 `lixue_rigidity`、`lixue_yishi`、
  `lixue_qiancheng`、`lixue_gewu_count` 四个变量写初值，否则决议 tooltip 会读空。
- 若 `lixue_jing_chosen` 还没有，`lixue.1` 会接着弹 `lixue.5`（择本朝所尊之经）。

### T5 年度 / 月度结算

| 事件 | 频率 | 看什么 |
|---|---|---|
| `lixue.1` | 每年（`on_yearly_pulse_2`）+ 开局一次 | 僵化 40 → 每年 +1，上限 120；档位修正随 `lixue_yishi` 刷新；融合倒计时 −1 |
| `lixue.2` | 每月 | 僵化 ≥100 每月 2% 概率弹 `lixue.10`；≥120 必弹 |
| `lixue.62` | 每月 | 虔诚按档位 ±1…±3 摆动（中庸翻倍），夹在 ±100 |

- 读数值只走决议：理学状态 → 选项 a 看僵化；选项 b → `lixue.41` 看意识形态与所尊之经。
- 手验：`event lixue.1` 连点两次，僵化应从 40 涨到 42（第一次初始化，第二次 +1）。

### T6 择经与换君主

- `event lixue.5` → 六个个人主神（春秋 / 礼 / 书 / 诗 / 易 / 无所偏私）任选一。
- 尊春秋每年 `lixue_yishi` +1，尊礼每年 −1，其余四条中性（代码在 `lixue.1` 的 immediate 段）。
- **效果核对（2026-11-13 定值 v3，D-0035）**：选春秋后，面板与 `country_modifier` 应显示
  「索地战争分数 −5%」「传教强度 +1%」，**不应再出现造核**；改选礼后应显示
  「造核花费 −5%」「全国叛乱 −1」「异教/异端容忍 +1」。
  判定口径：**宽容减造核、排他减战争分数，两者不许同挂一经**（`AGENTS.md` §10.2）。
- 换君主后（`on_new_monarch`）应把上次选的经重新挂上；玩家另选新的之后不该被拽回旧的。

### T7 心学 → 灾难 → 四选一

1. `event lixue.10`：心学登场（会改一个省的宗教 + 立宗教中心），置 `lixue_xinxue_appeared`。
   **测前先存盘**。
2. 灾难「理在何方」出现在灾难面板需要同时满足：心学已出现 + 宗教统一度 < 0.75 + 无其它灾难。
   直接 `event lixue.12` 只测四选一，不会把灾难挂上面板。
3. `lixue.12` 的选项是**按条件显示**的：格物 <10 只有「言之有理」；经学没出现就没有「返于注疏」；
   格物 ≥20 才有「理学正道」。想看全，先 `event lixue.30` 几次把格物堆到 20。

### T8 合流倒计时

- `event lixue.3` 选一个目标 → 置 `lixue_fusing` 与 `lixue_fuse_left`（3 / 10 / 20 / 40 / 200 年，按档位）。
- 每年 `lixue.1` 里 −1；归零才真正 `add_harmonized_religion` 并弹 `lixue.50`–`lixue.55`（按目标宗教）。
- 进度在两处能看：决议「夷夏归一」的 tooltip、理学状态 → 选项 c（`lixue.65`）。
- 档位说明里的「民心 ±N/月」随主神变：尊「不偏不移」时，华夷有别档应显示 **+2**（读 `lixue_qiancheng_mag`），未尊则为 +1。

### T9 西南链（任务 4 条 + 事件 3 个）

| 任务 | series / position | 完成条件（代码） |
|---|---|---|
| 四讨麓川 | `lixue_sw_col2` / 1 | 与麓川（MMA）交战 |
| 石烂江枯 | `lixue_sw_col1` / 2 | 战争中分数 ≥99 且占住麓川首都 |
| 安抚缅甸 | `lixue_sw_col2` / 2 | 缅甸区域诸国皆为属国或好感 ≥150 |
| 三宣六慰 | `lixue_sw_col2` / 3 | 石烂江枯 + 安抚缅甸均完成，且明陆军 ≥100k 多于任何一国 |

- 面板应有**两列**（列 = series 的 `slot`，col1 → slot 1、col2 → slot 2），窗口宽度 1544。
- `lixue_sw.2`（经营云南，三选项）在石烂江枯完成后触发；选 c 会连带 `lixue_sw.3`。
- 手验：`event lixue_sw.2` / `event lixue_sw.3`。

### T10 存读档

- 存盘 → 退主菜单 → 读档，检查：`lixue_yishi`、`lixue_qiancheng`、`lixue_rigidity`、`lixue_fuse_left`、
  所尊之经、各冷却 flag 是否都在。

> 变量丢了 = 写变量和读变量的名字不一致；flag 丢了 = `set_country_flag` 与 `has_country_flag` 名字不一致。

---

## 3 记录方式

- 截图：宗教面板、决议列表、任务面板、`lixue.63` 三个选项、`lixue.12` 弹窗。
- 文字：每项写「通过 / 不通过 / 现象」，不通过时贴 `error.log` 对应行。
- 结果回填本文件 §4，并同步 `PROGRESS.md` 的卡点。

---

## 4 结果（待填）

| 项 | 结果 | 备注 |
|---|---|---|
| T1 启动层 | | |
| T2 宗教面板 | | |
| T3 决议 | | |
| T4 开局事件 | | |
| T5 年度/月度结算 | | |
| T6 择经与换君主 | | |
| T7 心学→灾难 | | |
| T8 合流倒计时 | | |
| T9 西南链 | | |
| T10 存读档 | | |

---

## 5 已知会看到、但不是问题的现象

| 现象 | 原因 |
|---|---|
| 事件弹窗左侧空白 | 部分事件没写 `picture`，见 `PROGRESS.md` §13 |
| 新省城市名显示拼音（Huangzhou） | `capital` 不走本地化，见 `PROGRESS.md` §13 |
| 任务面板有 3 条 `transparencecheck` 解析提示 | 已记在 `PROGRESS.md` §13，面板实测可用 |
| 日志里几万行字体/图片报错 | 原版 + 汉化的固有噪音，与 mod 无关 |
| `lixue.41` 里「首都在顺天府」读着别扭 | `capital_scope` 在 tooltip 里固定填 ROOT 首都，是渲染行为，条件本身是对的 |
