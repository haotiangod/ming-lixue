# 热修复流程记录（2026-12-23）

> 本文是**操作流程记录**，不是规则文件；规则仍以 `AGENTS.md`、`docs/AUTHORITY.md` 为准。
> 记于 2026-12-23，来源是当天连续四轮热修复（D-0071～D-0074）的实际操作。后面遇到「玩家报 Bug → 查存档 → 修 → 更新工坊」可直接照这套走。

## 0 本机路径速查

| 用途 | 路径 |
|---|---|
| 仓库（源码） | `C:/Users/MI/Desktop/eu4modlocal/ming-schools-20261217/ming-lixue`（分支 `local/schools-018`，远端 `origin/local/schools-018`） |
| 构建产物（勿手改） | 仓库下 `mod/`，由 `tools/build_module.py` / `tools/build_loc.py` 生成 |
| 最新存档 | `C:/Users/MI/Documents/Paradox Interactive/Europa Universalis IV/save games/` 下按修改时间最新的 `明*.eu4` |
| 游戏错误日志 | `C:/Users/MI/Documents/Paradox Interactive/Europa Universalis IV/logs/error.log` |
| 工坊发布包 | `C:/Users/MI/Documents/ChatGPT/eu4/output/ming-schools-20261217/publish/ming_lixue_0.1.8_workshop` |
| 工坊本地目录（游戏读取） | `C:/Program Files (x86)/Steam/steamapps/workshop/content/236850/3855011197` |
| 本地测试目录 | `C:/Users/MI/Desktop/eu4modlocal/ming-schools-20261217/local-test/ming_lixue_0_1_8_local` |
| 工坊上传脚本目录 | `C:/Users/MI/Documents/ChatGPT/eu4/output/ming-schools-20261217/upload018_*.py` |
| 原版游戏文件（只读先例） | `C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis IV/` |

## 1 排查：先看「现场」，再看源码

### 1.1 开工先查工作区

```bash
git status --short
git log --oneline -5
```

若发现**上一轮留下的未提交改动**（本次 12-22 的 D-0069/D-0070 就是这样）：先按原样补提交一笔（参考 `93a76b7`），再开本轮 commit；不要混在一起。

### 1.2 查最新存档

存档是 zip（`gamestate` + `meta`），解 `gamestate`（约 47 MB 文本）：

```bash
python tools/save_query.py "C:/Users/MI/Documents/Paradox Interactive/Europa Universalis IV/save games/<最新>.eu4" --country KOR
```

或按 `\n\t<tag>={` 做花括号配平取国家块（存档是 latin-1 可读文本）。本次用到的字段：

| 想查什么 | 存档字段 |
|---|---|
| 明「天命」 | `MNG` 块 `meritocracy`（`imperial_mandate` 触发器读的就是它） |
| 某国对明的 `has_opinion` | 该国块 `relations.{ MNG={ cached_sum=… opinion={ modifier=… current_opinion=… } … } }`（界面显示还叠加联姻等） |
| `trust` | 同上关系块内的 `trust_value`（本国对 who 的信任存本国块里） |
| 历史友邦 | 国家块 `historical_friends={ "MNG" … }`（`add_historical_friend` 的产物；**不是** opinion modifier） |
| 宗主 / 属国类型 | 该国块 `overlord="MNG"`；明块 `subjects={ … }`；明属国类型见 `dependency={ first="MNG" second="XXX" subject_type="lixue_vassal" }`（朝贡不写 dependency，靠 `overlord`/subjects + 外交界面按钮看） |
| 国名覆盖 | 该国块 `name_override_key="…"`（`override_country_name` 的产物） |

注意：界面数字和 `cached_sum` 差联姻等固定加成；`has_opinion` 判总好感，不是只看 `cached_sum`。

### 1.3 查游戏错误日志

```bash
grep -n "change_subject_type\|<你的关键词>" "C:/Users/MI/Documents/Paradox Interactive/Europa Universalis IV/logs/error.log" | tail -8
```

脚本语法错、DLC 检查拒绝、作用域错误都会在这里，常带 `Context: "事件id.选项"`。例如：

```text
[dependencyeffects.cpp:159]: Script error! Script Object Token: "change_subject_type", Context: "lixue_northeast.3.a", Error: Script should DLC check Mandate of Heaven OR Art of War OR Leviathan.
```

### 1.4 定位源码

- 任务：`src/missions/missions/zz_lixue_missions_forge.txt`（搜 `forge_task_*` 或中文名在 `_local/zz_forge_l_english.yml` 的键）
- 事件：`src/court/events/zz_lixue_*.txt`（`lixue_*`）、`src/court/common/event_modifiers/…`、`src/court/decisions/…`
- 本地化源：`_local/zz_*_l_english.yml`；`mod/localisation/` 是 `build_loc.py` 生成的，不手改
- 先例：原版同名目录 `common/`、`events/`、`missions/`；本仓库可运行的同类写法（西南线、科尔沁归附等）

### 1.5 本次四轮踩到的脚本坑（速查）

| 坑 | 事实 | 正确做法 |
|---|---|---|
| `change_subject_type` 不生效 | 它是 DLC 检查效果，缺 `has_dlc = "…"` 守卫时引擎**整条不执行**，只留其他效果生效（error.log 有 `dependencyeffects.cpp:159`） | 改成属国：照西南线直接 `create_subject = { subject_type = lixue_vassal subject = XXX }`（已对朝贡国也可用，用户确认西南线可行）；或至少 `if = { limit = { has_dlc = "Leviathan" } change_subject_type = … }` + `create_subject` 兜底 |
| `ROOT` 不是「明」 | 事件发给谁（或被谁接收）ROOT 就是谁；`.15` 发给马穆鲁克时 `ROOT = MAM`，`ROOT = { country_event = .16 }` 会把事件发回自己 | 明是 `MNG`；事件作用域内要回给明用 `MNG = { … }`，或先确认该事件 ROOT 确实是明 |
| 历史友邦判定 | `add_historical_friend` 写入 `historical_friends` 名单，不产生 opinion modifier `historical_friend`；`has_opinion_modifier = { … modifier = historical_friend }` 恒假 | 用原版触发器 `historical_friend_with = ROOT` |
| `every_country` 内只建一次都司 | `limit` 里的 `NOT = { exists = UTD }` 依赖求值时机 | 把 `NOT = { exists = UTD/NUR }` 放进循环体 `if = { limit = { NOT = { exists = UTD } } … }`，逐国重算 |
| 兜底 `create_subject` 抢属国 | 只判 `NOT is_subject_of_type = lixue_vassal` 会把第三国属国也收走 | 加 `OR = { is_subject_of = MNG NOT = { is_subject = yes } }` |
| `lixue_heir.3` 测试修正 | `lixue_heir_chance_test` 给 `heir_chance = 20.0`，但 trigger 若写 `NOT = { has_country_modifier = lixue_heir_chance_test }` 则测试开关一开事件反被屏蔽 | 不在 trigger 排除测试修正；MTTH 会走 ≥4.00 档 ×0.2（120 × 0.2 = 24 月） |
| 旧存档不回滚 | 已触发/已完成的事件、任务不会因改脚本重跑 | 告知用户需新档或下一次触发验证 |

## 2 改 → 生成 → 检查

1. 改 `src/` 与 `_local/`（不要直接改 `mod/`）。
2. 生成产物：

```bash
python tools/build_module.py --all
python tools/build_loc.py
```

3. 全量静态检查（仓库根目录）：

```bash
python tools/lint.py
python tools/build_module.py --check
python tools/build_loc.py --check
python tools/check_canon.py
python tools/check_iface.py --base origin/main
python tools/check_entities.py
python tools/check_forge.py --check
```

4. 写留痕 `docs/TRACE/<YYYY-MM-DD>.md`（改动 文件:行 + 三行核查痕迹），跑范围对账：

```bash
python tools/check_scope.py --check --trace docs/TRACE/2026-12-23.md \
  --allow <本轮点名的每个文件> ...
```

5. 台账：`docs/AUTHORITY.md`（用户原话+裁决）、`docs/DECISIONS.md`（D-编号）、`docs/PROGRESS.md`（页首最后更新）。

## 3 提交、推送

```bash
git add <本轮点名的文件>
git commit -m "fix(0.1.8): 简述（D-00xx）"
GIT_SSL_BACKEND=openssl GIT_SSL_NO_VERIFY=1 git push origin local/schools-018
```

## 4 同步产物、更新工坊

只把本轮 `mod/` 里与发布包不同的文件复制到三处（别整包覆盖，发布包另有 `LICENSE`，两处 `descriptor.mod` 各自不同）：

| 目录 | 说明 |
|---|---|
| `.../output/ming-schools-20261217/publish/ming_lixue_0.1.8_workshop` | 工坊上传源，`descriptor.mod` 带 `remote_file_id="3855011197"` |
| `C:/Program Files (x86)/Steam/steamapps/workshop/content/236850/3855011197` | Steam 订阅端本地目录，改完立刻进游戏可见 |
| `.../ming-schools-20261217/local-test/ming_lixue_0_1_8_local` | 本地测试目录 |

同步前先看差异：

```bash
diff -rq "<publish>" "<repo>/mod" | grep -v "LICENSE\|descriptor.mod"
```

上传：在 `.../upload018_*.py` 复制上一版脚本为新日期脚本，改 `note` 与断言（断言验证本次改动确实在发布包里），Steam 开着时运行：

```text
Steam accepted update submission for item 3855011197
Steam result=1, item=3855011197, agreement_required=False
```

`result=1` 且 `agreement_required=False` 即成功；之前把上一版发布目录备份成 `ming_lixue_0.1.8_workshop_before_d007x_20261223` 一类名字。

## 5 写记录（每轮都做）

- `docs/AUTHORITY.md`：贴用户原话 + 裁决。
- `docs/DECISIONS.md`：新增 `D-00xx` 一条（起因 / 决定 / 后果）。
- `docs/PROGRESS.md`：页首「最后更新」改成本轮，旧文保留为「此前 …」。
- `docs/TRACE/<日期>.md`：本轮改动 `文件:行` + 可复跑命令与原始输出（含存档字段、error.log 行、检查结果）。
- 最后检查 `git status --short` 应为空，`git log --oneline -3` 能看到本轮提交。
