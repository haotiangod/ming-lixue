# 北线（瓦剌）交接 · 2026-11-15

> 本文件给**下一个接手北线的 AI** 用。只记事实与待办，不写设计畅想。
>
> **仓库**：`https://github.com/haotiangod/ming-lixue`。2026-11-15 20:00 起按 worktree 分工
> （`docs/PARALLEL-WORK.md` §8.2）：主目录 = 宗教／工程／台账，`../ml-oir`（`feat/oir`）= 北线，
> `../ml-tumu`（`feat/tumu`）= 土木线。本文档已入库，随分支走。
>
> 读前必读三份 L0：用户级 `~/.workbuddy/AGENTS.md`、`~/.workbuddy/skills/scope-guard/SKILL.md`、
> `~/.workbuddy/DEEPSEEK.md`，以及仓库根 `AGENTS.md` §0 P0。

## 0 本文档的现状（2026-11-15 20:00 改写）

**已过时并已就地改写的两处**：原 §3「未提交 6 个文件」——那 6 个文件早已以 `35a7ade` 入库；
原抬头「本文档未入库」——本文档自 `2cace08` 起就在仓库里。

**本文件不再承载「现状」**。现状只有一个家：`docs/PROGRESS.md`；决定看 `docs/DECISIONS.md`。
本文只留北线**自己的**边界、待办与事故备忘。

## 1 已落地并已提交（`35a7ade`，2026-11-15 00:55 前后）

用户 2026-11-15 指令四件事，全部落地：

| 事 | 落点 |
|---|---|
| ① 「获得『兵甲已足』事件」改「触发」 | `_local/zz_lixue_oir_l_english.yml` 的 `lixue_oir_tt_zhengfa_rewards` |
| ② 参考大明任务事件前瞻，补「兵甲已足」效果 | 同一键：陆军士气 +5%、行政 +1 或 100 行政点、激励三军之特质、即得对瓦剌宣战理由 |
| ③ 斡难河源描述改「则」句式 | `lixue_oir_tt_wonan_rewards`：「…则蒙古地区分离主义 −10 年」 |
| ④ 事件 `lixue_oir.8`「明使前来」 | 事件在 `src/court/events/zz_lixue_oir.txt`；四国触发在 `lixue_bachu_weiyuan` 的 effect；loc `.8.t/.8.d/.8.a/.8.b`；索引 [44]；`UNVERIFIED.md` D15/D16 |

**事件 .8 机制**：四国（CHG／KAS／HMI／SYG）逐个 `exists` 后 `country_event = { id = lixue_oir.8 days = 1 }`；
选项 a「屈从明使」非朝贡则 `create_subject = { subject_type = tributary_state }`，降独立倾向、加好感；
选项 b「绝不」则 `declare_war_with_cb = { casus_belli = cb_annex }`。

**原版实证链**（勿凭记忆改动）：
- `HMI` tag：`common/country_tags/00_countries.txt:603`；首都 `2122`：`history/countries/HMI - Kara Del.txt`。
- 朝贡判定 `is_subject_of_type = tributary_state`：`common/achievements.txt:1599` 等 6 处。
- `create_subject` 结构：`common/new_diplomatic_actions/00_diplomatic_actions.txt:534`；取值用例 `events/flavorMNG.txt:1883`。
- `cb_annex`：`common/cb_types/00_cb_types.txt:301`，`war_goal = annex_country`。
- `declare_war_with_cb`：`events/disaster_GeorgianCrisis.txt:103`。

## 2 边界（2026-11-15 20:00 起，土木已拆走）

**土木内容已不属于北线**：事件 `.3/.4/.6/.7`、修正 `org_collapse／nandu／zhougong`、
两条任务 `col1b`、对应 loc 20 键，全部迁到 `src/court/events/zz_lixue_tumu.txt`、
`src/court/common/event_modifiers/zz_lixue_tumu.txt`、`src/missions/missions/zz_lixue_missions_tumu.txt`、
`_local/zz_lixue_tumu_l_english.yml`（`D-0056`）。**北线不要再去改这四个文件。**

| 线 | 私有文件 | slot | 命名空间 |
|---|---|---|---|
| 北线 | `src/court/events/zz_lixue_oir.txt`、`src/court/common/event_modifiers/zz_lixue_oir.txt`、`src/missions/missions/zz_lixue_missions_oir.txt`、`_local/zz_lixue_oir_l_english.yml`（+ 各自 `mod/` 产物）、`docs/spec-oir.md` | 6（col1）／7（col2） | `lixue_oir.*`／`lixue_oir_*` |
| 土木线 | 上列四个 `*_tumu*` 文件 | 6（col1b） | 沿用 `lixue_oir.*` 未改号 |

**跨线只剩两处**：① 判别标签 `lixue_oir_tumu_fired` 由土木线的 `.3` 写、北线 `col1` 的 `potential` 只读；
② slot 6 两条 series 分居两文件（跨文件同 slot 未实测）。

## 3 待实测（北线自己那部分）

1. **D15/D16**：四国收事件、两选项效果、`cb_annex` 对 tributary 能否真宣战。
2. **`$FROMCOUNTRY$` 依赖 FROM=大明**：效果侧已绑硬 tag，正文变量仍依赖；若不是大明，desc 写死「大明」。
3. **D1 已修待测**：`add_separatism` 换成 `years_of_nationalism` 修正路径；待看修正是否出现。
4. **`slot = 6/7` 已实测可渲染**（2026-11-15，`2cace08`）；**跨文件**同 slot 仍未实测。
5. **朝贡国精确判定**：`is_subject_of_type` 未限定宗主；`is_subject_of`／`overlord` 名字未实证，勿直接用。

## 4 纪律（与本文其余部分同级）

- **loc 编码只走 `python tools/build_loc.py`**，不许手跑 `eu4_loc.py encode` 单文件（§16.2）。
  本节原写的「不要跑 build_loc 全量」已作废——那是拆分前的顾虑，现在 13 个源各归其线。
- 交付前七条命令（`AGENTS.md` §7.1），全 0 才算绿。
- P0：只维护 1444.11.11 开局；1444 之后的原版脚本不读、不查证、不当作待办；「不维护」≠ 可删除。
  写 txt 一律 `encoding="utf-8"` 无 BOM（`utf-8-sig` 仅限本地化）。

## 5 事故备忘（给所有并发 AI）

2026-11-14 15:34 曾妄断「哈密开局不存在」——只跑了一条 grep（拿 `common/countries/` 的文件名去套
`history/countries/`），未命中就下结论，被用户截图证伪。对策见 `DEEPSEEK.md`。凡写
「不存在／没有／做不到／引擎不支持」，先贴三条不同手段的核查命令与原始输出。
