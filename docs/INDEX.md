# 文档地图

> 找不到东西时看这一页。这里只有导航和现状，不重复细节。
>
> **入口顺序**：`AUTHORITY.md`（用户原话，唯一依据）→ `AGENTS.md`（项目约束）→ 本页 → `product.md`。

## 0 先认清一件事

`blueprint.md`、`spec-*.md`、`design.md` 里的设计**全部是 AI 建议，用户未确认**。用户真正说过的话只有 `AUTHORITY.md` 里那些。

2026-11-06 发生过一次事故：AI 把用户说的「终局弄了几个不同路线」写成「五种终局」，自己起名、自己编分期，下一轮又把自己写的内容当成「用户已定」继续设计。现在的规矩见 `AGENTS.md` §3–§4。

## 1 三十秒

**做什么**：**重做一个王朝**——1444 年的明朝 `[用户 11-06 20:42]`。

**理学是世界观底座，宗教只是其中一块。** 不是宗教 mod `[用户 20:42]`。

**范围**：任务树（内政／外交／军事／经济）`[用户 22:22]`、开局争议（两都／治河／继承／土木）`[用户 00:48]`、边疆（三宣六慰／越南／帖木儿）`[用户 00:58]`、经学与宗教、灾难「祭如在」、终局路线（**数目未定**）`[用户 20:12]`。怎么分块编号是 AI 的分法 `[AI 结构]`，见 `product.md` §1–§2。

**时间窗（硬约束）**：核心机制 1540 前必须可完成，精华 1560 前，细枝末节 1600 后可放 `[用户 11-07]`。见 `PRINCIPLES.md` §4。

**现在在哪**（2026-11-07 23:30）：宗教已推进到**三派**（理学 `confucianism` / 心学 `xinxue` / 经学 `jingxue`）+ 灾难「理在何方」+ 第二时代条件 + 实学 buff。**v0.1.3 之后没有一次实跑**，下面 §2 的「已实现」全部只过了 `lint`，不等于跑通。

**下一步**：进游戏验 §2 的「未验证」清单；验完再谈内容。

**旧说法作废**：README 里「三派学说已做／轴 C 未做／宗教只做了一半」是 v0.1.3 的旧话，三派学说代码已删，轴 C（理学形态）已用三宗教 + 灾难实现。

## 2 现状快照（2026-11-07 23:30 清点）

### 已写进代码，未实跑

| 模块 | 文件 | 说明 |
|---|---|---|
| 宗教改名「理学」 | `localisation/replace/zzzz_lixue_override_l_english.yml` | v0.1.2 已见效果 |
| 三宗教：理学 / 心学 / 经学 | `common/religions/00_religion.txt`（整份覆盖，`lixue_group` 内） | 心学 `xinxue`、经学 `jingxue` 各自有国家修正、`uses_harmony`、`uses_piety`、互转 |
| 宗教图标「理」「心」「经」 | `gfx/interface/icon_religion*.dds` + `interface/countryview.gfx`、`ledger.gfx` | 图集 29 → 32 帧；两份 gfx 覆盖只为把 `noOfFrames` 改 32，**必须无 BOM**（见 `AI-ERRORS.md` E07） |
| 华夷五档（甲轴） | `decisions/zz_lixue_schools_decisions.txt` 的 `lixue_huayi` + `event_modifiers/zz_lixue_guoshi.txt` | 决议可查，档位由虔诚值驱动 |
| 用夏变夷账本（乙轴） | `common/scripted_effects/zz_lixue_effects.txt` + `events/zz_lixue_yearly.txt` | 每年 ±1（`[AI 数值]`） |
| 经学七项（所尊之经） | `decisions/` 的 `lixue_change_jing` + `events/` 的 `lixue.5`/`lixue.6` | 十年冷却 |
| 理学僵化 | `events/zz_lixue_yearly.txt`（`lixue.1`） | 开局 40，每年 +1，上限 120（按用户 22:01 规则算） |
| 心学出现 | `lixue.2`（月度掷骰）→ `lixue.10` | 僵化 ≥100 每月 2%，≥120 必发；`enable_religion = xinxue` + 转省份 + `add_reform_center` |
| 灾难「理在何方」 | `common/disasters/zz_lixue_disasters.txt` | 照原版 `religious_turmoil` 结构逐字改写，见文件头对照 |
| 灾难四选一 | `events/` 的 `lixue.12` | 言之有理（转心学）／返于注疏（需经学已现，转经学）／异端学说（实学 ≥10）／理学正道（实学 ≥20） |
| 经学出现 | `lixue.20`，MTTH 120 月 | 出现时转一个省份 + `enable_religion = jingxue` |
| 实学（不是宗教） | `lixue.21` + `event_modifiers/zz_lixue_paths.txt` | 格物值 ≥20 挂 `lixue_shixue` 永久修正 |
| 第二时代条件 | `common/ages/00_default.txt`（整份覆盖） | `age_of_reformation` 的 `can_start` 加 `is_religion_enabled = xinxue` / `has_global_flag = lixue_xinxue_appeared`；**无年份门槛** |
| 决议四条 | `decisions/zz_lixue_schools_decisions.txt` | 查僵化／查华夷／重定经学／加强向外探索 |
| 清空原版中国任务树 | `missions/Chinese_Missions.txt`、`DOM_Chinese_Missions.txt` | 未验证 |
| 中文显示 | 汉化 mod 三字节位图编码，`tools/eu4_loc.py` 生成 | 已见效果 |

### 死代码 / 待清（发现但没动）

| 项 | 位置 | 状态 |
|---|---|---|
| 个人神祇 | `common/personal_deities/zz_lixue_jing.txt` | 儒教已无 `personal_deity = yes`，此文件不生效 |
| `docs/design.md` | — | 自标「已过时，仅存档」 |

### 文档与代码的偏差（以代码为准）

| 文档 | 偏差 |
|---|---|
| `README.md`「儒家学说（已做）三派互斥」「轴 C 未做」 | 三派学说代码已删；轴 C 已由三宗教 + 灾难实现 |
| `README.md`「目录」里的 `decisions/` 三条 | 现在是四条（加了「加强向外探索」） |
| `PROGRESS.md`（02:33） | 停在「宗教还没动工」，实际已到灾难与三宗教 |
| `docs/pitfalls.md` | 缺 E01–E10，见 `AI-ERRORS.md` |

## 3 该读哪份

| 你想干什么 | 读这份 |
|---|---|
| 知道用户到底说过什么（唯一依据） | `AUTHORITY.md` |
| **看现在做到哪、卡在哪、下一步** | **`PROGRESS.md`** |
| 知道这个 mod 是什么、凭什么判断合格 | `PRINCIPLES.md` |
| 想知道东西都放在哪、骨架长什么样 | `STRUCTURE.md` |
| 查后期要做什么、史料查到哪 | `BACKLOG.md` |
| 知道某个决定为什么这么定 | `decisions/` |
| 知道怎么合作、怎么交接 | `../CONTRIBUTING.md` |
| 查原版代码 / 别的 mod 怎么做的 / 史料 | `../ref/` |
| 知道这 mod 到底想做什么 | `product.md` |
| 看设计全貌 | `blueprint.md` |
| 知道先做什么后做什么 | `roadmap.md` |
| 动手写代码 | `PROJECT_RULES.md`（必读）→ 对应 `spec-*.md` |
| 查某条设计的史实依据 | `history.md` |
| 查原版数值/公式 | `eu4-numbers.md` |
| 查能改哪些原版文件 | `eu4-interfaces.md` |
| 避免重踩坑 | `pitfalls.md`、`experiments/log.md` |
| 查自己的事件 ID / 控制台测试命令 | `EVENTS.md` |
| 查引擎／原版事实（带文件行号） | `ENGINE-FACTS.md` |
| 改省份发展度／新增省份 | `spec-provinces.md`（含 5 个参考 mod 的对比数据） |
| 看 AI 犯过的错（案例+自查） | `AI-ERRORS.md` |
| 交接给别人 | `handover.md` |
| 装和测 | `install.md` |

## 4 第一步在哪

> **先看清一件事**：下面的第一步是**宗教**，但它只是 Ⅳ 世界观底层里的一块，不是整个 mod。之所以先动它，见 `product.md` §5。这一步做完，接着按 `roadmap.md` §5 往 Ⅰ（任务树）、Ⅱ（开局争议）、Ⅲ（边疆）推。

### 第 0 步｜先验证已有的（10 分钟，必须做）

v0.1.3 有两件事没在游戏里看过：

1. 任务面板是否真的空了（原版 17 个 series 应对大明全部关闭）
2. 宗教面板的国教修正里是否多了一条 `+1 本国宗教容忍`（证明整份覆盖已生效）

**验收**：两条都成立 → 覆盖链路可用，可以往上写。任一条不成立 → 先修链路，别急着加内容。

### 第 1 步｜宗教重写第一刀（P0）

把「我们改原版」变成「我们定义这个宗教」。三件事，都在 `tools/make_religion.py` 里改：

| 动作 | 说明 |
|---|---|
| 写自己的 `country` 块 | 现在 `confucianism` 的国教修正是原版的，换成我们的五项（方向待定，数值由你调） |
| 重写 harmony 档位效果 | 覆盖 `static_modifiers` 的 `low_harmony` / `high_harmony`，让惩罚接近零、收益改成理学语义 |
| 让 B 轴驱动和谐度 | 年度事件里把 `lixue_yongxia` 同步到和谐度，而不是原版的 ±0.25/年 |

**验收**：宗教面板里国教修正全是新条目；和谐度 tooltip 不再是原版「一年 +1 腐败」；乙轴变化时和谐条跟着动。

**不做**：这一刀不碰任务、不碰灾难、不碰终局。先把「这个宗教是我们定义的」坐实。

### 第 2 步｜春秋最小版（P1，练手）

一个任务 → 一次事件 → 四个选项（守胡传 / 归左氏 / 归公羊 / 归谷梁）→ 各自一个永久修正（其中公羊推甲轴 +1）。

**验收**：任务能挂上（slot 不冲突）、事件能触发、修正不互斥残留、甲轴真的动了。

规格在 `spec-module-01-classics.md`，注意它写的「三选一」已过时，按 `spec-classics.md` §1 的四选项走。

## 5 工作流（每轮都走）

```
读对应 spec → 写/改代码 → python tools/lint.py
  → bash tools/install.sh → 进游戏按清单验
  → 改对应文档（spec 必须同步） → commit（写清改了什么/为什么/怎么验的）
```

**规矩**：没在游戏里跑过的，commit 里必须写「未实跑」。文档落后于代码等于没写。

## 6 规范摘要（完整版在 `PROJECT_RULES.md`）

1. 状态切换只走 `scripted_effects`，决议/事件里不许直接 `add_country_modifier`
2. `on_actions` 只用原版预留空槽（`on_yearly_pulse_2`–`_5`）
3. 必须整份覆盖的原版文件，一律用生成脚本维护，不手改；每条登记进 `overrides.md`
4. 判断脚本对不对：`git diff` 原版与生成文件，差异只应有我们想改的那几行
5. 本地化 `.yml` 必须 UTF-8 带 BOM；中文是三字节位图字体编码，不能在编辑器里直接打
6. 前缀统一 `lixue_`，文件名 `zz_` 开头（保证排在其他 mod 之后）

## 7 这份文档什么时候改

- 有模块从「只有规格」变成「已跑通」→ 改 §2
- 第一步做完了 → 改 §4，把下一步顶上来
- 新增了 spec 文件 → 补进 §3 的表
