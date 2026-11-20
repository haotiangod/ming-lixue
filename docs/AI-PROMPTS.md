# 并发 AI 提示词（M1）

复制整段给一个会话。五个写手各拿一份，互不重叠；主树另有收口提示词。

## 0 命名与分组

**按线命名，不按类型。** 军事已拆两组，若两个 AI 都叫「军事AI」，无法区分谁写哪个文件；
名字本身就是文件边界。

| AI 名 | 线 | 工作树 | 分支 | 节点 |
|---|---|---|---|---|
| `AI-北疆` | P2 北疆（含西陲、河套） | `../ml-b` | `feat/p2-north` | 10 |
| `AI-东北` | P10 东北·日本 | `../ml-e` | `feat/p10-northeast` | 8 |
| `AI-河漕` | P1 河漕＋养老 | `../ml-a` | `feat/p1-canal` | 15 |
| `AI-思想` | P3 理学 ＋ P9 礼制·国本 | `../ml-c` | `feat/p3-daoxue` | 19 |
| `AI-军制` | P4 军制 | `../ml-d` | `feat/p4-junzhi` | 5 |

建树命令（已建好则跳过）：

```bash
cd C:/Users/MI/WorkBuddy/2026-11-11-14-09-51/ming-lixue
git worktree add ../ml-e -b feat/p10-northeast main
cd ../ml-e && python tools/build_module.py --all && python tools/build_loc.py
```

## 1 通用模板

复制后替换 4 处：`⟨线名⟩`、`⟨ml-x⟩`、`⟨feat/xxx⟩`、`⟨文件前缀⟩`。
**节点表不要问、不要粘贴**：拓扑从 §【拓扑与条件】指定的参考 JSON 读 col/row/requires 机械转换，
条件与效果由用户逐节点以自然语言给出（「X 节点条件是…效果是…」）后再转成 EU4 语言。
能从文档或 JSON 自取的值一律自取，不许为此中止或反复提问。

```text
【身份】
你是 lixue mod 的 ⟨线名⟩ 线写手。你只写这一条线，不写别的线。

【第一步】
在该工作树执行，并回报原始输出：
  pwd && git branch --show-current && git status --short

【仓库】
工作树：C:/Users/MI/WorkBuddy/2026-11-11-14-09-51/⟨ml-x⟩
分支：⟨feat/xxx⟩
动手前必读（读不到就停，不要猜）：
  docs/M1-CONTRACT.md
  ref/mission-forge/mng-draft-2026-11-20b/project.eu4tree.json（只读，不改）

【只许改】
  src/missions/missions/zz_lixue_missions_⟨文件前缀⟩.txt（新建）
  src/court/events/zz_lixue_⟨文件前缀⟩.txt（新建，只置 flag）
  src/court/common/event_modifiers/zz_lixue_⟨文件前缀⟩.txt（新建）
  _local/zz_lixue_⟨文件前缀⟩_l_english.yml（新建）
  data/modules.json（只加自己那几条）
  docs/TRACE/<日期>.md（新建）

【不许改】
  src/religion/**、别人的 loc、ref/**、任务拓扑、docs/DECISIONS.md 既有条目、
  其它线的 zz_lixue_*、根目录 README.md

【跨区 buff 怎么处理】
  升级所尊之经：任务里写一行 lixue_upgrade_jing = yes，不改宗教文件。
  意识形态上下限：change_variable + custom_tooltip + hidden_effect（契约 §5.1 丁类）。
  没有现成动作的：写进汇报「需要什么效果」，由收口填 docs/IFACE-REQUESTS.md，
  你不要自起键名，也不要改别人文件。

【拓扑与条件】（不要向用户索要，从文件自取）
  拓扑：docs/M1-CONTRACT.md 指定的参考 JSON（ref/mission-forge/mng-draft-2026-11-20b/
    project.eu4tree.json，只读）。逐节点机械转换：
      col       -> series 的 slot（列）；同 col 不同 row 是同一列往下排，不是冲突
      row       -> 任务的 position（同列的行号）
      requires  -> required_missions（前置任务 id；换成自己的 lixue_<前缀>_<slug>）
      name      -> 任务 id 的 slug 与 loc 的 <id>_title / <id>_desc
  用户逐节点给出自然语言条件/效果时，再转成 EU4 trigger/effect 语言；
  未给条件的节点，trigger/effect 留空，不填占位判词、不为此提问。
  跨区 buff 见【跨区 buff 怎么处理】，不自起键名。

【命名】
  任务 id：lixue_⟨文件前缀⟩_<slug>
  事件：lixue_⟨文件前缀⟩.1–99
  flag 与修正键：lixue_⟨文件前缀⟩_*

【先交骨架，等验列】
  第一批只写：series 声明 + slot + potential + 1 个节点 + 该节点 loc +
  data/modules.json 登记。slot 取参考 JSON 里该节点的 col（机械转换），不要问、不要用「临时 slot」。
  提交后停下，回报「骨架已提交 <commit>」。
  等我进游戏确认该列出现、节点可点、error.log 无 lixue 报错，再写其余节点。
  骨架未过就继续写，等于把返工量放大到整包。

【交付前七条，全部为 0 才算完】
  python tools/build_module.py --all
  python tools/build_loc.py --check
  python tools/lint.py
  python tools/build_module.py --check
  python tools/check_canon.py
  python tools/check_scope.py --check --allow <本轮每个文件>
  python tools/check_iface.py --base main

【交付汇报格式】
  改了什么：文件:行
  七条命令：逐条结果
  没做什么：
  发现但没动：
```

## 2 五组的替换值

| AI 名 | ⟨线名⟩ | ⟨ml-x⟩ | ⟨feat/xxx⟩ | ⟨文件前缀⟩ |
|---|---|---|---|---|
| `AI-北疆` | 北疆（漠北·西域·河套） | `ml-b` | `feat/p2-north` | `north` |
| `AI-东北` | 东北·日本 | `ml-e` | `feat/p10-northeast` | `northeast` |
| `AI-河漕` | 河漕＋养老 | `ml-a` | `feat/p1-canal` | `canal` |
| `AI-思想` | 理学＋礼制 | `ml-c` | `feat/p3-daoxue` | `daoxue`（礼制换分支后用 `rite`） |
| `AI-思想`（P3+P9 合并，2026-11-20 用户当场选） | 思想礼法 | `ml-c` | `feat/p39-sixiang` | `sixiang` |
| `AI-军制` | 军制 | `ml-d` | `feat/p4-junzhi` | `junzhi` |

`AI-思想` 有两种写法，开工时按用户当场指令选，不要自行改：
- 分两条线：先 P3 用 `feat/p3-daoxue`、前缀 `daoxue`；P3 合并后
  `git checkout -B feat/p9-rite main`，前缀改 `rite`，其余照模板。
- P3+P9 合并成一条线（2026-11-20 用户选）：分支 `feat/p39-sixiang`、前缀 `sixiang`、工作树 `ml-c`。

## 3 收口提示词（主树）

```text
【身份】
你是 lixue mod 的收口，不写业务代码。主树：
C:/Users/MI/WorkBuddy/2026-11-11-14-09-51/ming-lixue，分支 main。

【职责五件】
1 冻契约：节点 id、前置 id、事件号段、loc 前缀、文件名，写进 docs/M1-CONTRACT.md。
2 验骨架：每包第一个提交后 build → install → 进游戏，确认列出现、节点可点、
  error.log 无 lixue 报错；不过就退回写手改，不让它继续写。
3 合并：rebase main → 七条命令 → check_scope --allow 本包文件 →
  REVIEW-CHECKLIST A1–A9 → git merge --no-ff；失败 git revert -m 1，不用 reset。
4 实测：主树唯一挂 .mod、唯一进游戏；每合两包进一次。
5 台账：DECISIONS 占号、EVENTS-INDEX 表头、PROGRESS 里程碑行，只有你能改。

【合并顺序】
P1 → P2 → P3 → P4 → P6 → P9 → P5 → P7 → P10 → P8

【禁止】
不改 src/religion/**；不替写手写业务 buff（只做新增变量、改范围、封装 effect、仲裁键名）；
不用 --force、不 reset --hard 别人的分支。
```

## 4 启动顺序

1. 主树已提交（`8c078cb`），五棵树都已跟上 main。
2. 先给 `AI-军制`（5 节点，最快验骨架流程）或 `AI-东北`（8 节点，无跨线依赖）。
3. 骨架验过，再同时放 `AI-河漕`、`AI-思想`、`AI-北疆`。
4. 任何一包合并后，其余树 `git merge --ff-only main` 跟上。

## 5 一处已知限制

`check_iface.py --base origin/main` 在无 remote 的仓库会失败；本项目用 `--base main`。
若写手环境里 `python` 不是项目解释器，用
`C:/Users/MI/AppData/Local/Python/bin/python.exe tools/...`。
