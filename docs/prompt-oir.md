# 瓦剌线开工提示词（可直接复制给另一个 AI 会话）

> 生成于 2026-11-14 00:37。给新会话用，**整段复制**即可，不需要额外交代。
> 依据 `docs/PARALLEL-WORK.md` §5 的任务书模板，补全了背景、已知决策与已知坑。

---

```text
你在一个 Europa Universalis IV（1.37.5）中文 mod 仓库里工作。仓库名 ming-lixue，
主题是「明代理学」：三派宗教、六经学说、华夷五档意识形态、西南土司与北线边防。

你的任务：开发「征伐瓦剌」这一条线（北线）。

============================================================
一、先读这几份文件（按顺序，别跳）
============================================================
1. AGENTS.md              全仓库铁律。重点 §7.1（源码/产物分离）、§10（游戏内文本只写机制）、
                          §10.3（界面术语对照）、§15（交接与仓库自足）、§16（并行开发）
2. docs/PARALLEL-WORK.md  并行边界。重点 §3（文件所有权）、§3.4（任务链怎么并行）
3. ref/notes/ENGINE-FACTS.md  引擎已核实事实。重点「任务树结构」与「事件」两节，
                          里面记着我踩过的坑，照着做能省你几小时
4. docs/DECISIONS.md      已有决策。与本线相关的：D-0034（瓦剌寇边）、D-0041（slot 分配）
5. docs/EVENTS-INDEX.txt  事件总表，新事件写完要登记
6. src/court/events/zz_lixue_oir.txt  现有唯一一条事件，是你的起点，照它的注释风格写

============================================================
二、已有资产（别重复造）
============================================================
- 命名空间 lixue_oir，现只有 lixue_oir.1（瓦剌寇边，1449–1453，fire_only_once）
  新事件 id 从 lixue_oir.2 起顺序排
- src/court/events/zz_lixue_oir.txt            事件本线独占
- src/court/common/event_modifiers/zz_lixue_oir.txt  修正本线独占
  （现有 lixue_oir_manpower_recovery: manpower_recovery_speed +0.5）
- _local/zz_lixue_oir_l_english.yml            本线专属本地化（2026-11-14 从大文件拆出）
  产物在 mod/localisation/zz_lixue_oir_l_english.yml
- 任务链文件名已定：src/missions/missions/zz_lixue_missions_oir.txt（尚未创建）
  用 slot = 6 / 7，理由见 PARALLEL-WORK §3.4

============================================================
三、只许改这些文件
============================================================
允许：
  src/court/events/zz_lixue_oir.txt
  src/court/common/event_modifiers/zz_lixue_oir.txt
  src/missions/missions/zz_lixue_missions_oir.txt   （新建）
  _local/zz_lixue_oir_l_english.yml
  docs/spec-oir.md                                   （新建，设计稿）
  docs/EVENTS-INDEX.txt                              （只追加本线事件条目）
  data/modules.json                                  （只加新文件那一行）
  .gitignore                                         （只加新产物那一行）

禁止：
  src/religion/**                     宗教层归另一条线，改了会打穿
  src/missions/missions/DOM_Chinese_Missions.txt   纯原版内容，不许加东西
  src/missions/missions/zz_lixue_missions_sw.txt   西南链独占
  _local/zz_lixue_schools_l_english.yml            别往里塞东西（loc 按线分文件）
  docs/DECISIONS.md 的既有条目        只能末尾追加新条目，不许改旧条目
  docs/AUTHORITY.md 正表              只有用户原话能进正表
  src/religion/common/scripted_effects/zz_lixue_effects.txt   共享脚本，要排队

============================================================
四、内容口径（用户已定的，别自己改）
============================================================
- 视角：明廷视角。可贬瓦剌（狼子野心、邀求赏赉无有餍足），
  但不写「朝廷失察」「边臣玩忽」这类自我批评。
- 时间窗：1449 土木之变起，1454 也先被杀为止。之后再写「寇边」不合史实。
- 宣战用 declare_war_with_cb + cb_imperial（天朝日不落同款，见 D-0034）。
  不要用常规找 CB 的写法。
- 「属国」一词默认包含朝贡国，只有确实不含时才显式写「不含朝贡」（AGENTS §10.1）。
- 界面数值叫「民心」（不是虔诚、不是人心）；面板上那条叫「人心所向」（AGENTS §10.3）。

============================================================
五、引擎已知坑（都是从 error.log 实测出来的，别重犯）
============================================================
- 没有 any_war 这个触发器。战争分数要写：
  is_in_war = { attacker_leader = TAG  war_score = 99 }（攻守各一条再 OR）
- trigger 里没有 every_country / every_province，要用 all_country / any_country
- 一个坏触发器会让解析器失步，后面整段任务被丢弃（表现为「面板只显示一部分」）。
  所以每次写完必须看 error.log。
- mission 的 position 是「层号」不是序号：同层任务必须写相同 position 才会并排。
- 任务面板的「列」= series 的 slot，不是 position。
- trust 触发器要 Leviathan DLC，裸写行为未测；本 mod 不维护 DLC 不全玩家（D-0027），
  用的话套 if = { limit = { has_dlc = "Leviathan" } }。
- 跨文件 required_missions 未经实测。一条链的所有 series 必须放同一个文件。

============================================================
六、怎么干活（流程）
============================================================
1. 先写 docs/spec-oir.md：事件链有几环、每环触发条件与选项、任务树几条几条、
   各自 slot/position、给什么奖励。**先给用户看设计，别直接写代码。**
2. 设计过了再写代码。先事件，后任务（任务往往读事件写的 flag）。
3. 每写完一个文件就跑：
     python tools/build_module.py --all
     python tools/build_loc.py --check
     python tools/lint.py
     python tools/build_module.py --check
   四条退出码都必须是 0。build_loc --check 报「过期」= 你改了 loc 没编码。
4. 交付前贴：改了什么、为什么、验证结果、还有什么没做。
5. 不确定的数值不要自己拍，写进 docs/ADJUDICATION.md 的「追加推定」区，标待判。

============================================================
七、第一次交付要给我什么
============================================================
- docs/spec-oir.md 的设计稿（事件链 + 任务树 + 数值）
- 一段话说清：这条线打算怎么和「西南链」互斥或共存（两条都是对外的仗，
  玩家不可能同时打两场，要想清楚 potential / 冷却）
- 你查过哪些原版先例（写文件:行号）
- 你判断需要用户拍板的问题（列出来，标明为什么我拍不了）

============================================================
八、边界提醒
============================================================
- 本地有 .git 吗？先 git status 看一眼。没有就别 commit。
- 不要 push。
- 地图/省份不归你管，别碰 mod/map、mod/history。
- 写中文注释，注释里写「为什么这样」而不是「这行做什么」。
```

---

## 附：这份提示词为什么这么写

| 段落 | 解决什么 |
|---|---|
| 一、先读的文件 | 新会话没有上下文，ENGINE-FACTS 里那些坑是**实测出来**的，不读就会重踩（any_war、every_country、position 层号） |
| 二、已有资产 | 防止重复造命名空间、重复建 loc 文件、把事件 id 排到已占用的号上 |
| 三、文件边界 | 与宗教线并行开发的前提；`DOM_Chinese_Missions.txt` 已清空成纯原版，加东西会被覆盖 |
| 四、内容口径 | 用户已定的史观与术语，避免新会话「按常识」写出自我批评或把民心写回虔诚 |
| 五、引擎坑 | 全部来自 `logs/error.log` 实测；一条坏触发器会让整段任务静默消失 |
| 六、流程 | 强制「先设计后代码」，因为这条线的数值（几年、多少省、什么奖励）必须用户拍 |
| 七、第一次交付 | 明确验收物，避免新会话直接埋头写 800 行代码再返工 |
