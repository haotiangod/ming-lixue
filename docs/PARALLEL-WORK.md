# 并行开发协议

> 起因：`[用户 2026-11-14 00:22]`「我是不是应该学习一下子代理技术，就像现在你审查文件我停止开发了。
> 但是事实上开发新的如征伐瓦剌是可以独立进行的。是否，需要，以及怎么做」
>
> 本文回答三件事：**要不要**（要，但不是学工具）、**边界在哪**（实测文件表）、**怎么开工**（任务书模板）。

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

---

## 3 文件所有权表（2026-11-14 实测）

### 3.1 独占区：一条线的私有文件，别人不许碰

| 开发线 | 私有文件 | 现状 |
|---|---|---|
| **瓦剌 / 北线** | `src/court/events/zz_lixue_oir.txt`（14 处瓦剌内容）<br>`src/court/common/event_modifiers/zz_lixue_oir.txt`（2 处）<br>`_local/zz_lixue_oir_l_english.yml`（2026-11-14 新拆出）<br>`mod/localisation/zz_lixue_oir_l_english.yml`（产物） | 已有 1 个事件（`lixue_oir.1`），命名空间 `lixue_oir.*` 归本线独占 |
| 宗教层（三派 / 六经 / 华夷 / 融合 / 灾难） | `src/religion/**` 全部 19 个文件<br>`_local/zz_lixue_schools_l_english.yml`<br>`_local/zzzz_lixue_piety_l_english.yml` | 现存内容主要在这里 |
| **西南任务链** | `src/missions/missions/zz_lixue_missions_sw.txt`（2026-11-14 新拆出，slot 1/2）<br>`src/court/events/zz_lixue_southwest.txt`<br>`_local` 里 `lixue_sw*` 与 `lixue.3/4` 之外的西南文案 | 已落地 4 条任务 |
| **瓦剌任务链** | `src/missions/missions/zz_lixue_missions_oir.txt`（待建，slot 6/7）<br>`src/court/events/zz_lixue_oir.txt` | 事件已有 1 条，任务未写 |
| 内政 / 平衡 | `src/court/decisions/zz_lixue_balance_decisions.txt`、`src/court/events/zz_lixue_heir.txt` | — |
| 地图 / 省份 | `tools/rebuild_han.py`、`tools/split_luchuan.py`、`mod/history`、`mod/map`、`_local/zzzz_lixue_provinces_l_english.yml` | 整份重生成，天然独占（做的时候别的线都别动） |
| 全部线的 loc 编码 | `tools/build_loc.py`（共享工具，人人可跑，只读 `_local/`、只写 `mod/localisation/`） | 无冲突：幂等，跑几次结果一样 |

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
| `_local/zz_lixue_schools_l_english.yml` | 现仍装 5 个命名空间（`lixue.*` / `lixue_jing_*` / `lixue_heir.*` / `lixue_test.*` / 术语页） | **新线一律新建自己的 loc 文件**；存量暂不拆，但要继续拆（见 §6） |

### 3.4 任务链怎么并行（2026-11-14 实测后定）

**先说结论：不要按「上下游」切给两个 AI。** 上下游是链上耦合最强的两点——
上游任务给的条件、奖励、写的变量，下游任务立刻要读。拆给两个人，等于先要
把接口（任务 id、依赖关系、给了哪些 flag/变量/修正）全部定死再开工，稍有变动就双边返工。
一条链的上下游，**由同一个 AI 连写**，上下文才连得上。

**正确的切法是按 series（分支）切**，一条链一个 AI：

| slot | 内容 | 归属 |
|---|---|---|
| 1 | 原版 `ming_missions_*` + 我们的 `lixue_sw_col1`（石烂江枯） | 西南线 |
| 2 | 通用军事任务 + 我们的 `lixue_sw_col2`（四讨 / 安抚 / 三宣） | 西南线 |
| 3 / 4 / 5 | 通用（外交 / 行政）+ `asian_missions` | 原版，别动 |
| **6 / 7 / 8 / 9 / 10** | **空着** | 新链用这里 |

面板 gui 的 `max_slots_horizontal = 10`（`src/missions/interface/countrymissionsview.gui:327`），
slot 1–5 已被原版占满，6–10 空着。所以：

- 瓦剌链用 `slot = 6/7`，不与西南链（1/2）冲突，也不覆盖原版通用任务。
- 将来南洋链用 8/9，以此类推。

> **待验证（一条，5 分钟）**：`ENGINE-FACTS.md` 只记录了「原版通用任务占 slot 2/3/4」，
> **没有** slot > 5 的实测记录。引擎是否真认 6 以上，需进游戏看一眼：
> 把某个 series 的 `slot` 临时改成 6，开游戏看任务面板是否多出第 6 列。
> 认 → 按上表分配；不认 → 退回「与西南链共用 1/2 但 potential 互斥」的方案。

**文件级隔离已做**（2026-11-14）：
`src/missions/missions/zz_lixue_missions_sw.txt` 装着西南链两条 series（303 行），
`DOM_Chinese_Missions.txt` 回到纯原版 7500 行。两条任务线从此各改各的文件。

> 注意：`required_missions` 可以在同一 series 内跨 slot 引用（`lixue_duhelibei` 在 slot 1
> 依赖 slot 2 的 `lixue_siwailuchuan`），但**跨文件**引用未经实测。所以一条链的所有
> series 要放在同一个文件里，别把同一条链拆成两个文件。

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
【交付前必跑】
  python tools/build_module.py --all
  python tools/build_loc.py --check        # 产物是否与源同步；退出码非 0 说明你没编码
  python tools/lint.py
  python tools/build_module.py --check
  四条退出码都是 0 才算绿（不是「看起来没报错」）
```

**为什么瓦剌线现在就能开**：它需要的三样东西都齐了——
事件骨架（`lixue_oir.1` 已有）、独立命名空间、独立 loc 文件（本轮拆出）。
它不依赖任何「待你审判」的条目，也不碰宗教层。

**唯一要排队的**：如果它要在任务树里加「北伐瓦剌」任务，那一步要等 `DOM_Chinese_Missions.txt` 空出来
（现在西南链刚落地、还没进游戏验过，别两条线同时动它）。

---

## 6 待做：把 loc 按线拆干净

本轮只拆了瓦剌（`lixue_oir.*`）。`_local/zz_lixue_schools_l_english.yml` 里还混着 4 个命名空间：

| 命名空间 | 内容 | 该拆到 |
|---|---|---|
| `lixue.*` | 宗教层事件（年度 / 虔诚 / 决议） | `zz_lixue_religion_l_english.yml` |
| `lixue_jing_*` | 六经（含两档修正名） | `zz_lixue_jing_l_english.yml` |
| `lixue_heir.*` | 皇嗣 | `zz_lixue_heir_l_english.yml` |
| `lixue_test.*` | 测试事件 | `zz_lixue_test_l_english.yml` |

拆法与本轮瓦剌那次一样：整块切出 → `python tools/build_loc.py` 重编码 → `--check` 确认同步。
**一次只拆一个命名空间**，中间跑一遍 `lint`。理由：loc 是全库唯一「多条线共用一个文件」的地方，
不拆干净，并行永远要排队。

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

> 本节由宗教线（D-0050～D-0052 那一轮）与瓦剌线并行时实测得出。§5 任务书里写了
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
cd /c/Users/MI/WorkBuddy/2026-11-11-14-09-51/ming-lixue
git worktree add ../ml-oir -b feat/oir

# 另一条线的会话从新目录开工，开工先自报身份：
cd ../ml-oir && pwd && git branch --show-current && git status --short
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
3. **合并前跑四条命令 + 冲突处理**：台账类冲突（DECISIONS/AI-ERRORS/EVENTS-INDEX）保留双方条目按编号排序；
   `mod/**` 产物冲突一律重生成，不许手工合。

### 8.3 四条新增纪律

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

做到这四条，你随时可以在我审阅的同时开另一个会话写瓦剌；做不到，多开几个也只是互相覆盖。

> 2026-11-15 补：这四条之外还差一条执行——**每线一个 worktree + 分支**。
