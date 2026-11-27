# 宗教三点诊断（2026-11-14）

> **2026-11-27 归档**：历史诊断稿，仅作追溯用，不再作为现行依据、不列入必读。

> 用户报告：3.1 不偏不倚的民心涨落翻倍没生效；3.2 开局融合大乘佛教没显示；
> 3.3 宗教已切分但仍按组，无法传教上座部（小乘）。
> **本文只诊断，不改代码**（用户要求先审阅）。

---

## 0 先排除一个前提：你在游戏里测的是旧代码

`Documents/Paradox Interactive/Europa Universalis IV/mod/ming_lixue.mod` 的 `path` 指向
`C:/Users/MI/WorkBuddy/2026-11-11-14-09-51/ming-lixue/mod`（下面称「旧目录」），
HEAD 是 `64ee9a8`——**审阅那天的版本**，不是我这两天改的副本。

三处关键差异：

| 文件 | 旧目录 vs 当前副本 |
|---|---|
| `src/religion/common/religions/00_religion.txt` | 差 **5344 行** |
| `src/religion/events/zz_lixue_qiancheng.txt` | 差 **131 行** |
| `src/religion/common/personal_deities/zz_lixue_jing.txt` | 差 68 行 |

所以 3.1 / 3.3 的观察**可能已经不代表当前代码**。要定性，必须先把新代码装进游戏复测。

> 已做的：把四个 loc 文件（含新产品）同步进旧目录并备份到 `/tmp/loc_backup`，
> 现在旧目录是 22 处「民心」、0 处「虔诚」。**重启游戏**即可看到「人心所向 / 民心」。
> 但六经的春秋/礼**文案**已是新版、**代码**还是旧版，这一处会不一致（见 §4 合并方案）。

---

## 3.1 不偏不倚的民心涨落翻倍

### 现状（当前代码）

`src/religion/events/zz_lixue_qiancheng.txt:58-64`：

```e
lixue_drift_qiancheng = yes
if = {
    limit = { has_personal_deity = lixue_jing_bupian }
    lixue_drift_qiancheng = yes      # 再调一次 = 双倍
}
```

`lixue_drift_qiancheng` 本体（`zz_lixue_effects.txt`）是纯 `change_variable`：
按 `lixue_yishi` 落在哪档给 −3 / −2 / −1 / +1 / +2 / +3，末尾做 ±100 夹取。

**「重复调用一次」在 EU4 里确实等于翻倍**（同一个 effect 跑两遍）。所以这段逻辑本身成立。

### 那为什么不生效——三个待查点

| # | 假设 | 怎么验 |
|---|---|---|
| A | `has_personal_deity = lixue_jing_bupian` 在 `lixue_group` 下不成立。已核：它是**引擎原生触发器**（原版 `00_scripted_triggers.txt:2510` 只是使用它、不是定义），`confucianism` 已写 `personal_deity = yes`，理论上成立——但「从 eastern 移组」是否影响主神机制未验 | 临时换成 `has_country_flag` 对照，或看面板那一排图标有无高亮 |
| B | 玩家根本没选「不偏不移」这个主神。主神随君主更替清空（`on_new_monarch`），开局可能没设 | 看面板那一排图标里「不偏不移」是否高亮 |
| C | 旧目录的 `qiancheng.txt` 与当前差 131 行，旧版可能压根没写这段 | 装新代码再测 |

### 方案比较

| 方案 | 做法 | 优点 | 代价 |
|---|---|---|---|
| **A（推荐）** | 给 `lixue_drift_qiancheng` 加参数：`lixue_drift_qiancheng = { mult = 2 }`，内部 `change_variable` 前乘系数 | 一次调用，语义清楚，不会因为将来加别的条件而漏 | 要改共享脚本，宗教线排队 |
| B | 保持「调两次」 | 零改动 | 可读性差；将来若在 drift 里加 flag / 计数会被执行两次 |
| C | 不改脚本，改为「不偏不移时把 ±100 夹取放宽到 ±200」 | 不动逻辑 | 语义错——用户要的是涨落快，不是上限高 |

> 判断依据要等 A/B/C 三假设查清。**先别改**：如果是 A（触发器失效），改脚本也没用。

---

## 3.2 开局融合大乘佛教没显示

### 现状（当前代码）

- `confucianism` / `xinxue` / `jingxue` 都写了 `uses_harmony = yes`（融合机制开启）
- 融合动作在 `src/religion/events/zz_lixue_yearly.txt`：
  `:695 add_harmonized_religion = buddhism`（上座部）、`:714 = mahayana`（大乘）、
  `:733 shinto`、`:752 animism`、`:771 hinduism`、`:790 sunni`
- 每次融合还配一个 `add_country_modifier = { name = harmonized_<宗教> duration = -1 }`
- GUI（`countryreligionview.gui:772` 注释）明确保留了
  `harmonizing_with_button` / `harmonized_listbox` / `select_harmonize_religion_window`，
  只隐藏了「和谐度大板 + 数值条」

### 「没显示」的三种可能

| # | 假设 | 判断方法 |
|---|---|---|
| A | 融合**没真的发生**：事件没触发或 option 没点。`on_startup` 只触发 `lixue.1` 和 `lixue_sw.1`，**没有**预融合；融合要玩家自己点「夷夏归一」决议后走逐年倒计时 | 看国家修正列表里有没有 `harmonized_mahayana`；看决议是否可点 |
| B | 融合发生了，但 `harmonized_listbox` 因为 GUI 改动被连带隐藏（注释说保留了，但实际节点位置/父容器可能被挪） | 进游戏看宗教面板右侧有没有「已融合」小图标行 |
| ~~C~~ **已排除** | ~~修正名不存在导致静默失败~~ | 已核：`harmonized_buddhism` / `harmonized_mahayana` 原版 `00_event_modifiers.txt:9412/9417` 都有定义，mod 不定义也能用 |

### 方案比较

| 方案 | 做法 | 适用 |
|---|---|---|
| **A（若假设 A 成立）** | 什么都不改，是玩家操作路径问题；或在 `lixue.1` 里加一行提示 | 最省 |
| B（若假设 B 成立） | 修 GUI：把 `harmonized_listbox` 挪回可见父容器 | 只改界面 |
| C（若假设 C 成立） | 补 `harmonized_*` 修正定义（原版儒教有同名，可能被 `00_religion.txt` 覆盖掉了） | 补数据 |

---

## 3.3 宗教切分了但仍按组，无法传教上座部

### 现状（实测当前代码的组结构）

| 组 | 内含宗教 |
|---|---|
| `eastern` | **buddhism（= Theravada 上座部）**、vajrayana（密宗）、**mahayana（大乘）**、shinto |
| `dharmic` | hinduism、sikhism |
| `lixue_group`（新建） | confucianism、xinxue、jingxue |

**关键事实**：mod 新建了 `lixue_group`，把原版 `confucianism` 从 `eastern` 移了进去，
但**佛教三支原封不动留在 `eastern`**。所以「切分了宗教」只发生在理学这一侧，佛教侧没拆。

EU4 的判定规则：**同组 = 异端（heretic），异组 = 异教（heathen）**。
继承的修正（`tolerance_heretic` / `tolerance_heathen`）与「宗教统一度」都按这个走。
`confucianism` 里写的 `heretic = { TAOIST }` 只把道教点名为异端，不影响组判定。

这就是你说的「依然按组」——它确实按组，因为**佛教三支还在同一个组里**。

### 为什么「传教上座部」卡住

EU4 里传教不按组，只要求「省份宗教 ≠ 国教」。真正会挡住的是：

1. **传教强度为负/极低**，进度条不动（面板显示 0%）
2. 该宗教有 `can_convert = no`（本仓库没写）
3. 省份有 `religious_intolerance` 之外的特殊标记（本仓库没写）

所以更可能是 ①：`lixue_group` 对 `eastern` 是异教关系，而 `confucianism` 的
`tolerance_heathen` 没给（只有 `tolerance_heretic = 2`），加上传教强度低，看起来「传不了」。

### 方案比较

| 方案 | 做法 | 优点 | 代价 |
|---|---|---|---|
| **A 拆组** | 新建 `theravada_group` / `mahayana_group`，把三支佛教拆出去 | 语义最彻底，异端/异教判定能按支派走 | 影响面大：所有 `religion_group = eastern` 的判断、继承的修正、宗教统一度、AI 换算全要复查；与「融合」的 `harmonized_religions` 也要对齐 |
| **B 留在组内，用 `heretic` 列表点名** | 保持 `eastern` 不拆，在 `confucianism` 的 `heretic` 里显式列出三支佛教 | 改动最小，只动一个列表；立刻能控制异端/异教判定与容忍加成 | 这不是「拆组」，只是「点名」；玩家看到的仍是「东方组」 |
| **C 把佛教三支移进本组** | 把 buddhism / mahayana / vajrayana 移到 `lixue_group` | 理学与佛教同组，融合逻辑自然 | 语义错：佛教不是理学一派，且会打乱原版所有引用 `eastern` 的判定 |

**建议先明确目标**：你要的「不按组」是指
**（i）判定层面按单个宗教**（→ 方案 A），还是
**（ii）只要求理学能顺利融合/传教佛教**（→ 方案 B 就够）。
这两个目标的工作量差一个数量级，方案选错会白做。

---

## 4 代码分叉：必须先合并，否则测什么都没意义

旧目录有**未提交的改动**（`git status` 显示），内容是本轮之外的另一件事：

| 文件 | 改动 |
|---|---|
| `src/religion/common/personal_deities/zz_lixue_jing.txt` | `sprite = 12..17` → `13..18`（引擎 1 起算，0 起算越界） |
| `src/religion/gfx/interface/hindu_deities_strip.dds` | 新增（52 帧图标条） |
| `src/religion/interface/countryreligionview.gfx` | 新增 |
| `data/modules.json` / `.gitignore` | 登记上述两个新文件 |

这些**不在 main 上**，所以我的副本里没有；而我的副本里有民心改名、瓦剌 loc 拆分、任务链拆分。
两边都改了 `zz_lixue_jing.txt`（他改 sprite 行，我改效果与注释）——会冲突。

### 合并方案（三步，建议按顺序）

1. **先提交旧目录的 sprite 修复**（那几个文件是独立的一件事，先落库避免丢）：
   ```bash
   cd "/c/Users/MI/WorkBuddy/2026-11-11-14-09-51/ming-lixue"
   git add -A && git commit -m "fix(gfx): 六经 sprite 改 1 起算 13..18，新增 hindu_deities_strip.dds"
   ```
2. **再把本仓库的补丁打上去**：`git apply --3way 修复-2026-11-13.patch`，
   冲突只会落在 `zz_lixue_jing.txt`（我改效果行、他改 sprite 行，通常能自动合）。
3. **最后跑四条命令**，`build_module --all` 会让产物跟上，游戏重启即生效。

> 为什么不在 `_repo2` 里合：`_repo2` 缺 `mod/map`、`mod/history`、`gfx/*.tga`，
> 是 API 抓的**不完整副本**，游戏指向它会直接缺地图。真正该合到旧目录。

---

# 复核追加（2026-11-14 00:48）

> 本节取代上文 §3.2 / §3.3 的“可能原因”列表：以下结论有存档与工坊源码实证。
> §3.1 的结论不变，只补一条失效路径。

## 5 天朝日不落到底怎么“完全分开”的（实测其工坊源码）

工坊 id `1728520255`，文件 `common/religions/CE_religion.txt`。**它没有拆组**：

```
eastern = {
    buddhism  vajrayana  mahayana  shinto  taoism
    confucianism  yangmingism  jingxueism  jingjiao_cn     # 9 个宗教同住一组
}
```

它的“分开”靠四件别的事：

| 手段 | 具体写法 | 作用 |
|---|---|---|
| 单宗教融合奖励 | 每个宗教各自一行 `harmonized_modifier = harmonized_CE_xxx` | 融合谁就吃谁的奖励，不串组 |
| 允许双信仰 | `can_have_secondary_religion = yes`（buddhism / mahayana 都有） | 佛教各支可做“国教+兼信”，不必互转 |
| 心学的特殊关系 | `yangmingism` 上写 `misguided_heretic = yes` | 同组他教对心学的关系惩罚更轻 |
| 开局预融合 | `confucianism.on_convert` 里直接 `add_harmonized_religion` 三次：`mahayana` / `taoism` / `animism` | **“开局就融了大乘”就是这么实现的**，不写 history |

另外他们把 `buddhism` / `mahayana` 的 `allowed_conversion`（原版有：只允许三支佛教互转）**整段删掉**，`confucianism` 的 `allowed_conversion` 列表全部注释成空。

**结论**：天朝日不落没有解决“按组”，它只是把组内每个宗教的语义补全；我们在这一点上（新建 `lixue_group`）比它更“分开”。所以 3.3 不该照抄它，要自己决定“佛教三支是否各成一组”。

> **【2026-11-14 更正，D-0043 / D-0044】上面这段结论是错的。**
> 日不落能“只融大乘”，是因为它把理学放进了 `eastern` 组：同组不同教 = 异端，
> harmony 对异端按**单宗教**记账（`harmonized_religions`），所以融大乘只锁大乘。
> 本文当时只看到“9 教同组”这个现象，没推出“同组 = 异端 = 单宗教记账”这条因果。
>
> 但“并入 eastern”被用户否决（理学必须是单独组），而且跨组融合引擎必定按组记账
> （`add_harmonized_religion` 无组级变体、defines 无开关）。
> 现行做法见 **D-0045**（D-0044 实测不算正信，已废弃）：理学保持独立组，融合改由脚本逐教记账，
> 完全不调用 `add_harmonized_religion`，从根上绕开“按组”。

## 6 3.2 存档解码结果：效果在，显示不在

`tools/save_query.py` 解 `明1444_11_11.eu4`（1444.11.11）：

| 证据 | 内容 |
|---|---|
| `history/countries/MNG - Ming.txt:5-6` | `religion = confucianism` 之后紧跟 `add_harmonized_religion = mahayana`（顺序正确，不会被改宗清掉） |
| 存档 MNG 块 | 记的是 `harmonized_religion_groups = { 3 }`；**没有** `harmonized_religions = { mahayana }` 这种单项字段 |
| 对照组 KOR | 同样只挂 `add_harmonized_religion = mahayana`，同样 `harmonized_religion_groups = { 3 }` |

字段名是 **groups**，值也只有组号 → 引擎把“融合大乘”记成了**组级**状态（wiki：Harmony「Heathens 会被归到单一的宗教组」，即异教按组融合；只有异端才按单宗教）。面板的“已融合”列表是按**宗教**渲染的，组级记录没有单项可画 → 看起来“根本没融合”。

**顺带查出一个仓库自足性缺陷**：这行预设只存在于 `mod/history/countries/MNG - Ming.txt`，而 `.gitignore:19` 把整个 `mod/history/` 忽略了，`tools/rebuild_han.py` 里也**没有**写 `add_harmonized_religion`（grep 0 命中）。也就是说：别人克隆仓库 → 跑 `build.sh` → 这条预设直接消失。修法：搬进 `on_startup`（`zz_lixue_on_actions.txt`）或 `lixue.1` 的 immediate，用 `if = { limit = { NOT = { has_harmonized_with = mahayana } } add_harmonized_religion = mahayana }` 保证只加一次。

## 7 3.3 根因链：和 3.2 是同一个根

1. 佛教三支（`buddhism` 上座部 / `mahayana` 大乘 / `vajrayana` 金刚乘）＋`shinto` 都住在 `eastern`。
2. 融合是按组记账的（§6 实证），所以“融合大乘”＝把整个 `eastern` 标成已融合。
3. 原版规则（EU4 wiki，1.34 校验）：「融合进行中以及融合完成之后，**该宗教的省份无法派遣传教士**；此限制不适用于附庸的省份。」
4. → 上座部也被算作“已融合”→ 传教按钮灰掉 → 你看到的“无法传教小乘”。

同一根因同时解释 3.2（列表空）和 3.3（传教锁）。**不是脚本写错，是组结构决定的。**

## 8 方案比较（3.2 + 3.3 一起解）

| 方案 | 做法 | 解决 3.2 | 解决 3.3 | 代价 | 风险 |
|---|---|---|---|---|---|
| **A 最小验证** | 只把 `mahayana` 移出 `eastern`，单独建 `buddhist_mahayana_group`（组级字段照抄：`defender_of_faith` / `can_form_personal_unions` / `center_of_religion` / `flag_emblem_index_range`） | 是（组=单宗教，列表有项） | 是（上座部回到可传教） | ~25 行，1 个文件 | 组数 +1；`religion_group = eastern` 的引用只有 **8 处**（`religious_conversions` 2、`government_reforms` 2、其余 4），复查量小 |
| **B 彻底拆** | `buddhism` / `vajrayana` / `mahayana` 各成一组，`shinto` 留 `eastern`（或也独立） | 是 | 是 | 3–4 个组定义，~80 行 | 同上，但一次动三个，出问题不好定位；建议先 A 验假设再做 B |
| **C 弃用原版 harmony** | `uses_harmony = no`，自建“已融合”变量集合 + 自建显示与修正，融合倒计时继续用现有的 `lixue.50~55` | 是 | 是，且可自定“融合后仍能传教” | 大：6 个融合事件、面板显示、tooltip 全要重写 | 与“不用原版数值条”的方向一致，但工作量是 A 的十倍，且失去原版融合的 `harmonized_modifier` / 佛塔判定 |
| **D 不改结构** | 接受“融合=放弃传教”，上座部改用「用夏变夷」决议转教（决议按档位转 N 省，绕开传教限制） | 否（要另做显示） | 部分（只是绕路） | 0 | 玩家直觉冲突：看得见省份、点不了传教士 |

**建议顺序**：先 A（一条假设、一个文件、5 分钟进游戏就能验），验通再决定要不要 B。C 只在“必须让融合后仍可传教”时才值得。

## 9 3.1 复核：逻辑成立，但有一条静默失效路径

`zz_lixue_qiancheng.txt` 的 `lixue.62`（每月 hidden）里：

```
lixue_drift_qiancheng = yes
if = { limit = { has_personal_deity = lixue_jing_bupian } lixue_drift_qiancheng = yes }
```

连调两次＝当月涨落翻倍，`has_personal_deity` 是引擎原生触发器（原版 `common/scripted_triggers/00_scripted_triggers.txt:2510` 在用，不是自定义），逻辑没问题。

**失效路径**：`on_new_monarch` 只按 `lixue_jing_bupian_flag` 恢复主神。玩家若在**宗教面板**上直接点选主神，不会置这个 flag → 换皇帝时主神被引擎清空 → 面板上看不出异常，但翻倍从那天起静默消失。这就是“好像没生效”的最可能解释。
修法二选一：① `on_new_monarch` 改成“读当前主神并记住所选”，不再依赖 flag；② 每次月度事件里补一句 `if = { limit = { has_personal_deity = lixue_jing_bupian } set_country_flag = lixue_jing_bupian_flag }`（自愈式，改动最小）。

## 10 民心文案与月度刷新（截图 #2）

**先对账**：事件 `lixue.41.d.youbie_zheng` 写「民心 +1/月」，而该档修正 `lixue_huayi_youbie`（`zz_lixue_guoshi.txt:37-42`）里**没有**这一项——它只有 `stability_cost_modifier -0.01` / `diplomatic_reputation 1` / `advisor_cost -0.05` / `improve_relation_modifier 0.1`。

「民心 ±N/月」不是修正，是 `lixue_drift_qiancheng`（`zz_lixue_effects.txt`）按意识形态六段结算的**脚本效果**：≤−60 → −3、−60~−20 → −2、−20~0 → −1、0~20 → +1、20~60 → +2、≥60 → +3。玩家去“修正列表”里找当然找不到——这不是刷新问题，是**文案把脚本效果写成了修正的样子**。

**关于“月刷新能否兼容”**：兼容。`lixue.62` 挂在 `on_monthly_pulse`，每月跑一次；决议 `desc` 里的 `[Root.lixue_qiancheng.GetValue]` 在面板重建时求值，两边同一个月 tick，最多滞后 1 个月，不会错档。

**但有一处真会闪**：`lixue_update_huayi` 每月**先 remove 五张修正再 add 一张**，等于修正卡每月重建一次——tooltip 会闪、hover 会丢、玩家会以为状态跳变。修法：用变量记住上一档（`lixue_huayi_tier`），只在换档时才增删。

**文案修法（3 条，都不动逻辑）**：
1. `lixue.41.d.*` 六条里把「民心 ±N/月」后面加注「（每月事件结算，不在修正列表）」。
2. 决议卡（`lixue_convert_now_desc` / `lixue_fuse_now_desc`）加一行「本档民心月涨落 +N」，让玩家能自己对账。
3. 术语页 `lixue.67.d` 补一句：民心只由意识形态档位每月结算，不受修正影响。

## 11 本轮已入库

提交 `e33e842`（42 文件，+3451/−513），已推到 `origin/main`：
术语分层、六经 v3、并行工程（任务链/loc 拆分 + `build_loc.py`）、台账、以及本机此前未提交的六经图标修正（sprite 1 起算 + `hindu_deities_strip.dds`）。

## 12 待你拍（我不动代码）

| # | 事 | 我的建议 |
|---|---|---|
| 1 | 3.3 走 A / B / C / D | **A**：只拆 `mahayana` 验证假设，验通再谈 B |
| 2 | 3.2 预设搬出 `mod/history`（现在重建即丢） | 搬到 `on_startup`，加 `has_harmonized_with` 防重复 |
| 3 | 3.1 主神 flag 自愈 | 采用 ②（月度补 flag），改动最小 |
| 4 | 民心月涨落写进决议卡 | 采用 §10 三条文案修法 |
