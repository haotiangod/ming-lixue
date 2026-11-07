# 机制载体表：哪块内容能塞进哪个字段

> `[AI 2026-11-07]` 这是**接口清单**，不是设计。用途：写规格时先查这里，知道"这件事该挂在哪个字段上、谁已经跑通过、代价多大"。
> `[用户 03:44]` 原话：「我让你看他们的宗教，你应该理解我意思，是学他们的借口实现代码，借鉴，最后还是我要做拍板」——"借口"即载体，就是本文。
>
> 所有条目都是**别人的实现**（标了来源），能不能用、用不用，你拍板。

## 1 载体总表

| 载体（字段） | 能承载什么 | 谁用过（实据） | 成本 / 风险 |
|---|---|---|---|
| **宗教组** `xxx_religions = {}` | 一整套自己的"宗教"体系，可自带 `harmonized_modifier`、`crusade_name` | 帝国风云：`chinese_religions` | 低。就是新建一个组，不动原版 |
| **独立宗教** `religion = {}` | 一个可被"省份信仰"的东西：有 `country`/`province`/`country_as_secondary` 三段修正 | 天朝日不落 `yangmingism`/`jingxueism`/`kongzism`；风云世纪 `legalist`/`geomancer`；萬方景明 `chinese_religion` | 中。要配图标（图集帧）、本地化、`allowed_conversion` |
| **学派** `religious_schools = {}` | **同一宗教内部的派别**，可"招学者"换修正，可有学派间好感 | 帝国风云：15 个诸子学派 | 中高。**必须改 `countryreligionview.gui`**（原版只给伊斯兰显示） |
| **信条** `aspects = {}` + `aspects_name` | 一组可选"教义"，每项一条修正 | 天朝日不落 4 套（理学/儒家典籍/血食/科学）；书与剑 | 中。字段能读，**界面是否对非基督教显示未验证** |
| **宗教中心** `will_get_center` / `allowed_center_conversion` | 让某宗教能"传教式扩散"，像新教改革中心 | 天朝日不落：阳明学有 CoR | 高。涉及全地图传播，容易失控 |
| **内部异端** `heretic = { X }` | 把某个宗教定义成"我的异端"，影响传教与容忍 | 原版 `TAOIST`；风云世纪 `LEGALIST0`（法家） | 低。一个字段 |
| **和谐** `uses_harmony = yes` | 不传教、可融合、算统一的机制 | 原版儒教；**帝国风云给 `roman_religion` 也加了** | 低，但语义要想清（见 §3） |
| **个人神祇** `personal_deity = yes` | 给国家一个"选主神"的小界面 | 天朝日不落、风云世纪都在用 | 中。界面同样要验 |
| **特权位** `church_privilege_slots` / `dhimmi_privilege_slots` | 奖励"能多放一个阶层特权"（容量型奖励） | 奥斯曼任务三级链 | 低。纯字段 |
| **政府改革** `add_government_reform` / `change_government_reform_progress` | 任务直接发改革，或推改革进度 | 奥斯曼 `fiqh_laws_reform`；俄罗斯 50/75；奥地利 3 次 | 低。字段稳定 |
| **议会法案** `unlock_issue` | 奖励"多一个可选法案" | 英国 19 次 | 低，但只对议会制国家有意义 |
| **任务分支** `enable_branching_mission_review` | 让玩家在界面上选分支 | 奥斯曼（教条/神秘）、奥地利（HRE/德意志）、拜占庭（军区） | 高。要吃 `02_scripted_effects_preview_missions.txt` 等 3357 行框架 |
| **决议做分支**（2 决议 + 1 事件 + 4 效果 + flag） | 同样能"预览 + 确认 + 锁死"，但走决议面板 | 经纬万邦 4 个家族（council/economy/frontier/ocean） | 每个分支点约 220 行，**不碰原版**；代价是多两步操作。详见 `decision-branch.md` |
| **决议收束／展开**（1 条开关决议 + flag，其余决议 `potential` 判 flag） | 控制决议面板显示多少条，可做多层树 | Advanced Automation XY（873→21）、Automation（14 文件一个闸）、女仆之国（72 条 major + 上色） | 极低，每条只多一行 `potential`。**原版无决议分类**，1.37.5 只此一法。详见 `decision-collapse.md` |
| **flag 三态**：`a` / `b` / `pending` 三个同位置 series | 同类分支，但无界面 | 经纬万邦（`cc_ming_council_a/b/pending`） | 低。零框架，纯 `potential` 判断 |
| **事件** | 一次性选择、一次性奖励、一次性代价 | 各家通用；奥地利 `hab_von_raab`（二选一，都疼） | 低。最灵活，但玩家容易略过 |
| **学派间好感** `set_school_opinion` | 让"学派"之间有敌友关系 | 帝国风云（考工学派开局被所有苏非厌恶） | 中。要有学派体系才谈得上 |

## 2 三条"接口选型"的硬事实

1. **`religious_schools` 不是伊斯兰专用。** 帝国风云在 `chinese_religions` 组里定义了 15 个学派并跑通。**代价是改 `interface/countryreligionview.gui`**：它的版本比原版多 103 行（3486 → 3589），`countryreligionview.gfx`、`iu_religion.gfx` 补图标。
2. **`uses_harmony` 是字段，不是儒教属性。** 帝国风云把它给了 `roman_religion`（`00_religion.txt:26`）。→ 我们可以把它给任何自建宗教，不必沿用"儒教=和谐"的旧框。
3. **`aspects` 的界面是唯一没被验证的环节。** 书与剑、天朝日不落都证明了"加了不崩"，但没有证据说玩家点得到。这是动工第一件要验的事。

## 3 一句提醒（`[AI]`）

**载体决定语义上限。** 同一个"理学三派"，挂在 `aspects` 上就是"可选教义，随时换"；挂在 `religious_schools` 上就是"国家身份，可招学者"；挂成独立宗教就是"省份信仰，能传教、能被异端"。**先定"这东西在明代是什么"，再选载体**；反过来（先挑好写的载体再编内容）出来的东西一定不对味。

## 4 待核

- 帝国风云是否真的做了"礼乐 → 道家/法家/儒家"的**时间演化**。**我在代码里没找到**：`ChineseSchoolEvents.txt` 只有 4 个事件，无 `is_year` / `current_age` 门控；学派由开局事件 `set_religious_school` 选定，且 `initialize_chinese_schools_effect`（`on_startup`）给各国分配。→ 现状更像"**各国各有其学**"（空间分化），不是"随时间分化"。若你看的是任务书里的切换奖励，那我没查到 `set_religious_school` 出现在任何 mission 里。
- 帝国风云本地化是**混合编码**（多数三字节 `0x10+低+高`，部分 GBK 双字节），我无法逐句校读；`tools/decode_loc.py` 能解出大部分，乱码处是它自己的编码事故，不是我们读错。
