# 北线（瓦剌 / 土木线）交接 · 2026-11-15 凌晨

> 本文件给**下一个并发 AI** 接手北线用。写于上下文将尽时，只记事实与待办，不写设计畅想。
>
> **仓库**：本地 `C:\Users\MI\WorkBuddy\2026-11-11-14-09-51\ming-lixue`
> （GitHub `https://github.com/haotiangod/ming-lixue`，main 分支，本文写作时 HEAD = `35a7ade`）。
> 本文档本身未入库未推送，仅存于 `C:\Users\MI\Desktop\eu4mod本地\`。
>
> 读前必读三份 L0：用户级 `~/.workbuddy/AGENTS.md`、`~/.workbuddy/skills/scope-guard/SKILL.md`、
> `~/.workbuddy/DEEPSEEK.md`（用户 2026-11-14 定：任何模型进本仓库必须额外逐字读 `DEEPSEEK.md`，
> 命中断言触发词先三次核查拿证据再交付），以及仓库根 `AGENTS.md` §0 P0。

## 1 本轮（2026-11-15 00:30 前后）已完成

用户 2026-11-15 指令四件事，全部落地：

| 事 | 落点 |
|---|---|
| ① 「获得『兵甲已足』事件」改「触发」 | `_local/zz_lixue_oir_l_english.yml` 的 `lixue_oir_tt_zhengfa_rewards` |
| ② 参考大明任务事件前瞻，补「兵甲已足」效果 | 同一键，冒号后补：陆军士气 +5%、行政 +1 或 100 行政点、激励三军之特质、即得对瓦剌宣战理由（效果逐条对自 `events/zz_lixue_oir.txt` 的 lixue_oir.2） |
| ③ 斡难河源描述改「则」句式 | `lixue_oir_tt_wonan_rewards`：「如果以瓦剌灭亡、蒙古全境归我达成，**则**蒙古地区分离主义 −10 年」 |
| ④ 新事件「西域归附 / 明使前来」 | `src/court/events/zz_lixue_oir.txt` 末尾 `lixue_oir.8`；`src/missions/missions/zz_lixue_missions_oir.txt` 的 `lixue_bachu_weiyuan` effect 追加四国触发；本地化新增 `.8.t/.8.d/.8.a/.8.b` 与 `lixue_oir_tt_xiyu_guifu`；`docs/EVENTS-INDEX.txt` 登记 [44] 并把计数改 43→44；`docs/UNVERIFIED.md` 新增 D15/D16 两条测试项 |

**事件 .8 机制**（用户 2026-11-15 原话实现）：
- 触发：「罢黜伪元」任务完成时，对 **CHG 东察合台 / KAS 叶尔羌 / HMI 哈密 / SYG 撒里畏兀儿** 四国逐个 `exists` 判断后 `country_event = { id = lixue_oir.8 days = 1 }`（「如果存在就触发事件」）。
- 选项 a「屈从明使」AI 倾向：`factor = 0`；`is_subject_of_type = tributary_state` 且 `liberty_desire < 50` → `0.9`；`has_opinion = { who = MNG value = 151 }`（「>150」按 >= 语义写 151）→ `1.0`。效果：非朝贡国则 `MNG = { create_subject = { subject_type = tributary_state subject = ROOT } }`；`add_liberty_desire = -10` + `add_opinion = { who = MNG modifier = opinion_grateful }`。
- 选项 b「绝不」：`MNG = { declare_war_with_cb = { who = ROOT casus_belli = cb_annex } }`（吞并战争）。

**原版实证链**（DEEPSEEK 协议留痕，勿凭记忆改动）：
- `HMI = countries/Karadel.txt`：`common/country_tags/00_countries.txt:603`；首都 `2122 # hami`：`history/countries/HMI - Kara Del.txt`。（此前「哈密开局不存在」是妄断，已记 `DEEPSEEK.md` §3。）
- 朝贡判定 `is_subject_of_type = tributary_state`：`common/achievements.txt:1599` 等 6 处；`add_tributary` / `is_tributary_of` 全库 0 命中，禁用。
- `create_subject` 字段结构：`common/new_diplomatic_actions/00_diplomatic_actions.txt:534`；`subject_type = tributary_state` 取值实证：`events/flavorMNG.txt:1883`（大明本家事件）。
- `cb_annex`：`common/cb_types/00_cb_types.txt:301`，`war_goal = annex_country`，块内无 `is_subject_other_than_tributary_trigger`（`cb_independence_war` 在 :433 有，反证 cb_annex 不禁 tributary）。
- `declare_war_with_cb` 写法：`events/disaster_GeorgianCrisis.txt:103`。

## 2 验证状态（本轮实跑）

- `python tools/eu4_loc.py encode _local/zz_lixue_oir_l_english.yml mod/localisation/zz_lixue_oir_l_english.yml`：OK（单文件重编码，**不要跑 build_loc 全量**，会碰宗教线未产物）。
- `python tools/build_module.py --module=court` / `--module=missions` 定点构建；`--check` rc=0 全部一致。
- `python tools/build_loc.py --check` / `--verify`：8 源，过期 0 / 失败 0。
- `python tools/lint.py`：263 txt + 8 yml，**0 错 0 警告**。
- BOM：本地化两份带 BOM（§8.1 例外），源码/产物 txt 无 BOM，`mod/` 全量 txt BOM 计数 0。

## 3 未提交 / 未推送（等用户指令）

本轮北线改动 6 个文件（未 commit）：`src/court/events/zz_lixue_oir.txt`、`src/missions/missions/zz_lixue_missions_oir.txt`、`_local/zz_lixue_oir_l_english.yml`、`mod/localisation/zz_lixue_oir_l_english.yml`、`docs/EVENTS-INDEX.txt`、`docs/UNVERIFIED.md`。
另有更早未提交的北线改动：`src/court/common/event_modifiers/zz_lixue_oir.txt`（天命字段 `imperial_authority`→`imperial_mandate` 修复）、`docs/AUTHORITY.md`、`docs/DECISIONS.md`。
提交时**只 `git add` 上述北线文件**，勿 `git add -A`。推送 TLS 参数：`git -c http.sslBackend=schannel -c http.schannelCheckRevoke=false push origin main`（本机代理需要，勿改全局配置）。

## 4 并发边界（勿越线）

以下文件归**宗教线并发 AI**，本轮一律未碰，下一位也不要碰：
`src/religion/**`、`_local/zz_lixue_he_l_english.yml`、`mod/localisation/zz_lixue_he_l_english.yml`、`data/modules.json`、`src/state/history/`。
北线文件：`src/court/**`（瓦剌部分）、`src/missions/missions/zz_lixue_missions_oir.txt`、`_local/zz_lixue_oir_l_english.yml` 及其产物、`docs/EVENTS-INDEX.txt`（北线条目）、`docs/UNVERIFIED.md`、`docs/spec-oir.md`。

## 5 待实测 / 待办（按优先级）

1. **D15/D16 进游戏实测**：四国收事件、两选项效果、`cb_annex` 对 tributary 能否真宣战（静态证据链见 §1，但未实测）。
2. **desc 的 `$FROMCOUNTRY$` 依赖 FROM=大明**：效果侧已绑 MNG 硬 tag 不依赖 FROM，但事件正文变量仍依赖；若实测 FROM 不是大明，把 desc 的 `$FROMCOUNTRY$` 改成写死「大明」。
3. ~~**D1 未修**~~ **已修（2026-11-15 00:55）**：`add_separatism` 是引擎未知效果（`error.log:542` 实证），已换成 `years_of_nationalism` modifier 路径——新修正 `lixue_oir_menggu_anfu`（`event_modifiers/zz_lixue_oir.txt`，值 −10，原版任务同款 `01_mission_modifiers.txt:514` 等），任务 effect 挂 `add_country_modifier` 持续 365 天。**待游戏内实测**修正是否出现、separatism 是否加速衰减。修法候选问题就此销项。
4. **朝贡国精确判定**：`is_subject_of_type` 未限定宗主；要精确到「是大明的朝贡国」需先实证 `is_subject_of` / `overlord` 触发器名（全库还没查到，勿直接用没证据的名字）。
5. **P0 口径**：只维护 1444.11.11 开局；1444 之后的历史脚本不读、不查证、不作为待办；「不维护」≠可删除。写文本一律 `encoding="utf-8"` 无 BOM（`utf-8-sig` 仅限本地化）。
6. **上一轮遗留**：`docs/UNVERIFIED.md` §5 流程图仍写「+50 正统」（代码实为 `add_meritocracy` 贤能值）；D9/D14/E5 还含 1449 年表述，与 P0 口径的协调未做。

## 6 本轮事故备忘（给所有并发 AI）

2026-11-14 15:34 我曾妄断「哈密开局不存在」——只跑了一条 grep（拿 `common/countries/` 的文件名去套 `history/countries/` 目录），未命中就下结论，被用户截图证伪。根因：一次未命中就当「不存在」，没怀疑自己搜错目录。对策已立 `DEEPSEEK.md`（触发词 + 三次独立核查 + 可复现命令证据）。接手后凡写「不存在 / 没有 / 做不到 / 引擎不支持」，先贴三条不同手段的核查命令与原始输出。
