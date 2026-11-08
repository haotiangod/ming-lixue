# 引擎事实台账

> 只记**当场 grep 到、带文件行号**的原版事实。规则见 `../AGENTS.md` §10。
> 用途：下结论前先查这里；这里没有的，就是没核过，不许当依据。
> 出处路径相对于游戏根目录 `Europa Universalis IV/`。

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
| `confucianism` / `xinxue` / `jingxue` 三个宗教块都没有 `personal_deity` | `mod/common/religions/00_religion.txt`（本仓库） | 所以 `personal_deities/zz_lixue_jing.txt` 目前不生效 |
| 原版**没有**任何宗教同时写 `uses_harmony` 与 `uses_piety` | `common/religions/00_religion.txt`：`uses_harmony` 全文 1 处（`confucianism`），`uses_piety` 3 处（伊斯兰三派），无交集 | 我们三个教都同时写了两个 |
| 同时写两者时，宗教面板显示的是 **piety 界面**（「宣告信仰」「向神秘主义倾斜」），harmony 的融合入口不出现 | 实证：用户 2026-11-08 03:27 游戏截图（理学、虔诚 95%、tooltip 为「宣告信仰」） | 观察到的是「piety 在、融合不在」。是否两者天然互斥，未做对照实验（去掉 `uses_piety` 后融合是否回来，未验） |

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
