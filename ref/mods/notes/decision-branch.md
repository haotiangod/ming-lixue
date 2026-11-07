# 用决议做分支：经纬万邦的实现（不碰原版框架）

> `[AI 2026-11-07]` 读取结果 + 分析。出处：workshop `3832149216`（大明·经纬万邦 0.16.1）
> `[用户 13:41]`「大明经纬万邦里选择分支任务代码也可以看看，这种用决议的非原版可能对我们也很有优势」

## 1 它解决了什么问题

原版的分支（`enable_branching_mission_review`）要吃掉三个原版文件共 **3357 行**框架：

```
common/scripted_effects/02_scripted_effects_preview_missions.txt   1892
common/scripted_triggers/02_scripted_triggers_preview_missions.txt  997
common/custom_gui/mission_previews.txt                              468
```

一碰这三个，mod 就跟游戏版本绑死。经纬万邦选的路是：**完全不碰，用决议 + 事件 + flag 重建一套**。

## 2 四层结构

一个分支点由四个部件组成，四个家族（council / economy / frontier / ocean）各一套：

```
① 任务完成（cc_interpreters）
        ↓
② 决议 cc_branch_council_review   →  触发事件 cc_ming.100
        ↓                              （选项 a 预览 A / b 预览 B / c 再想想）
③ 事件选项调用 cc_preview_council_a/b
        ↓                              只设 preview flag，可来回切，不锁
④ 决议 cc_branch_council_confirm  →  调 cc_select_council_a/b
        ↓                              清 preview、设 real flag、swap 任务
⑤ 任务面板按 real flag 换系列，另一支彻底消失
```

**关键设计：预览与确认分开。** 预览阶段玩家能真的看到两支的任务与奖励（因为 series 按 preview flag 也切换），确认才锁死。

## 3 代码骨架（照抄可复现的形态）

### ① 任务三态：同一批位置，三套 series

```
cc_ming_council_a_1 = {
    slot = 1
    potential = {
        tag = MNG
        NOT = { has_country_flag = cc_branch_council_b }
        OR = {
            has_country_flag = cc_branch_council_a          # 已选 A
            AND = {                                          # 未选但正在预览 A
                NOT = { has_country_flag = cc_branch_council_a }
                NOT = { has_country_flag = cc_branch_council_b }
                has_country_flag = cc_branch_council_preview_a
            }
        }
    }
    cc_public_treasury = { position = 8  trigger = { ... has_country_flag = cc_branch_council_a ... } ... }
    ...
}
cc_ming_council_b_1 = { ... 同位置，flag 换成 b，任务名 cc_alt_* ... }
cc_ming_council_pending_1 = {
    potential = { 四个 flag 都没设 }        # 未选、也没预览
    cc_pending_public_treasury = {
        position = 8
        trigger = { custom_trigger_tooltip = { ... always = no } }   # 不可完成
        effect  = { custom_tooltip = cc_branch_pending_tt }          # 只显示"先去定分支"
    }
}
```

### ② 两个决议（review / confirm）

```
cc_branch_council_review = {
    major = yes
    potential = { tag = MNG  ai = no
                  NOT = { has_country_flag = cc_branch_council_a }
                  NOT = { has_country_flag = cc_branch_council_b }
                  mission_completed = cc_interpreters }
    allow     = { mission_completed = cc_interpreters }
    effect    = { country_event = { id = cc_ming.100 } }
    ai_will_do = { factor = 0 }
}

cc_branch_council_confirm = {
    major = yes
    potential = { ...同上... }
    allow     = { mission_completed = cc_interpreters
                  OR = { has_country_flag = cc_branch_council_preview_a
                         has_country_flag = cc_branch_council_preview_b } }
    effect    = {
        custom_tooltip = cc_branch_locked_tt        # 明说"定了就改不了"
        hidden_effect = {
            if = { limit = { has_country_flag = cc_branch_council_preview_a }  cc_select_council_a = yes }
            else_if = { limit = { has_country_flag = cc_branch_council_preview_b } cc_select_council_b = yes }
        }
    }
    ai_will_do = { factor = 0 }
}
```

### ③ 四个 scripted effect（preview × 2 / select × 2）

```
cc_preview_council_a = {
    if = { limit = { 两个 real flag 都没设  mission_completed = cc_interpreters }
        clr_country_flag = cc_branch_council_preview_a
        clr_country_flag = cc_branch_council_preview_b
        set_country_flag = cc_branch_council_preview_a
        swap_non_generic_missions = yes          # 换面板显示
    }
}

cc_select_council_a = {
    if = { limit = { 两个 real flag 都没设  preview_a 已设  mission_completed = cc_interpreters }
        clr_country_flag = cc_branch_council_preview_a
        clr_country_flag = cc_branch_council_preview_b
        set_country_flag = cc_branch_council_a   # 锁死：limit 要求 real flag 都没设，故只能选一次
        swap_non_generic_missions = yes
        hidden_effect = { cc_refresh_ledger = yes }
    }
}
```

**锁死靠的是 `limit`，不靠"删除决议"**：一旦 real flag 设了，review 与 confirm 的 `potential` 都不再成立，决议自动从面板消失。

## 4 成本对比

| 方案 | 一次性成本 | 每个分支点 | 是否碰原版 | 有无界面 |
|---|---|---|---|---|
| **原生分支系统** | **3357 行**（三个文件） | 写 series + 在 `select_current_missions_XXX` 里加 flag 映射 | **要覆盖 3 个原版文件** | 有（官方样式，含预览高亮） |
| **决议式（经纬万邦）** | 0 | ≈ 2 决议 + 4 效果 + 1 事件 ≈ **220 行** | **不碰** | 有，但是"决议 + 事件"两个面板 |
| **纯 flag 三态** | 0 | series × 3 | 不碰 | 无（分支靠事件或其他途径设 flag） |

四个家族合计约 880 行，等于原生框架的四分之一，且与版本解耦。

## 5 决议式的好处（`[AI]` 判断）

1. **完全不碰原版文件**。版本更新不会把你打断。
2. **`allow` 可以是任何条件**——所以"定这件事"可以收费：花点数、花钱、要求某项改革已通过。原生的分支 UI 没有这个位置。
3. **可以写文案**。决议有 `desc`，正是写"为什么现在要定"的地方（按 `docs/STYLE-TEXT.md`，这属于描述层，可以长）。
4. **可以反复预览**。preview 只是 flag 切换，来回看不锁。
5. **AI 好处理**：`ai = no` + `ai_will_do = factor 0`，让 AI 走事件或干脆不选，不会乱点。
6. **`major = yes` 让它显眼**，玩家不容易漏。
7. **锁死是自然结果**，不需要额外写"不可逆"逻辑。

## 6 决议式的代价（同样要算）

1. **多两步操作**：点决议 → 在事件里选 → 再点确认决议。玩家漏掉任何一步就卡在 `pending`。
2. **两个面板不在一处**。任务面板里看不到"我该去点决议"，只能靠 `cc_branch_pending_tt` 那句提示把玩家引过去。
3. **决议列表会变长**。四个家族 × 2 = 8 条常驻，加上其它决议，后期要滚。原版分支不占决议面板。
4. **没有官方预览样式**。只能靠"换 series"来模拟"看到另一支"，视觉上不如原生的分支高亮。
5. **`swap_non_generic_missions` 的刷新时机要实测**（见 §8）。

## 7 对我们的意义（`[AI 建议]`，未批准）

我们已定的两处**重大分歧**（守内虚外／扩张、终局方向）都符合决议式的适用条件：

- 它们不是"随时可切"，是**定了就定的国家方向**；
- 决定之前玩家需要**看到两支各给什么**（预览）；
- 决定本身应该有**代价与仪式感**（可以收点数，也可以只是一句"诏下"）。

反过来，如果分歧是**在每个任务节点上都要选一次**（像拜占庭的军区改革每级都选），决议式就不合适——那更像原生分支或 flag 三态。

## 8 待实测（不能靠读代码确定）

| 项 | 为什么不确定 |
|---|---|
| `swap_non_generic_missions = yes` 在**玩家端**会不会真的刷新任务面板 | 这个效果原本多用于 AI / 换 tag 场景，玩家侧刷新时机没验证 |
| 决议在 1444 开局是否立刻出现 | `potential` 里没有年份条件，但它依赖 `mission_completed = cc_interpreters`，要先完成那条任务 |
| `preview` 后关闭游戏再进，preview flag 还在不在 | flag 存档会留，但任务面板是否正确恢复未验 |
| 决议面板是否会被 `major = yes` 之外的因素隐藏 | 未查 |
| 中文三字节编码在决议 title/desc 上是否正常 | 与我们其它本地化同一条链路，应该没事，但没实测 |

## 9 一句话

**决议式 = "把分支做成一件要办的事"，而不是"一个 UI 弹窗"。** 它的代价是两步操作，换来的是：不绑版本、可以收费、可以写理由。
