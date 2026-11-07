# 事件 ID 表（测试用）

> 我们自己的事件全部在 `mod/events/zz_lixue_yearly.txt`，命名空间 `lixue`，数量 21 个（14 个 id）。
> 控制台直接：`event lixue.10`。**控制台要先开 debug 模式**（启动器 → 游戏 → 启用调试模式），否则不认。
> 触发方式栏写「隐藏」的，是挂在 `on_actions` 上的后台事件，不需要手动触发。

## 核心链路

| ID | 标题 | 触发 | 做什么 | 测试命令 |
|---|---|---|---|---|
| `lixue.1` | 岁计 | 隐藏，`on_yearly_pulse_2` + `on_startup` | 年度结算：僵化 +1、乙轴漂移、华夷刷新、未择经则弹 `lixue.5`、格物 ≥20 弹 `lixue.21` | `event lixue.1` |
| `lixue.2` | 岁计 | 隐藏，`on_monthly_pulse` | 每月：僵化 ≥120 必发心学、≥100 每月 2% 掷骰；并按意识形态档位增减虔诚（−1 / −0.5 / ∓0.1 / +0.5 / +1 点） | `event lixue.2` |
| `lixue.10` | 心学 | 僵化达标，由 `lixue.2` 调起 | `enable_religion = xinxue`、转一个省份为心学、加宗教中心、置全局 flag（**第二时代条件**）、置 `lixue_xinxue_active` | `event lixue.10` |
| `lixue.20` | 经学复起 | MTTH 120 月，需 `lixue_xinxue_active` | `enable_religion = jingxue`、转一个省份为经学；可选「从经学」（转国教）或「仍主心学」 | `event lixue.20` |
| `lixue.30` | 格物之议 | MTTH 60 月，未走格物学 | 实测：−50 行政点、僵化 −3、格物值 +1；或守经：僵化 +2 | `event lixue.30` |
| `lixue.31` | 尝试 | MTTH 60 月，心学出现前 | 格物值 +1（零星积累） | `event lixue.31` |
| `lixue.21` | 实学 | 格物值 ≥20（`lixue.1` 检查） | 置 `lixue_gewuxue`、挂 `lixue_shixue` 永久修正 | `event lixue.21` |

## 灾难「理在何方」

| ID | 标题 | 触发 | 做什么 | 测试命令 |
|---|---|---|---|---|
| `lixue.12` | 理在何方 | 灾难 `on_start` | 四选一：言之有理（转心学）／返于注疏（需经学已现，转经学）／异端学说（实学 ≥10）／理学正道（实学 ≥20） | `event lixue.12` |
| `lixue.11` | 士林之争 | 灾难期间月度 `random_events`（权重 10） | 弹压：−1 稳定、僵化 −3；放任：僵化 +2 | `event lixue.11` |
| `lixue.19` | 学术既定 | 灾难 `on_end` | 清 `lixue_disaster_active`、置 `had_lixue_li` | `event lixue.19` |

## 经学与华夷

| ID | 标题 | 触发 | 做什么 | 测试命令 |
|---|---|---|---|---|
| `lixue.5` | 本朝经学 | 开局未择经时由 `lixue.1` 触发 | 六经择一，`set_religious_school` | `event lixue.5` |
| `lixue.6` | 重尊经学 | 决议「重定经学」触发 | 重新择经；决议 10 年冷却 | `event lixue.6` |
| `lixue.3` | 夷夏归一 | 虔诚 ≤ −0.75，年度，5 年冷却 | 选一个境内未合流的宗教开始合流：置目标 flag + 按意识形态档位写入所需年数（3/10/20/27/33） | `event lixue.3` |
| `lixue.50`–`lixue.55` | 合流既成 | 倒计时归零，由 `lixue.1` → `lixue_tick_fuse` 触发 | 真正 `add_harmonized_religion`（佛/大乘/神道/泛灵/印度/逊尼），并清 flag | `event lixue.50` |
| `lixue.4` | 用夏变夷 | 虔诚 ≥ 0.75，年度；也可由决议「用夏变夷」手动触发 | −50 虔诚，转 10 个接壤省份（`owned_by = root` 判定邻省属本国） | `event lixue.4` |
| `lixue.41` | 华夷偏向 | 决议「华夷偏向」触发 | 按意识形态档位显示区间、融合年数、转教省数、修正；列出所尊之经与已合流之教 | `event lixue.41` |

## 测试专用（不是正式内容，测完可删）

| ID | 标题 | 触发 | 做什么 | 测试命令 |
|---|---|---|---|---|
| `lixue_test.1` | 空 | 控制台 | 选项一 +100 虔诚，选项二 −100 虔诚 | `event lixue_test.1` |

- 文件：`mod/events/zz_lixue_test.txt`，独立 namespace `lixue_test`，不影响正式事件。
- `add_piety = 1.0` 就是 +100 点（项目里 0.01 = 1 点），上限 ±1.0。
- 测完连同 localisation 里 `lixue_test.*` 四条一起删。

## 测的时候注意

1. `lixue.12` 的四个选项是**按条件显示**的：实学 <10 只有「言之有理」；经学没出现就没有「返于注疏」。想看全部选项，先 `event lixue.30` 几次把格物值堆到 20。
2. `lixue.10` 会**改一个省份的宗教**并加宗教中心，测前建议存盘。
3. 时代只看 `lixue_xinxue_appeared` 这个全局 flag（`lixue.10` 置），不再看 `is_religion_enabled`——自定义宗教开局就是 enabled，会误触发。
4. 灾难要出现在面板需要：心学已出现 + 统一度 < 0.75 + 无其它灾难；直接 `event lixue.12` 只测四选一，不会挂面板。
