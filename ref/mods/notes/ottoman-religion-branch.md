# 奥斯曼的"教条 vs 神秘"分支：一种可复用的分支写法

> `[AI 2026-11-07]` 读取结果 + 我的分析。出处：EU4 1.37.5 `missions/DOM_Ottoman_Missions.txt`、`common/event_modifiers/01_mission_modifiers.txt`、`common/scripted_effects/02_scripted_effects_preview_missions.txt`。
> `[用户 03:29]` 指定要看这条：「奥斯曼的宗教任务有一个有意思的神秘 vs 教条分支，我们也可以借鉴，作为分支代码的一种」。

## 1 它长在哪

slot 4，pos 9 → 10 → 11 → 12。分岔点在 pos 9，三条支线各占 pos 10/11/12（同一批格子，按 flag 切换）。

| 位置 | 未选 | 教条 | 神秘 | 非穆斯林 |
|---|---|---|---|---|
| 9 | `tur_seize_the_caliphate`（唯一入口） | 同 | 同 | 同 |
| 10 | `tur_dummy_mission_1`（占位，不可完成） | `tur_embrace_legalism` | `tur_embrace_mysticism` | `tur_one_faith_empire` |
| 11 | `tur_dummy_mission_2` | `tur_islamize_the_empire` | （神秘第二级） | — |
| 12 | `tur_dummy_mission_3` | （教条第三级） | （神秘第三级） | `tur_religious_empire` |

**注意它是四态，不是两态**：未选（占位）、教条、神秘、非穆斯林。第四条不是"第三条路线"，而是在**你不是穆斯林**时才出现。

## 2 分岔点：一个任务，按身份给不同选项

`tur_seize_the_caliphate`（pos 9）——"夺哈里发"：

**条件**
- 五座圣城（361 开罗、385 麦加、379 耶路撒冷附近、410 巴格达、384 麦地那）全部 `religion = ROOT` 且在你或你的非主权附庸手里
- 威望 ≥ 50
- 如果你是逊尼派：君主必须有 `khalifah` 修正

**效果按宗教组分成两套**
```
if = { limit = { religion_group = muslim }
    enable_branching_mission_review = { key = TUR  ai_event_id = flavor_tur.229 }
}
else = {   # 非穆斯林
    country_event_with_insight = { id = flavor_tur.230 ... }   # 终结哈里发
    → 设 tur_non_muslim_path_flag，挂 tur_end_of_the_caliphate_modifier（50 年）
}
```

→ **同一个任务对不同玩家问不同的问题**：穆斯林是"你要往内收还是往外放"，非穆斯林是"这个制度要不要留"。这是它最值得学的一点，比三分支本身更值钱。

## 3 三级升级：remove + add，不让叠加

每一级都是**先删旧修正再加新修正**，而不是叠 buff：

```
effect = {
    remove_country_modifier = tur_religious_legal_code_level_1
    add_country_modifier = { name = tur_religious_legal_code_level_2  duration = -1 }
    custom_tooltip = upgradable_modifier_tt      # 告诉玩家"这一条会被升级替换"
}
```

修正本体上写着注释 `#Permanent, gets upgraded`（源码原话）。第三级注释只有 `#Permanent`。

## 4 数值：两边方向完全相反

| | 教条（legalism） | 神秘（mysticism） |
|---|---|---|
| L1 | `church_privilege_slots +1` | `dhimmi_privilege_slots +1` |
| L2 | + `reform_progress_growth 0.15` | + `monthly_piety_accelerator 0.001`、`tolerance_of_heathens_capacity +1` |
| L3 | + `tolerance_own +2`、growth 0.25 | + `tolerance_heathen +1`、capacity +2、accelerator 0.002 |

方向很清楚：

- **教条 = 向内统一**：多一个国教特权位 → 改革推进更快 → 本国宗教容忍更高。
- **神秘 = 向外包容**：多一个异教特权位 → 异教容忍上限更高 → 虔诚增长更快。

**确认瞬间的代价也相反**（50 年修正）：

| 立即可得 | 内容 |
|---|---|
| `tur_embraced_legalism_modifier` | 教会忠诚 +10%、**每月虔诚 +0.01** |
| `tur_embraced_mysticism_modifier` | 迪米忠诚 +10%、**每月虔诚 −0.01** |

→ 神秘路线是**用虔诚换包容**：奥斯曼的虔诚值本身是资源，掉它是有代价的。这不是"两个都好"，是"两条都疼"。

## 5 确认逻辑写在哪（关键工程点）

分支的选择**不在任务文件里**，在 `common/scripted_effects/02_scripted_effects_preview_missions.txt:497` 的 `select_current_missions_TUR`：

```
select_current_missions_TUR = {
    if = { limit = { has_country_flag = tur_chose_legalism }
        hidden_effect = { clr_country_flag = tur_chose_mysticism
                          clr_country_flag = tur_non_muslim_path_flag }
        add_country_modifier = { name = tur_embraced_legalism_modifier  duration = 18250 }
    }
    if = { limit = { has_country_flag = tur_chose_mysticism } ... }
    if = { limit = { has_country_flag = tur_non_muslim_path_flag } ... }
}
```

三条旗标**互斥**（选一个就清另两个）。同文件 `:1098` 还有一段清旗标的地方（玩家重选/回退时用）。

**所以完整的调用链是**：

```
任务完成
  → enable_branching_mission_review = { key = TUR ai_event_id = ... }
  → UI 出按钮（common/custom_gui/mission_previews.txt，按 key 定义）
  → 玩家确认
  → select_current_missions_TUR 执行：清对手旗标、挂 50 年修正
  → swap_non_generic_missions = yes 刷新面板
  → 三条 series 按 potential 里的旗标切换
  → 之后 pos 10/11/12 的任务逐级升级永久修正
```

## 6 为什么说它"幻想很重"

三层压缩：

1. **把思想张力压成国家路线**。教条派 vs 苏非派的冲突在奥斯曼是真实存在的社会张力（17 世纪中叶的 Kadızadeliler 与 Halveti/Mevlevi 等苏非教团的对抗，具体年代与过程**待核**），但它从来不是"国家宣布走哪条路"，而是宫廷、教法学者、教团、行会之间长期拉扯。游戏把它做成了**一次二选一，国家层面永久生效**。
2. **把多个制度压成一条 3 级链**。`church_privilege_slots`（教会特权位）、`reform_progress_growth`（改革进度）、`tolerance_of_heathens_capacity`（异教容忍容量）分属三个不同系统——阶层、政府改革、宗教。一条链同时给三种系统的容量，等于暗示"教条化会同时推动这三件事"。
3. **把代价做成数值**。真实的代价是政治阻力与社会撕裂，游戏里是 −0.01 虔诚/月。

→ 但这三层压缩**恰好是任务书该做的事**：把复杂的、无法逐条模拟的历史过程，压成一个"现在就要决定"的选择，并让两个选项都能被玩出来。

**对我们的意义（`[AI]`，非方案）**：我们说的"史实 + 推论"，在这条路上应该落在**选项的名分与理由**上，而不是落在数值上。比如同样是"两条都疼"的分支，它给的是虔诚 −0.01，我们可以给一个说得出来源的制度后果。玩家玩完会记住"明代有过这个争论"，而不是记住 −0.01。

## 7 可复用的四条手法（`[AI]` 归纳，未批准，不是设计）

| # | 手法 | 它的原样 | 一般化 |
|---|---|---|---|
| 1 | 按身份分岔 | 穆斯林 › 教条/神秘；非穆斯林 › 终结哈里发 | 同一个任务，按玩家的既成状态给不同选项，而不是所有人看同一张表 |
| 2 | 升级式修正 | remove L(n-1) + add L(n)，`duration = -1` | 做"三级形态"时不要叠 buff，要替换；用 `upgradable_modifier_tt` 提前告知 |
| 3 | 双时间线 | 确认即给 50 年修正 + 后续三级永久修正 | 短期"尝到味道"，长期"改掉格局" |
| 4 | 容量型奖励 | `church_privilege_slots +1`、`tolerance_of_heathens_capacity +1` | 奖励"能多放一个东西"而不是"数值 +5%"；组合空间比数值更有玩法 |

## 8 未验证

- 三分支（而不是两分支）的 UI 是否正常显示：`custom_gui` 里 batch/branch 的按钮是按 key 写死的，加第三条要同时改 `custom_gui` 和 `select_current_missions_XXX`。
- 玩家"重选"是否真的允许：`:1098` 那段清旗标看起来是回退逻辑，但触发条件没读全。
- `tolerance_of_heathens_capacity` 这类"容量"字段对非伊斯兰宗教是否有意义（大概率是伊斯兰组专用）。
- 中文三字节编码 + `§Y` 颜色码在上述界面能否正常显示（同 `mission-trees.md` §9）。
