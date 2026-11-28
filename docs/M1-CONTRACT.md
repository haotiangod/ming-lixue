# M1 开工契约（100 节点 / 10 包 / 3 波）

> 状态：草案。包表、文件、分支、波次已定；slot 与最终列位待波 1 合并时定稿。
> 依据：`ref/mission-forge/mng-draft-2026-11-20b/`（100 节点 / 103 边）。
> 已实现 11（北线 7 ＋ 西南 4），待写 **89**。

## 1 三层单位

| 单位 | 定义 | 数量 |
|---|---|---|
| **工包** | 一次合并的边界：同一批文件、同一列位、同一分支、同一份契约 | 10 |
| **波** | 同时开工的工包集合；波内并行，波间合并／实测 | 3 |
| **工作树** | 一个检出目录 ＋ 一个分支；写手的物理隔离 | 5（main ＋ 4） |

工包数 ≠ AI 数。10 个包对应 10 个分支、10 次合并；同一时间最多 4 个包在写，因此 4 个写手、4 个工作树（另加收口 1 个）。

## 2 包表

**2026-11-23 流程变更（用户定）**：拓扑骨架已由主程序从参考包原样画进
`src/missions/missions/zz_lixue_missions_forge.txt`（100 节点 / 10 列 / 5 分支组），
写手不再新建 10 个任务文件，而是在这个共享模块里**只填三样**：
① 替换 icon（从原版 963 个 `mission_*` 里选，不自起）；
② 填 `<forge id>_title` / `_desc` 到 `_local/zz_forge_l_english.yml`（明文源）；
③ 按用户给的条件/效果填 `trigger` / `effect`（字段名必须是引擎认的，见 AI-PROMPTS【字段名铁律】）。
`series/slot/position/required_missions/节点 id/branch potential/节点归属` 由主程序维护，写手不改。

下表保留包的划分与分支号段，任务文件列统一改为共享模块；事件/loc 前缀保留各线命名空间。

| 包 | 待写 | 任务文件（2026-11-23 起共享） | 分支 | 事件号段 | loc 文件 |
|---|---|---|---|---|---|
| P1 河漕＋养老 | 15 | `zz_lixue_missions_forge.txt`（共享） | `feat/p1-canal` | `lixue_canal.*` | `_local/zz_forge_l_english.yml`（共享，键按 `<forge id>`） |
| P2 北疆＋西陲＋河套 | 10 | 同上 | `feat/p2-north` | `lixue_north.*` | 同上 |
| P3 理学 | 10 | 同上 | `feat/p3-daoxue` | `lixue_daoxue.*` | 同上 |
| P4 军制 | 5 | 同上 | `feat/p4-junzhi` | `lixue_junzhi.*` | 同上 |
| P5 内政＋宗室 | 10 | 同上 | `feat/p5-court` | `lixue_court.*` | 同上 |
| P6 海外 | 10 | 同上 | `feat/p6-sea` | `lixue_sea.*` | 同上 |
| P7 财赋 | 8 | 同上 | `feat/p7-fiscal` | `lixue_fiscal.*` | 同上 |
| P8 科举 | 4 | 同上 | `feat/p8-keju` | `lixue_keju.*` | 同上 |
| P9 礼制＋国本 | 9 | 同上 | `feat/p9-rite` | `lixue_rite.*` | 同上 |
| P10 东北＋日本 | 8 | 同上 | `feat/p10-northeast` | `lixue_northeast.*` | 同上 |

## 3 类型 → 树（固定）

你按类型给条件，每类固定写手树；军事已拆两组，各占一树：

| 类型·组 | 线（默认顺序） | 树 | 分支（按顺序换） |
|---|---|---|---|
| 军事·北 | P2 北疆（含西陲、河套）→ P6 海外 | `../ml-b` | `feat/p2-north` → `feat/p6-sea` |
| 军事·东北 | P10 东北·日本 | `../ml-e` | `feat/p10-northeast` |
| 内政 | P1 河漕 → P5 内政 → P7 财赋 → P8 科举 | `../ml-a` | `feat/p1-canal` → `feat/p5-court` → `feat/p7-fiscal` → `feat/p8-keju` |
| 思想 | P3 理学 → P9 礼制·国本 | `../ml-c` | `feat/p3-daoxue` → `feat/p9-rite` |
| 军制 | P4 军制 | `../ml-d` | `feat/p4-junzhi` |

> 2026-11-28：P2 北疆已收口，`ml-b` / `feat/p2-north` 已删除；本节保留为 M1 开工契约原文，需要重开北疆时从 main 重建。

五组合计 89 节点：军事·北 20、军事·东北 8、内政 37、思想 19、军制 5。

**命名按线不按类型**：军事拆两个 AI 时叫 `AI-北疆` 与 `AI-东北`；两个都叫「军事AI」就无法区分谁写哪个文件。提示词见 `docs/AI-PROMPTS.md`。

**积压时由收口借树**：军制只有 5 个节点，写完后 `ml-d` 接内政类的 P7 财赋、P8 科举；你仍按类型交条件，不需要知道换到了哪棵树。借树只在收口内部发生，分支按上表。

**并发是 5 个写手**：同波 5 包约 8,500 行 diff，比 4 包多约 1,500 行评审。评审跟不上就退回 4 包，把东北并回 `ml-b`。

**一类拆两个 AI 时按线命名**：军事 28 节点可拆成 `AI-北疆`（P2，10 节点）与 `AI-东北`（P10 8 节点＋P4 军制 5 节点）；两个 AI 都叫「军事AI」时无法区分谁写哪个文件。命名按线，包与分支不变，不需要新机制。提示词见 `docs/AI-PROMPTS.md`。

**波次只决定合并，不决定你给什么**：3 波是合并与实测的分批，你先给哪类，哪类先合。

| 波 | 合并的包 | 前提 |
|---|---|---|
| 1 | P1、P2、P3、P4 | 契约冻结、4 个工作树建好 |
| 2 | P6、P9、P5 | P1、P3 已进 main |
| 3 | P7、P10、P8 | 无跨波依赖 |

### 3.1 工作树怎么用

- **一树一线**：一个工作树同一时间只挂一个分支。换线先换分支，不建新目录：

  ```bash
  git -C ../ml-a checkout -B feat/p7-fiscal main
  ```

- **对号入座**：树默认挂哪条线见上表；要写别的线，先换上那条线的分支，再交条件。同一棵树不能同时挂两条线。

- **契约与拓扑从主目录读**：四个写手树都基于 `1dcb52b`，未包含尚未提交的 `docs/M1-CONTRACT.md` 与 `ref/mission-forge/mng-draft-2026-11-20b/`。写手用主目录绝对路径：

  ```text
  C:/Users/MI/Desktop/eu4mod本地/ming-lixue/docs/M1-CONTRACT.md
  C:/Users/MI/Desktop/eu4mod本地/ming-lixue/ref/mission-forge/mng-draft-2026-11-20b/project.eu4tree.json
  ```

- **主树不写业务代码**：`ming-lixue` 只做收口——冻契约、验骨架、合并、实测、台账；唯一挂 `.mod`、唯一进游戏。

## 4 你按线给条件，包由我切

### 4.1 单位是线，不是包

你按「一条线」给，一次一条，写完一条再给下一条。包是合并单位，由我切，不用你算。

线 → 包目前一一对应：

| 你给的线 | 包 | 节点 | 分支 |
|---|---|---|---|
| 河漕（含养老） | P1 | 15 | `feat/p1-canal` |
| 北疆（含西陲、河套） | P2 | 10 | `feat/p2-north` |
| 理学 | P3 | 10 | `feat/p3-daoxue` |
| 军制 | P4 | 5 | `feat/p4-junzhi` |
| 内政（含宗室） | P5 | 10 | `feat/p5-court` |
| 海外 | P6 | 10 | `feat/p6-sea` |
| 财赋 | P7 | 8 | `feat/p7-fiscal` |
| 科举 | P8 | 4 | `feat/p8-keju` |
| 礼制（含国本） | P9 | 9 | `feat/p9-rite` |
| 东北·日本 | P10 | 8 | `feat/p10-northeast` |

唯一的拆包例外：若你把「征服」当成一条线（北疆＋东北，共 18 节点）一次给完，我拆成 P2、P10 两个包、两次合并；你仍是一次给完，不用分两批。

### 4.2 顺序：不需要

- 先给哪条，哪条就顶进当前波；被顶掉的顺延，不挡你。
- 唯一的硬约束是「同一批文件不能同时两个写手写」。10 条线各建新文件，互不重叠，所以任意顺序都可。
- 只有两处跨线前置：南洋前哨（P6）要 疏通珠江（P1），重塑道统（P9）要 本朝做注（P3）。这两个 id 已在 §5 冻结，所以先给 P6、P9 也能写，只是合并排在 P1、P3 之后。

### 4.3 一次给多少

| 你给 | 我做什么 |
|---|---|
| 1 条线全量（4–15 节点） | 1 个写手、1 个分支，写完合并一次 |
| 2–4 条线 | 2–4 个写手同时开工；这是并发的自然上限 |
| 先给 1 个节点 | 做骨架提交，进游戏验列，通过再给其余 |

「并发上限 4」指的是同时有 4 条线在写手手里，不是要你一次交 4 条。

### 4.4 节点格式

每个节点一段，固定五项：

```text
【军制 / 清查卫所】
前置：无（起点）
条件：军屯省份 80% 建有粮仓；国库 ≥ 300
效果：人力 +10%（永久）；陆军维护 −5%
备注：卫所 5600 人一卫，军户世袭屯田
```

写手在**已画好的节点块**里只填三样（`series/slot/position/required_missions/id` 保持主程序原样）：

```text
forge_task_xxx = {              # id / position / required_missions 不动
    icon = mission_<选一个原版图标>          # ① 替换图片（原版 963 个 mission_* 里选）
    ...
    trigger = { ... }           # ③ 条件：按上面「条件」段转成引擎认的 trigger
    effect = {
        add_country_modifier = { name = lixue_junzhi_qingcha duration = -1 }
    }
}
# ② 文本描写：_local/zz_forge_l_english.yml 里填 forge_task_xxx_title / _desc（明文）
```

要求：

- ① icon 从原版已有图标选（见 `gfx/interface/mission_icons` 与原版 missions 里的 `icon = mission_*`），不自起名字。
- ② 文本描写写明文中文到 loc 源，由 build_loc 编码；不要直接写已编码字节（会二次编码乱码）。
- ③ 「条件」写成可判定的国家状态（省份数、建筑、国库、军队、关系、战争分）；「效果」写成修正或一次性数值；永久修正标「永久」，限时的标年数。
- 字段名必须是引擎认的：`add_dip_power`（非 add_dip）、`add_opinion` 用 modifier、`add_trust = { who value }`、`every_owned_province`（非 all_province）。写完看 error.log。
- 没有把握的条件写成「待定」，不收进提交；用户没给效果的节点保持原样。
- 一条线不必一次给全；写完一个节点验一次 error.log 再给其余。

## 5 编号与文件规则

- 任务 id：`lixue_<线>_<slug>`，由写手起，起完报收口登记；同包内不得重名。
- 两条跨包边先冻结 id：
  - `lixue_canal_shutongzhujiang`（疏通珠江，P1）
  - `lixue_daoxue_benchao_zuozhu`（本朝做注，P3）
- 事件只写 `lixue_<线>.1–99`；先占号，再写。
- loc 只写本线文件，不往别人的 yml 里加键。
- 新文件必须登记 `data/modules.json`，否则 `build_module` 不会拷到 `mod/`。

### 5.1 跨区调用（要动别人系统的 buff）

判据只有一句：**这个键、这个动作的「定义」在谁的文件里。** 规则全文见 `docs/PARALLEL-WORK.md` §3.5，单据收件箱是 `docs/IFACE-REQUESTS.md`。

| 情况 | 做法 | 例子 |
|---|---|---|
| **甲** 键与修正都在自己文件 | 直接写，不填单 | 任务给「+10% 人力」→ 本线 `event_modifiers` 里定义 `lixue_<线>_*` |
| **乙** 定义方已封装成动作 | 写一行调用，不必知道内部键名 | `lixue_upgrade_jing = yes`（升级所尊之经） |
| **丙** 定义方有变量／修正但没封装 | 填六行单，键名由定义方定，自己只写引用 | 「融合年数 −5」「意识形态推到某档」 |
| **丁** 只对已有变量做加减、不改定义 | 可直接写 `change_variable`；变量名登记在本节，面板用人话 | 西南线 `lixue_yishi_max` +5（`src/court/events/zz_lixue_southwest.txt:131-134`） |

**收口不代写业务 buff。** 主树只做四件事：新增变量、改变量的范围或初值、把跨系统动作封装成 `scripted_effect`、仲裁键名。任务线自己该给的数值仍由任务线写，否则出问题没有 owner。

#### 可调动作（定义在 `src/religion/common/scripted_effects/zz_lixue_effects.txt`）

| 动作 | 作用 |
|---|---|
| `lixue_upgrade_jing` | 把当前所尊之经换成进阶版，每经一阶，flag 防重复 |
| `lixue_sync_jing_upgrades` | 换尊别的经再换回时，同步回进阶版 |
| `lixue_update_huayi` | 重算华夷观 |
| `lixue_clamp_yishi` | 把 `lixue_yishi` 夹回上下限内 |
| `lixue_yishi_cap_init` | 初始化意识形态上下限 |
| `lixue_set_fuse_years` | 直接设融合年数 |
| `lixue_set_qiancheng_mag` | 设前程幅度 |
| `lixue_drift_qiancheng` | 前程推移 |
| `lixue_update_qiancheng` | 更新前程 |
| `lixue_tick_fuse` | 融合计时 |
| `lixue_convert_one` / `lixue_convert_tier` | 改宗（单个／整档） |
| `lixue_sync_he_provinces` | 同步已合流省份的镜像宗教 |

#### 可读写的变量

| 变量 | 含义 | 默认 | 全库出现 |
|---|---|---|---|
| `lixue_yishi` | 华夷观当前值 | 0 | 102 处 |
| `lixue_yishi_max` | 意识形态上限 | 30 | 19 处 |
| `lixue_yishi_min` | 意识形态下限 | −30 | 18 处 |
| `lixue_fuse_left` | 含义见定义处 | — | 60 处 |
| `lixue_qiancheng` | 含义见定义处 | — | 22 处 |
| `lixue_qiancheng_mag` | 含义见定义处 | — | 12 处 |
| `lixue_rigidity` | 含义见定义处 | — | 10 处 |
| `lixue_gewu_count` | 含义见定义处 | — | 7 处 |

上下限的默认值来自 `src/court/events/zz_lixue_test.txt:25-26` 的注释；写之前先读该文件确认口径。

面板显示人话的写法（原版 `99_Hansa_Missions.txt:1299-1300` 先例，西南线同法）：

```text
custom_tooltip = lixue_<线>_tt_<用途>
hidden_effect = {
    change_variable = { which = lixue_yishi_max value = 5 }
}
```

## 6 合并流程

单包：

1. 分支上 `git rebase main`。
2. 7 条命令全 0。
3. `check_scope --allow` 只列本包文件。
4. `REVIEW-CHECKLIST.md` A1–A9 出单。
5. main 上 `git merge --no-ff`。
6. `build_module --all` ＋ `install.sh` ＋ 进游戏；`error.log` grep `lixue|Unknown modifier|Unknown trigger`。
7. 失败 `git revert -m 1 <merge>`，不用 reset。

顺序：P1 → P2 → P3 → P4 → P6 → P9 → P5 → P7 → P10 → P8。

## 7 并发上限

- 上限是 **4 个包**，不是 4 个节点，也不是 4 个 AI 各写一个包。
- 条件／效果可以提前写：第 5、第 6 个包的文本可以先堆着，但同一时间只有 4 个包在写手手里。
- 超过 4 个包同波，评审量从约 7,000 行涨到约 9,000 行，合并质量下降。

## 8 未定项

- **slot 与最终列位**（2026-11-20 修订）：slot 直接取参考 JSON 该节点的 `col`（机械转换），`row` 取 position；**不要问用户用哪个 slot，也不要用所谓「临时 slot」**。同 col 不同 row 是同一列往下排，不是冲突。旧表述「开发期每包一个临时 slot（波 1 用 3／4／5／8），合并前收口改」已废止——它让用户反复被问 slot，是空转的根因。若 `col` 落在使用中的 slot（西南 1/2、北线 6/7）导致验列冲突，由用户进游戏判定后再定，不在写阶段猜。
- **P2 跨文件引用**：P2 的 6 个节点依赖已实现的北线，需跨文件 `required_missions`；骨架提交先验一次，失败则改为并入 `zz_lixue_missions_oir.txt`。
