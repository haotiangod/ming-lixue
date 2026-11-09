# AI 错误台账

> 给下一个接手的 AI（也包括我）看。只记**已经发生、有证据**的错误，一条一行，不写感想。
> 规则正文在 `../AGENTS.md`（§3 授权、§6 禁断言）；这里只放案例。
> 新增条目：编号递增，格式不变，日期写实际发生日。
> 2026-11-09：并入原 `AI-ERRORS.md` 的技术踩坑（下 §技术踩坑）与待验证清单。

## 速查表

| ID | 日期 | 错误 | 后果 | 正确做法 |
|---|---|---|---|---|
| E01 | 11-06 | 把用户「终局弄了几个不同路线」写成「五种终局」，自起名「天可汗／昊天共主／华夷排他」并编分期表 | 自己写的内容下一轮被当成「用户已定」继续设计，形成闭环 | 数量、命名只能来自用户原话；给不出日期+原句就标 `[AI 建议]` |
| E02 | 11-07 | 用户连说「用天主教廷机制」「参考帝国风云」，交付的是 aspects（信条）界面，并用「原版不渲染」解释 | 同一窗口改三轮都不出来，用户三次指「篡改指令」 | 用户点名的机制不许换成近似物；做不出来先去 `ref/mods/` 找别人做成的例子（帝国风云已把 `papacy` 挂到自定义组） |
| E03 | 11-07 | 汇报里写「你要永久锁死，只能回到带 flag 的教廷行动那套」 | 这句是 AI 自己上一版的设计，用户从未说过 | 写「你要／你说过」前必须翻到原话；翻不到就不写 |
| E04 | 11-07 22:08 | 灾难设计把「修书改注」当延缓手段，标 −5、花一年收入 | 方向相反：修书注经是继续向内，只会加深僵化 | 理学僵化量的是「向内程度」；延缓只能靠「向外」（格物、实测） |
| E05 | 11-07 22:39 | 心学出现写成「士林久困于训诂」 | 与经学重叠，且不符事实 | 心学的成因是长期只求内心、不看外物（「心即宇宙」），不提训诂 |
| E06 | 11-07 22:35 | 把 `common/ages/00_default.txt` 的 `start = 1530` 当成运行时年份门槛，写「心学早于 1530 也不会进第二时代」 | 结论错误，被用户当场否掉 | `start` 是后期剧本的初始时代占位；1444 开局时代切换只看 `can_start` + `AGE_USHER_IN_TIME`（`defines.lua:12`） |
| E07 | 11-07 23:22 | 复制原版 `interface/countryview.gfx`、`ledger.gfx` 后用 `utf-8-sig` 写回，加了 BOM | 两份文件整份解析失败，`GFX_icon_religion`、`GFX_info_decision`、`GFX_execute_decision` 等全部丢失，UI 大面积无法加载 | `.gfx`/`.gui` 必须无 BOM（原版首字节是 `sprite`/`gui`）；写前先 `xxd` 对首字节，写后再验一次 |
| E08 | 11-07 | 只看了 `defines.lua` 的 4 个常量，就断言「和谐档位效果硬编码、改不了」 | 实际 `static_modifiers` 整份可覆盖（`00_static_modifiers.txt:1797-1813`） | 说「引擎不支持／做不了」之前，在 `static_modifiers`／`event_modifiers`／`scripted_effects`／`ref/mods` 各搜一遍 |
| E09 | 11-07 22:35 | 先做完再问，不是动手前问 | 用户：「为什么刚刚不直接询问我，要事后询问」 | 拿不准机制归属（剧本占位 vs 运行时判定、渲染归属）→ 动手前一句话问清 |
| E10 | 11-07 | 引用自己上一轮的输出、会话压缩摘要、仓库里自己写的文档当「出处」 | 错误一轮轮加固成「背景事实」 | 出处只认用户消息原文；文档、摘要、上一轮回答全部作废 |
| E11 | 11-08 03:05 | 说融合「实际受邻接省份发展度影响，大帝国更慢」 | 编的。`defines.lua:2617-2622` 只有六个常量，没有任何发展度参与速度计算 | 融合固定 `YEARLY_HARMONIZATION_PROGRESS = 0.03`（3%/年，满 33.3 年），与省份数、发展度无关。`MIN_HARMONIZE_DEVELOPMENT = 20` 是**启动门槛**（该教在本国发展度 ≥20 才能开始），不是速度。速度只受 `harmonization_speed` 影响 |

## 自查清单（写代码/下结论前跑一遍）

1. 这句话是用户哪一句？给不出日期和原句 → 只能写 `[AI 建议]`。
2. 用户点名的机制是哪个词？我准备用的还是同一个吗？（信条 ≠ 教廷、决议 ≠ 教廷）
3. 这个年份／数字是「剧本占位」还是「运行时判定」？
4. 这个文件原版有没有 BOM？我写回时会不会加？
5. 我说「做不了」之前，找过别人做成的例子吗？
6. 这条结论如果错了，我会在什么时候发现？—— 发现不了就别写死。

## 已修正、留档的两次事故

- **UI 崩溃（E07）**：`error.log` 原文 `Parsing Error. File: "interface/countryview.gfx", Error: Unexpected token: ﻿spriteTypes`。修法：去 BOM，首字节恢复 `sprite`。commit `c00dc2d`。
- **时代误判（E06）**：新教事件 `events/Protestant.txt:145` 只有 `enable_religion = protestant` + 转省份 + `add_reform_center`，没有任何改时代语句；时代由 `can_start` 自己开始。commit `cc161a5`。

---

# 技术踩坑（原 `AI-ERRORS.md`）

> 记的是「试过什么、为什么不行」，不是结论。按时间排序。

## P1 B 轴定义反了（v0.1 → v0.2）

v0.1 把「用夏变夷」理解成「我们吸收了多少外来东西」，于是 B 高 = 我们被同化。
错。孟子原话「用夏变夷」主语是夏、宾语是夷，改的是夷。B 应该是**他们接受我朝法律礼制到什么程度**。
**教训**：名词先查原典再用，别按字面猜。

## P2 buff 尺度离谱（v0.2 → v0.3）

v0.2 给 A+2 写 `tolerance_heathen +2`，看着挺多。实际容忍基准是异教 **−3**，上限 +3，
+2 只到 −1，连「省份算不算统一度」的门槛（0）都没跨过。
**教训**：改任何修正前，先查它的值域和门槛（见 `../ref/notes/eu4-numbers.md`）。

## P3 断言「和谐的档位效果硬编码」是错的（v0.2）

当时只看了 `defines.lua` 的 4 个常量，就下结论说效果改不了。
实际 `high_harmony` / `low_harmony` 在 `common/static_modifiers/00_static_modifiers.txt:1797-1813`，整份可覆盖。
**教训**：说「改不了」之前，先在 `static_modifiers` / `event_modifiers` / `scripted_effects` 里各搜一遍。

## P4 想砍掉和谐 → 归一路线直接死（v0.3）

原计划把理学换成 isolationism，砍掉 `uses_harmony`。
但文化转化的前置是「省份宗教 = 国教，**或已和谐**」。砍了和谐，禁传教的归一路线永远无法转化任何
异教省份的文化，「禁传教 + 缓慢同化」这个组合归零。
**教训**：删一个机制前，先 grep 它是不是别的机制的前置条件。

## P5 isolationism 的档位是全局共享的

原本想直接把理学的 A 轴挂到 `uses_isolationism`，复用幕府那五档。wiki 明确写
「isolationism level can only be changed globally」——挂上去日本会一起吃你的修正，档位名也共享。
**现在做法**：借交互模式（离散五档、事件推动、每档一个国策包），实现用自建 flag + 国家修正。

## P6 on_startup / on_yearly_pulse 已被原版占用

- `on_startup`（`common/on_actions/00_on_actions.txt:4`）有原版内容，**不能覆盖**。
- `on_yearly_pulse`（同文件 2048 行）挂了 `flavor_mos.3`，覆盖会丢掉它。
- 原版留了空槽 `on_yearly_pulse_2` ~ `_5`（2053-2060 行），mod 应该用这里。

**现在做法**：年度结算挂 `on_yearly_pulse_2`；开局初始化另建 `common/on_actions/zz_lixue_on_actions.txt`，
只列 `on_startup = { events = { lixue.1 } }`。**这份写法会不会顶掉原版 `on_startup` 的事件清单，
未验证**（见待验证清单第 7 条）。

## P7 本地化文件必须 UTF-8 带 BOM

`.yml` 没有 BOM，EU4 会整份忽略，表现为「所有文字变成键名」。`tools/lint.py` 会检查 BOM。

## P8 决议的本地化键是 `_title` / `_desc`

不是 `<id>` 本身。`<id>` 是修正/事件的键名，决议要 `_title` 和 `_desc`。

## P9 一神教不能当整体处理

原以为「一神教省份」是一个变量。实际景教（东方教会）容祖、天主教禁祭祖，对儒家祭祀的兼容性完全相反。
**现在做法**：按宗教组分开给规则。

## P10 `.yml` 里的中文看上去像乱码，不是坏了

`mod/localisation/*.yml` 的字节层是「`0x10` + 低字节 + 高字节」三字节编码（EU4 双字节补丁），
在编辑器里看是控制字符。判定「编码炸了」之前先跑 `python tools/eu4_loc.py decode <file>`；
只有解码后仍读不通，才是真坏了。（2026-11-09 差点把这个误判成 bug。）

---

## P11 `block_spans` 用去注释后的位置去切原文，写坏了 `continent.txt`

`gen_province_map.py` 的 `strip_comments` 原来遇到 `#` 就 break，把注释字符丢掉，
返回的字符串比原文短；`block_spans` 在它上面算括号位置，`append_ids_to_block` 又拿这个位置
去切**原文**。原版 `continent.txt` 里满是 `# Germany 1.30`、`4020# Comoros` 这类注释，
索引一错位，`text[:a] + body + text[b:]` 就切出重复片段。

实际后果（2026-11-09 那一轮埋下的）：`mod/map/continent.txt` 里 4、232 同时出现在
`europe` 和 `asia`，4232 掉出所有块 → `error.log` 报 `4232 not assigned to a continent`。
`area/climate/terrain` 因为注释分布不同侥幸没坏，属于运气。

**修法**：`strip_comments` 改成等长遮罩（注释字符替换成空格，位置不变）。
**教训**：凡是「先规范化再算位置、然后回原文改」的写法，规范化必须等长；不等长就要建索引映射。

## P12 `terrain.txt` 的省份藏在第三层，按块名找会命中 `categories`

`terrain.txt` 的结构是 `categories = { <地形> = { color = {...} terrain_override = { 省份id } } }`，
省份在第三层；`categories` 本体全是 RGB 数字，碰巧会包含某个省份 id。
用「顶层块里找 pid」的办法，源省 679 被判成 `categories`，新省 id 被追加进 `categories` 本体
（地形定义区），属于非法位置。

**修法**：`parse_tree()` 递归解析，`terrain_assignments()` 只认 `depth==2 且 name=='terrain_override'`，
并按位置回溯父块拿地形名；`append_terrain_ids()` 也只往 `terrain_override` 里插。
**教训**：`block_spans` 这种「只看顶层」的解析器不能套到所有 map 文件上，先看清层级再写。

---

## P13 前三批切省没动 area，state 跟着变成巨型

前三批（云贵/四川/湖广）只把新省 `append` 进原 area，没检查 area 会不会太大。
结果 `yun_gui_area` 到 12 省、`hunan_area` 11 省、`huguang_area` 10 省，
而原版**陆地** area 上限是 6 省（7 省只有 20 个，≥9 省的全是海洋）。

1.30 之后没有 `history/states/`，state 由 area 动态派生 ——
改 area 就是改 state 组成。所以那三个 state 会变成 10–12 省的巨型州。

**修法**：`gen_province_map.py` 加 `new_area_region` / `area_moves` / part 级 `area`，
area 整块重写（只重写真正变了的块），17 个 area 全部落到 3–7 省。
**教训**：切省不是只改 `provinces.bmp`，`area`（以及由它派生的 state）要同步检查。

---

## P14 切分线是一排 1 px 梳齿（2026-11-10）

`split_mask` 生成波浪的做法是：白噪声 → 21 格滑动平均 → 除以最大值拉回 ±6 px。
前两步出来的是幅度约 0.2 px 的平滑曲线，最后一步归一化把幅度放大 30 倍，
顺带把「相邻列的差」也放大到 2–4 px。结果切出来的边界不是一个缓弯，
而是一排并排的 1 px 宽、2–4 px 长的梳齿。

在蒲州／平阳府交界处放大 20 倍确认：`AEAEEEEE…AEEEAE` 这种交错。

**修法**：改成 4–6 个控制点线性插值（`amp = min(wobble, 跨度×0.2)`），
相邻列最多差 1–2 px，边界是正常阶梯。**注意：这会重排已切过的那批省份的边界形状**
（块数、名字、dev 都不变），云贵/四川/湖广/江南四批的省界因此整体更平滑了一点。

## P15 切出来的新省带飞地（2026-11-10）

`fix_connectivity` 原本把散落像素一起塞给所有接触到它的兄弟块，可能把同一像素
判给两块，也会因为来回搬而震荡，跑满 4 轮就退出。后果：4958 忠州有一块 58 px
的飞地、4962 巴州有一块 53 px 的飞地，都脱离了本体（原版 680、2169 本来是连通的）。

**修法**：每块只留最大连通块，其余**整块**搬给接触像素最多的兄弟块，循环到不再变化。
搬不动的（四周没有兄弟）保留——那是原省本来就有的岛，例如 1822 苏州带崇明 22 px、
2139 莱州带 4 px 小岛，原版如此。

---

# 待验证清单（写代码前必须实测，不要假设）

1. `on_yearly_pulse_2` 是否真的每年触发（现有代码依赖它）——**未验证**。
2. `missionaries = -1` 在**国家修正**里是否生效（原版只在 `subject_type_upgrades` 的 modifier 块里用过）。
3. `missionaries` 归零后，省份面板的传教按钮是否消失。
4. `custom_gui` 元素挂进 `interface/countryreligionview.gui` 是否可行。
5. 非 shinto 宗教带 `uses_isolationism` 时面板是否显示。
6. 一个宗教同时写 `uses_harmony` 与 `uses_piety`，面板是否两个条都出（原版没有这种宗教，
   我们三教都这么写了，`error.log` 无报错但界面未验）。
7. 另建 `on_startup` 块（不覆盖原版文件）时，原版 `on_startup` 的事件清单是否仍然生效。

