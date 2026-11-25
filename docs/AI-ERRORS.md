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
| E12 | 11-11 23:xx | 凭「原版都写 `required_missions`」断定「前置没做完任务就不显示」，把西南四任务的前置全清空 | 四个任务变互相独立，用户截图证伪后 revert（`49dae5f`） | 字段语义必须实测，不许反推；「显示不全」按 error.log → slot → 面板宽度排查（详见 P29） |
| E13 | 11-11 23:xx | `create_subject` 的 scope 写反（写成「让麓川把明收为属国」）；好感用了原版不存在的 `opinion_favorable/hostile` | 奖励文案变「把明变成朝贡国」；好感显示 −50 | scope 照原版最接近的用例逐字对；引擎对「名字不存在」普遍静默，新增自定义名必须 grep 定义 + 本地化两处（详见 P30） |
| E14 | 11-14 | 只查原版 `00_event_modifiers.txt` 就断言 `harmonized_animism` 等「不存在」，擅自换成组级修正；又未查已有 `zz_lixue_test.txt` 就新建测试事件文件并改 modules.json | 把「单宗教各有奖励」改成按组奖励；测试任务重复造轮子 | 判「名字不存在」前全库 grep 定义文件；换名前读该文件头注释；新建文件前先查同类文件；未被点名的改动先问 |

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

## P16 省界全是直线，因为把 wobble 一路压到 0（2026-11-10）

**现象**：用户在游戏里截图，南直隶/河南一片的省界是笔直的横竖线、直角拐弯，像方格纸；
云南那片却是弯的。

**根因**：`split_mask` 的扰动曲线只按幅度叠加，**没有约束切线必须留在省界以内**。
幅度一大，某一列的切线就越过该列的省界范围，那一列被整段判给一侧，
碎出来的小块在 `fix_connectivity` 里被并回邻居，于是**整块消失**。
表现是「只切出 2 块（要求 3）」这种一行警告，容易被忽略。
当时为了保住块数，只能把窄省的 `wobble` 一个个设成 0 或 2——线就成了直的。
第十二批之后 plan 里有 10 条带 `wobble: 0/2/3`，全是这么来的。

**修法**（`tools/gen_province_map.py`）：
1. 先算每一列（沿切分轴）在切分方向上的真实范围 `cmin/cmax`，
   再用 `np.clip` 把偏移曲线夹在 `[cmin+1-c, cmax-1-c]` 里——切线不可能越界；
2. 幅度上限从 `0.2×跨度` 放到 `0.28×跨度`，控制点间距从 8 px 收到 6 px，
   插值从 `np.interp`（折线）换成 `PchipInterpolator`（平滑）；
3. 万一某档仍塌，按 1.0 → 0.75 → 0.5 → 0.3 → 0.15 → 0 依次降幅重试，
   并同时检查 `min_pixels`（原先只检查块数，85 px 的块能过检查、随后被 rebalance 并掉）；
4. 扰动值改从**独立种子**取（主 rng 只取一个整数），重试才不改动后续随机流。

**结果**：82 条切分里满幅 80 条、降幅 2 条、直线 0 条；plan 里 10 条 `wobble` 覆写全部删掉。
块数与省数不变（243 省、136 个新省），像素总数不变。

---

## P17 整段删除撞上批量删除保护，留下半删半写的残局（2026-11-10）

**两次静默失败**：`gen_province_map.py` 跑完切分、写完 bmp 之后退出码 1，
`history/provinces/` 少了 49 个文件，日志停在 `terrain drylands +4 省`，没有堆栈。

**根因有两层**：
1. `cleanup_stale()` 每轮把 id ≥ 4942 的历史文件**全部删掉再重写**（136 个）。
   沙箱有一次删除跨过 50 个就拦截的规则，返回
   `[safe-delete][SAFE_DELETE_BULK_CONFIRM_REQUIRED]`，进程直接退出。
   于是「删到一半、还没写回」，省数从 243 掉到 194。
2. 我用 `python ... | grep ...` 看输出，`echo $?` 拿到的是 **grep 的退出码**，
   所以前一次「EXIT=0」是假的，掩盖了 python 的失败。

**修法**：
- `cleanup_stale(id_start, new_parts)` 改成按名单删：只删「本轮没有这个 id」
  或「同 id 但文件名变了」的文件，每轮通常删 0–5 个；
- 跑生成器时直接 `python -u ... > log 2>&1` 再单独取 `$?`，不再接管道。

**教训**：管道会吃掉退出码；凡是「判定成败」的地方，先看进程自己的退出码。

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


---

## P18 按府界重建：六个坑（2026-11-10 晚）

这轮从「切分」换成「按 1820 府界重建」，一口气踩了六个，全部已修，
记下来是因为下一次改地图还会犯同类的错。

| # | 现象 | 根因 | 修法 |
|---|---|---|---|
| 1 | 合并后 212 个省，只有 101 个用回原版 id，2 个原版 id 没有像素 | 贪心指派：两个 id 抢同一单元，输的那个没人要，成了「有历史文件、没地」的死省 | 改成匈牙利指派（`scipy.optimize.linear_sum_assignment`），103 个 id 必须全部有主 |
| 2 | 原版 684（Hangzhou）落到「严州府」头上 | 指派只看像素重叠。原版杭州府的色块里，严州占得比杭州多 | 同名加 10000 奖励（重叠最多 1500 px，压得住），684 回杭州府 |
| 3 | 云南的省按广州的气候、陕西的省按江南的地形 | 复用的原版 id 默认保留原版的气候/地形/贸易归属，但省已经换了地方 | 先把这批 id 从 climate/continent/terrain/tradenodes 里全部抹掉，再按新单元的源省重挂 |
| 4 | 切出来的卫所是标准正圆 | 直接按半径取圆 | 半径加两个谐波（r0·(1+0.18sin3θ+0.12sin5θ)），相位由名字派生 |
| 5 | 补缝补完还有 441 px 没有归属，全是离岛 | `distance_transform_edt(miss)` 求的是「最近的未标记像素」，离岛四周是海（未标记），取回来还是 0 | 改成对 `lab==0` 求最近**已标记**像素 |
| 6 | 删空 area 时把 `netherlands_area` 等原版本来就空的块也删了，region 指向不存在的 area | 判据写成「最终为空就删」，没区分「这次被清空」和「本来就空」 | 只删 `orig_areas[name]` 非空、最终为空的块 |

另外两条不算是坑，但值得记：

- `terrain.txt` 里没有 `plains` 这个块（叫 `farmlands`）。回退值写错会静默少挂一个省，
  是 `_local/verify_rebuild.py` 的「地形覆盖」检查抓出来的。
- 参考 mod「天朝日不落」的 `provinces.bmp` 是 6400×2560，我们是 5632×2048。
  省界的锯齿感一半来自分辨率，不是画法问题；这点在交付时要说清，不能拿它当「画得不好」的借口。

---

## P19 覆盖原版 .txt 时加了 BOM，游戏启动直接报错（2026-11-10 23:59）

**现象**：用户进游戏，加载期报错打不开。`error.log` 822 行里 **201 条 Parsing Error**，
全部指向同一个文件 `common/government_reforms/01_government_reforms_monarchies.txt`，
外加几十条 `Government reform tag not found: xxx_reform`。

**根因**：上一轮为把天朝 `governing_capacity` 500 改 2000，用
`open(..., encoding="utf-8-sig")` 读、`encoding="utf-8-sig"` 写。原版这个文件**没有 BOM**，
而 `utf-8-sig` 写出时会**主动加** 3 字节 BOM（`EF BB BF`）。

该文件第 1 行原本是一个空行，第 2 行是 `monarchy_mechanic = {`。加了 BOM 之后，
解析器把 BOM 当成一个待赋值的名字，第 2 行的 `=` 就成了多余的 token：

```
Parsing Error. Unexpected token: =, near line: 2
Parsing Error. Unexpected token: feudalism_reform, near line: 19
...
```

即**第 2 行起整个文件就废了**，201 条报错是它的连锁，后面 6727 行往后的 reform
定义全被丢掉，所以大量 `reform tag not found` 跟着出现。

**为什么我的验证没抓到**：我上一轮的检查是「`difflib` 逐行 diff，只差第 516 行 1 处」，
结论是「安全」。但那次 diff 是**把两个文件都 decode 成字符串之后**比的，
`utf-8-sig` 解码会把 BOM 吃掉——**验证方法本身掩盖了被验证的缺陷**。

**修法**：读原版 `rb` → `decode("utf-8")`（不带 sig）→ 只替换目标那一处 → `encode("utf-8")` 写 `wb`。
结果：150868 → 150869 字节（只多 1 个字符），开头字节与原版完全一致，无 BOM。

**规则（写下来别再犯）**：

| 文件类型 | BOM |
|---|---|
| 原版 `.txt`（common / events / history / map / decisions） | **绝对不能有**。原版绝大多数没有，覆盖时一律按字节改，不要用文本模式读写 |
| `localisation/*.yml` | **必须有**（`EF BB BF`）。这是 EU4 本地化的格式要求，`tools/eu4_loc.py encode` 就是专门加它的 |

**验证方法上的规则**：比对「我改过的原版文件」和原版时，必须比**字节**（长度、首字节、首个差异偏移），
不能只比 decode 之后的文本——文本层会把 BOM、换行符、行尾空格这些差异吃掉。

---

## P20 修正名写错，引擎静默丢弃：功能完全不生效，但游戏不报错（2026-11-11 00:10）

**报障**：用户问「这两个是什么修正为什么没生效，比如我发现遵从春秋让意识形态增加都没生效」。

### 两处确凿错误

| 位置 | 原来的写法 | 问题 | 改成 |
|---|---|---|---|
| `event_modifiers/zz_lixue_guoshi.txt:36` | `improve_relations_power = 0.1` | 这个修正名**不存在**。EU4 wiki 的 Modifier list 里「改善关系速度」叫 `improve_relation_modifier`（1.18 起，乘法型）。`improve_relations` 在 exe 里只作为界面元素名出现（`improve_relations_window`、`stop_improve_relations_command`），不是修正 | `improve_relation_modifier = 0.1` |
| `event_modifiers/zz_lixue_paths.txt:15` | `missionary_strength = 0.01` | `missionary_strength` 是**省份作用域的触发条件名**，不是国家修正。原版 13 次全部出现在 `any_owned_province = { ... missionary_strength = 0.01 }` 这种 trigger 里（`estate_agendas/001_brahmin_agendas.txt:154`）。国家作用域必须写 `global_missionary_strength` | `global_missionary_strength = 0.01` |

**为什么"没生效"**：Clausewitz 遇到不认识的修正名，只在 `error.log` 写一行
`Unknown modifier. Type: "xxx"`，然后**把整条丢掉**。整个修正块里那一条等于不存在，
游戏不崩、不进游戏根本发现不了。

### 顺手做了一次全量排查

拿「原版所有 .txt 里出现过的 `键 = 数值`」当白名单（1439 个键；只算国家作用域的目录是 1121 个），
扫 `mod/common/{event,static,triggered}_modifiers/` 下全部 5 个文件：

- 修之前：只有 `improve_relations_power` 一个不在白名单
- 修之后：**0 个**

`missionary_strength` 这条白名单抓不到（原版确实用过它，只是当 trigger），
是 `error.log` 里那两行 `Unknown modifier` 直接指出来的。两种手段要一起用。

### 我在这一轮里自己也错了一次

一开始我用 `grep "religious_school = {[^}]*}"` 得出「原版从没有块形式，0 次」，
据此判断 `zz_lixue_yearly.txt` 里的 `religious_school = { group = X school = Y }` 是错的写法。
**这个结论是错的**：那条正则是单行匹配，块形式是多行的，所以全被漏掉。
改用多行搜索后，原版其实有 **130 处**这种写法（`estate_privileges/01_church_privileges.txt:2051` 等）。

**规则**：判断「某写法存不存在」不能用单行正则，必须多行搜索（`re` 去掉 `.` 不跨行，或直接找 `关键词\s*=\s*\{`）。

---

## P21 positions.txt 的 Y 轴是翻转的，我直接写了像素坐标（2026-11-11 00:15）

**报障**：用户截图「大 bug，兵种不在地图上，漂移了！在海上了都」。图上部队和城市图标
成片压在东海南部、台湾周边的海面上。

**根因**：`positions.txt` 的坐标系与 `provinces.bmp` **Y 轴相反**：

```
y_pos = 地图高(2048) − y_像素
```

`rebuild_han.py` 里 `cx, cy = xs.mean(), ys.mean()` 直接把像素坐标写进 position，
于是**所有**汉地省份的城市 / 部队位置整体垂直翻了一圈。顺天府像素 y=725，
被引擎解释成 y=1323，即北纬 13° 上下的南海。

**怎么确认的**（不能只看自己的产物）：拿原版 positions.txt 里同名省份的坐标对照——

| 省 | 原版 positions | 我写的像素 | 相加 |
|---|---|---|---|
| 1816 顺天 | 4635, **1319** | 4631, **725** | 2044 |
| 1821 应天 | 4661, **1180** | 4663, **868** | 2048 |
| 684 杭州 | 4678, **1151** | 4676, **899** | 2050 |

三组都严格等于地图高 2048，说明只差一个 Y 翻转，X 不用动。

**修法**：`cy = MAP_H - ys.mean()`，`MAP_H = arr.shape[0]`。改完重新生成，对比如下：

| 省 | 修后 | 原版 | 差 |
|---|---|---|---|
| 1816 | 4631.4, 1323.1 | 4635, 1319 | ~4px |
| 1821 | 4663.4, 1179.8 | 4661, 1180 | ~2px |
| 684 | 4676.0, 1149.1 | 4678, 1151 | ~2px |

残差来自「用色块质心」vs「原版手工摆的城市图标位置」，2–4 px 属正常。

**我为什么之前没发现**：上一轮我做过一次「坐标是否落在自己色块内」的校验，212 个省里
209 个通过。**那个校验是自洽的**——它用像素坐标去查 provinces.bmp，两边都是像素坐标系，
所以一起错也照样通过。教训：**校验必须跟外部参照物对齐**（这里是原版 positions.txt），
只用自己的产物互相比对，错了也验不出来。

**规则**：以后凡是往 `positions.txt` 写坐标，Y 一律 `地图高 − 像素 y`。
另外 `rebuild_han.py` 的 `--only=positions.txt` 正好能只重写这一个产物，这次就是用它修的，
`provinces.bmp` / `area.txt` 等 11 个产物一个字节没动。

---

## P22 正则没加边界，把 `set_religious_school` 改成了 `set_has_personal_deity`（2026-11-11 01:10）

**现象**：把六经从「学派」改成「个人主神」时，用正则

```python
religious_school\s*=\s*\{\s*group\s*=\s*lixue_group\s*school\s*=\s*lixue_school_(\w+)\s*\}
```

替换成 `has_personal_deity = lixue_jing_\1`。意图是改「判定」，结果连「设置」一起吃了：
`set_religious_school = { ... }` 里包含 `religious_school = { ... }` 这一段，
于是 12 处 `set_religious_school` 全变成 `set_has_personal_deity`。

**为什么当场发现了**：替换后打印「判定 20 处、设置 0 处」——设置应当是 12 处，
0 就说明被前一条吃了。改回 `change_personal_deity` 后 lint 通过。

**规则**：替换「某关键字 = {」这类片段时，正则前面必须加边界（`(?:^|[^a-z_])` 或 `\b`），
因为目标词常常是另一个词的后缀（`religious_school` / `set_religious_school`）。
**并且替换完要打印两类计数**，计数与预期不符就是吃错了，不能只看「替换成功」。

---

## P23 反复丢失用户指令 + 用「做不到」搪塞被点名的机制（2026-11-11 19:xx）

**现象**：西南任务链一轮里，用户早先说过的指令被反复丢：
- 开局写一个事件二选一（开战/安抚），安抚是「失去威望 + 割地 + 成为朝贡国」——我记反成「明获得土地」。
- 「分离主义」原版有（`add_nationalism`），我甩「没有独立 separatism effect」。
- 「汉化」原版有（`update_entire_culture_group` / `change_culture = $culture$_new`），我甩「做不到，文化组是静态定义」。
- 用户点名「查莫卧儿任务书」「参考汉化越、藏」，我没去查就先下了「做不到」的结论。
- 把任务做进 Desktop 的 eu4_forge 包，而不是 ming-lixue 仓库（用户明确给了 GitHub 仓库链接）。

**为什么**：① 会话靠压缩摘要延续，早期指令被摘要压掉，我既不翻原文（`AUTHORITY.md` / 用户消息原文）就凭记忆猜；② 遇到「我不会/没查到」就停在「做不到」，而不是把它当「待查项」去原版 grep（违反 AGENTS §6、§9.2）。

**规则**：
1. 用户点名的机制（查哪个文件、参考哪个 mod），**先 grep 到文件+行号再说话**，没查到就写「没查到」，不许说「做不到/引擎不支持」。
2. 分离主义 = `add_nationalism`（effect）/ `nationalism`（trigger）；自治度 = `local_autonomy_above_min`；吞并 CB = `cb_annex`；统治者属性 = `change_ruler_stat`。这些已全部写进 `ref/notes/ENGINE-FACTS.md`「任务树/西南」节，以后做任务树直接查表，不许再逐条问。
3. 「割地/河流为界/文化名」这类**没定死的**，标 `[AI 数值]`/`[AI 命名]` 先落地再等用户调，不许无限追问卡住不动。
4. 改代码前先确认「改的是哪个仓库/哪个目录」——用户给过 GitHub 仓库链接就以仓库为准，不往别处写。

---

## P24 容量 clamp 下限方向写反 + 变量对变量 clamp 的引擎边界（2026-11-11 19:xx）

**现象**：把容量机制从「对称四档」改成「两个独立变量 max/min」时，下限夹取的 if 链方向写反了（`NOT check_variable min value=-30` 命中就夹到 -30，而不是判断 min 放宽到哪一档再夹到那一档）。

**根因**：引擎没有 `clamp_variable`，`check_variable` 的 value 只能是字面常量（全原版 0 例 `value = @var`），所以「把 yishi 夹进 [min,max]」不能变量对变量，只能写死 5 倍数档位链。档位链方向：上限「从大到小找 max 档」，下限「从最宽（-100）往上找 min 档」，两者方向相反，容易写反。

**规则**：写档位夹取时，上限/下限的 else_if 链方向必须相反（上限 100→30 递减、下限 -100→-30 递增），写完用「假设 max=35/min=-50、yishi 越界」两个例子脑内跑一遍验证。

## P25 切新省只写了新文件，忘了旧文件与重名（2026-11-11 20:xx）

**现象**：切麓川本土（2166 → 干崖司/陇川司/孟卯）后，第一版 `mod/history/provinces` 里同时存在
`660 - Sibsongbanna.txt`（旧，owner=MMA）和 `660 - Xishuan Banna.txt`（新，owner=MNG）；
loc 里 `PROV660` 和 `PROV2165` 都叫「车里司」，两个省重名。

**根因**：两条都跟「地图上多出一个省」有关，但都不在脚本报错范围里：
1. 同 id 两份 history，游戏按文件名顺序读，谁最后读谁生效，不报错、只是归属看着随机；
2. 省份中文名取自 loc，与 CHGIS 单元名/旧 plan 名并存时没人查重——`660` 的旧名是上一版
   `gen_province_map.py` 留下的（那版把 660 切成孟连司+车里司），而 `2165` 的单元名也叫车里司。

**规则**：切/改省份后必须做两件事，做完再看地图：
1. `ls mod/history/provinces/ | grep "^<id> "` 只能有一条；旧名字那份挪 `_local/trash_stale`，
   不许手删（`split_luchuan.py` 已自动做）；
2. 把新 loc 的 `PROV*` 全量取出来查重名（`python -c` 十行），重名要么改名要么确认是史实同名的两个府。
   本轮的处理：`2165` 单元改名「普洱府」、`660` 留「车里司」（`data/ming_units.json` + `dev_table.json` 同步改键）。

## P26 写了不存在的触发器 `any_war`，还把「面板只显示两个任务」当成地图问题（2026-11-11 21:xx）

**现象**：游戏里大明任务面板只显示「四讨麓川」「渡河立碑」两个，另外两个（安抚缅甸、三宣六慰）不出现；
右侧还挂着原版「香料贸易 / 丝绸之路」。

**根因**：两件事，都不是 UI 问题。
1. `lixue_duhelibei` 的 trigger 写了 `any_war = { war_score = 99 }` —— **引擎没有这个触发器**。
   error.log 明确报 `Unknown trigger type. Key: any_war, near line: 7538`，然后解析器失步，
   紧跟着把 `lixue_anfumian` / `lixue_sanxuanliuwei` 整块当垃圾丢了（报 `Key: lixue_anfumian` 为未知 trigger）。
   一个坏触发器毁掉后面整段任务，这就是「只显示两个」的原因。
2. 右侧两条是原版 `missions/Asian_Missions.txt`（`asian_missions`，slot 5，`generic = yes`，
   potential 只要求「首都在亚洲」）。上一轮只关了 slot 2/3/4 的通用任务，漏了这一条。

**规则**：
1. 任务/事件写完后**必须看 `Documents/Paradox Interactive/EU4/logs/error.log`**，只看 lint 不算验证——
   本项目 lint 只查括号与编码，查不出「触发器名不存在」。日志里 `Parsing Errors. File: <我们的文件>`
   一律当失败处理。
2. 引擎没有的触发器不要凭印象写：`any_war` 不存在，战争分数用 `is_in_war = { attacker_leader/defender_leader = TAG  war_score = N }`
   （原版 `DOM_Chinese_Missions.txt:2549`、`AFR_Kongo_Missions.txt:827`）。
3. 关通用任务不能只关 `00_Generic_missions.txt`：凡是 `generic = yes` 且 potential 能被大明满足的
   series 都要查一遍（用 `grep -rn "generic = yes" missions/` 起手）。

## P27 删 area 不知道会毁掉原版脚本的解析（2026-11-11 22:xx）

**现象**：地图重建后 error.log 里 33 条 `Unknown effect/trigger type`，`missions/DH_Mughal_missions.txt`
后面跟 9 条 `Unexpected token: mug_*`；`MND_Vietnamese_Missions.txt` 报 `guangdong_area` 为未知 effect。

**根因**：`tools/rebuild_han.py` 按 CHGIS 府界重画后，20 个旧大区名从 `map/area.txt` 消失，而原版
脚本里有两类引用，行为完全不同：
1. **作用域形式** `NAME_area = { type = all … }` / `NAME_area = { add_permanent_claim = ROOT }`
   → 报 Unknown 类型，**解析器失步，同文件后续内容全丢**（一个坏名字毁一整份文件）；
2. **参数形式** `area = NAME_area`、`give_claims = { area = NAME_area }` → **不报错、静默失效**。
   大明「明末危机」灾难的触发条件就是第 2 类（`events/disaster_ming_crisis.txt:340`），漏了不报警。

**规则**：
1. 本项目 `lint.py` 只查括号和编码，**查不出「名字不存在」**。动过地图/area/region 之后必须看
   `Documents/Paradox Interactive/EU4/logs/error.log`，并且只认「根因行」——
   `Unexpected token` 是级联噪音，真正的根因是同一文件里第一条 `Unknown … type`。
2. 别用「跑通了 lint」当验证。lint 通过 ≠ 引擎解析通过。
3. 用户 2026-11-11 定调：不可能为了兼容保留旧省份，只能改原版任务。所以处理方式是
   **先写忽略层止血**（`tools/make_area_stubs.py`），再逐处把引用改成新 area/region——
   两步都要做，忽略层不是终态。

## P28 任务不显示：trigger 里写了 effect 专用的作用域 + position 当序号用（2026-11-11 22:xx）

**现象**：游戏里大明任务面板只有「四讨麓川 / 渡河立碑 / 安抚缅甸」，第四个「三宣六慰」不出现；
且三个任务挤在最左一列纵向排成一串，右侧大片空白。

**根因（两个，都在我们自己的文件里）**：
1. `lixue_anfumian` 和 `lixue_sanxuanliuwei` 的 `trigger` 里写了 `every_country` / `every_province`
   / `every_owned_province` —— 这三个是 **effect 作用域**，trigger 里不存在。error.log：
   `Unknown trigger type. Key: every_country, near line: 7574`，解析器失步后把 `lixue_sanxuanliuwei`
   整块丢弃。**不是「语句没写」，是写错了作用域。**
2. `position` 当成 1/2/3/4 的序号写。它其实是**层号**：同层任务必须写相同值才会横向并排
   （原版 84 个任务的分支后继全部同值）。所以渡河(2)/安抚(3) 被拆成两行，看上去像纵向一列。

**规则**：
1. trigger 里只用 `all_*` / `any_*`；`every_*` 只出现在 effect 里。`if = { limit = { … } }` 的 limit
   也是 trigger 上下文。
2. `position` 按「第几层」填，同层同值。
3. 判断任务面板「显示不全」的正确顺序：先看 error.log 有没有我们文件的 Parsing Error，
   再看 position 分层，最后才怀疑 UI。这次前两条都中了，UI 那条只是附带（面板本来就够宽）。

## P29 从「原版都写 required_missions」反推出「前置没做完就不显示」（2026-11-11 23:xx）

**现象**：用户报「三宣六慰这条线做完了但不显示」。我判定是 `required_missions` 未满足导致不显示，
**把四个任务的前置全部清空**，四个任务变成互相独立。

**根因**：`required_missions` 只管任务之间的连线与解锁，**不影响显示**。用户一张开局截图证伪：
三宣六慰的 `required_missions` 明明写着「渡河立碑 + 安抚缅甸」，1444 开局照样显示在面板上。

**处理**：commit `49dae5f` revert；该结论写进 `~/.workbuddy/AGENTS.md` P0.4「已证伪记录」。

> 补记（2026-11-13）：上面那条「已证伪记录」原先只存在仓库外，按 `AGENTS.md` §15 已抄进仓库，
> 位置在 `ref/notes/ENGINE-FACTS.md` 的「已作废」表（「`required_missions` 未满足就不显示」一行）
> 与 `src/missions/README.md` 的「已验证的坑」表。仓库内即可读到，不必再去翻本机目录。

**规则**：
1. 字段语义**必须实测**，不许从「原版都这么写」反推。原版这么写可能只是习惯或为了连线美观。
2. 面板「显示不全」的真因顺序：① error.log 里我们文件的 Parsing Error（P28）→ ② `slot` 列划分
   → ③ 面板宽度。`required_missions` 不在这个序列里。
3. 反例检查：如果结论成立，开局那张截图上的三宣六慰就应该**看不到**——它明明在，结论直接作废。

## P30 两个静默失败：create_subject 的 scope 写反、opinion_modifier 名字不存在（2026-11-11 23:xx）

**现象**：
1. 三宣六慰奖励面板显示「把**明**变成朝贡国」——被变成属国的是自己。
2. 事件里的好感奖励显示 **−50**，而代码写的是 +50；换一个「负好感」的写法又变成取不到值。

**根因**：
1. `create_subject` 的**当前 scope 是宗主**，`subject =` 才是被变的那个。写成
   `MMA = { create_subject = { subject = ROOT } }` 就是「让麓川把明收为属国」。
   正确写法照原版：`ROOT = { create_subject = { subject_type = X  subject = PREV } }`
   （`EMP_Hansa_Missions.txt:1222-1224`、`Malacca_Missions.txt:433-438`）。
2. 我用的 `opinion_favorable` / `opinion_hostile` 在原版**不存在**。`add_opinion` 的 `modifier`
   指向不存在的名字时**不报错**，面板回落成一个莫名其妙的数值（看到 −50）。
   自定义要写在 `common/opinion_modifiers/` 里，字段是 **`opinion = N`**（不是 `value`），
   照原版 `00_opinion_modifiers.txt:13-15` 的 `rival = { opinion = -100 }`。

**规则**：
1. effect 的 scope 归属，先找**原版最接近的那一个用例**逐字对，不靠记忆。
2. 引擎对「名字不存在」普遍**静默**：opinion_modifier、event_modifier、subject_type 都是。
   表现是数值怪 / 文案空，不是报错。所以新增自定义名字时，必须同时确认**定义文件 + 本地化键**
   两处都在，并且用 `grep` 数出命中。
3. 面板数字与代码不一致时，先怀疑「取不到值回落默认」，别怀疑算术。

## P31 把「单宗教各有奖励」改成按组：没查全库 + 顺手改未被点名的东西（2026-11-14）

**现象**：提交 `e3d0951` 时把 `harmonized_animism → harmonized_pagan`、`harmonized_hinduism → harmonized_dharmic`、`harmonized_sunni → harmonized_muslim`，提交信息还写「修正 3 个原版不存在的修正名」。用户 17:11：`[用户 2026-11-14 17:11]`「设计意图几乎是白字黑子，按单宗教融合，不拆原宗教组，单宗教各有奖励（先批量随机生成），为什么你要改回去。」

**根因**：
1. 只查了原版 `common/event_modifiers/00_event_modifiers.txt`，三个名字不在里面就判「不存在」；**没查本仓库** `src/religion/common/event_modifiers/zz_lixue_harmonized.txt` —— 那里三个都有定义，文件头写明是用户 11-11 要求的「批量生成单宗教奖励」。
2. 没被要求改修正名，属于顺手改（scope-guard「必须停下来问」）。
3. 改的方向恰好把「单宗教」换成「组」，与用户 11-14 01:33 原话相反，属于用近似机制顶替被点名机制。

**处理**：
- 三个名字已改回单宗教定义。
- 测试任务的落盘改动（新建测试事件文件、modules.json 登记）全部撤销。
- 越权范围逐项登记在 `docs/DECISIONS.md` D-0046，处置等用户裁决；AI 不再自行回滚或保留。

**规则**：
1. 判定「某名字不存在／某字段没定义」前，必须全库 grep 定义文件，不能只查原版。
2. 换 `harmonized_*`（以及任何带业务语义的名字）前，先读它所在文件的头注释——那里常写着用户要求。
3. 用户点名的机制（单宗教融合／不拆原组／单宗教各有奖励）不许用「效果差不多」的组级写法顶替。
4. 新建文件前先查同类文件是否已有：`src/court/events/zz_lixue_test.txt` 早就存在且用了 `namespace = lixue_test`。

## P32 断言协议违规：合流诸端"显示正确"结论（2026-11-15 01:30）

用户 01:28 报「合流诸端不实时更新」，我拿着存档里 flag 齐全这一条证据，直接写成三个陈述句：
「显示那一刻是对的」「重新点就会重拼」「DEBUG 标 66 是层叠窗口的观感误导」。
三句都没有渲染层的实测支撑：没让用户先关窗重开再判定、没查 EU4 事件窗是"弹出时刻快照"这一
机制、没解释 debug 标签就断言为误导。触发协议：陈述句 0/3 核查。
用户 01:55 原话：「你违反了断言协议」。
教训：存档数据层正确 ≠ 界面渲染层正确，中间隔着引擎的窗口快照机制，必须分开取证。

## P33 擅自重构用户明文写定的触发链 + 撞名不报（2026-11-15 02:31–02:49）

**用户明文（上一轮）**：「夷灭瘸跛：以下条件至少满足一个：帖木耳不存在／帖木耳是明属国
（不是朝贡国）。效果：触发事件[重返中亚]」。
**用户复述（02:49）**：「我明文写西出阳关触发夷灭瘸跛事件，任务夷灭瘸跛触发重返中亚，
你改成了什么？」

**我实际做的**（越权，已按用户明文全部改回）：
1. 新拓扑里出现名为「夷灭瘸跛」的任务节点后，我把它当成「事件升格」，
   默认原事件 lixue_oir.9 应当消失；
2. 于是把该事件的「宣战 + 中亚宣称」搬进任务 `lixue_xichu_yangguan` 的 effect；
3. 把 id `lixue_oir.9` 改作「重返中亚」，用 10 号新开「明使到来」。
结果：用户写定的两级（任务西出阳关 → 事件夷灭瘸跛；任务夷灭瘸跛 → 事件重返中亚）
被我压成一级（任务西出阳关 → 任务夷灭瘸跛 → 事件重返中亚），事件正文与效果错位，
且事件 id 被挪用。

**撞名**：任务与事件都叫「夷灭瘸跛」时，我未提醒、未给候选，直接以「合并」处置。
用户原话：「违反协议，重名应该提醒和建议修改，你私自拍板是越权」「这是重大越权」。

**成因（机制缺口，不是态度）**：
- 拓扑 JSON 只写节点与 `requires`，不写「谁触发哪个事件」；触发关系只存在于用户原话里，
  我没有把原话抄成「任务｜事件｜原句」三列表就直接动手。
- 拓扑节点的「普通任务／分支任务」标注被我误读成「事件可以升格为任务」。

**措施（可执行）**：
1. **撞名先查后报**：新增或改名任何界面标题前，跑
   ```bash
   comm -12 \
     <(grep -h '^ [a-z_]*_title:0 ' _local/zz_lixue_*_l_english.yml | sed 's/^ [^:]*:0 //' | sort -u) \
     <(grep -h '^ [a-z_]*\.[0-9]*\.t:0 ' _local/zz_lixue_*_l_english.yml | sed 's/^ [^:]*:0 //' | sort -u)
   ```
   输出里凡属本次改动的行 → 停下，把撞名两边（键名 + 中文名）列给用户，由用户定名。
   2026-11-15 02:50 实跑输出 8 行：`Mod 介绍 / 华夷偏向 / 土木之变 / 夷夏归一 /
   夷灭瘸跛 / 理学状态 / 用夏变夷 / 重尊经学`——其中 7 条早于本轮即存在（含任务
   `lixue_tumu_zhibian` 与事件 `lixue_oir.3` 同名「土木之变」），本轮新增的只有
   「夷灭瘸跛」一条。**已在案的 7 条未动，等用户判。**
2. **触发链先列表**：凡「A 触发 B」的分层，动手前抄成 `任务 id | 事件 id | 用户原句`
   贴进汇报；不得压平层级、不得合并对象、不得挪用事件 id。本线现表见
   `EVENTS-INDEX` 每条事件的「触发」字段。
3. **拓扑节点先定性**：拓扑里标「普通任务／分支任务」的才是 mission；事件必须另找用户
   原句，不许由我推定某事件应升格或被吸收。

**撞名处置结果（2026-11-15 02:57 用户定）**：事件改名「声罪西讨」（采用候选之一），
任务名「夷灭瘸跛」不动（拓扑名不碰）。代码、注释、EVENTS-INDEX 已同步。

**当时给的候选**（留档）：
- 改事件（推荐：拓扑里的任务名不动）：「声罪西讨」／「问罪河中」／「西讨之诏」
- 或改任务：「瘸跛既伏」／「河中底定」／「西陲无跛」

## P34 把「一条实现不行」推成「功能做不到」：没查 customizable_localization 就断言正文放不了动态列表（2026-11-15 02:20–02:52）

前半段是对的：02:20 我确认「事件多段 desc 只渲染第一个匹配块」，有 1445.1.1 存档三 flag + 同刻截图
双路实测支撑，也按流程写进了 `ENGINE-FACTS.md`。错在下一步——由这一条推出
「引擎约束：正文放不了动态列表」，并给了两个降级方案（A 撤正文、明细搬回 option tooltip；
B 正文只放计数），把「替换被点名的载体」当成了唯一出路。

用户 02:52 原话：「A/B都是你在抱怨啊，正文你不可以直接再写个映射去获取吗？重新查阅。
不能自己写tooltip获取然后排吗？为什么只能在悬停」

重查时只多跑了一条 `ls $GAME/customizable_localization/`，就看见原版 **251** 个 `defined_text`
——1.20 起就有的 customizable localization，wiki 明写可用于 event descriptions。
我以为「做不到」的东西，是我没查过的一个原版目录。

**错在哪**：
- 「desc 多块不拼接」是**一种实现不行**，不等于**这个功能做不到**。把单点机制失败推广成能力边界。
- 违反仓库 `AGENTS.md` §9.2「引擎不支持不是结论，是待查项」；也违反用户级 `P0.1`（拿限制当理由降需求）。
- 与 P32 的区别：P32 是**证据不足就下结论**（数据层 → 界面层的跨越没取证）；
  P34 是**证据正确、推广范围错误**。两次共性更值得记：我把「我查到的那一层」当成了「全部层」。

**措施（可执行）**：
1. 写「做不到 / 只能」之前先做**目录级排查**，不许只翻本次用到的那个文件夹：
   ```bash
   G="/c/Program Files (x86)/Steam/steamapps/common/Europa Universalis IV"
   ls "$G" "$G/common" | grep -iE "custom|loc|gui|scripted|on_actions"
   ```
   本次只要跑这一次，`customizable_localization` 就会出现在眼前。
2. 说「只能悬停」之前先问：这条信息能不能用 bracket command（`[Root.…]`）承载？
   loc 是万能文本出口（事件正文/标题/选项、决议、tooltip 都行），先想它，再谈降级。
3. 提降级方案时，汇报里必须写「查了哪些替代机制、各自为什么不行」；一条都没有就不许提降级。


## P35 用 `change_subject_type` 把朝贡改附庸：漏 DLC 守卫，效果整条不执行（2026-11-25）

`lixue_oir.20` 选项一原写 `change_subject_type = { subject_type = lixue_vassal }`，
以为 `events/ColonialNation.txt:4679` 有先例就够；实际该效果是 DLC 检查效果，
脚本未写 `has_dlc` 守卫时**不执行、也不报 Unknown effect**：

```text
[dependencyeffects.cpp:159]: Script error! Script Object Token: "change_subject_type",
Context: "lixue_oir.20.a", Error: Script should DLC check Mandate of Heaven OR Art of War OR Leviathan.
```

实测表现：事件照弹、独立倾向 −10 照生效，属国类型不变——玩家看到的就是「没变成附庸」。

**错在哪**：
- 只抄了效果名，没读原版那条用例的上下文（它同样需要 DLC 环境），也没试跑。
- 本仓库西南线早已写明同类转换用 `create_subject`（`zz_lixue_southwest.txt:85-91`、
  `forge:327-336`），我没去对照就自造了一条更脆的写法。

**措施**：`change_subject_type` 必须包 `if = { limit = { has_dlc = "Leviathan" } ... }` 才会执行
（原版 `events/ColonialNation.txt:4679` 宿主事件 trigger 即 `has_dlc = "Leviathan"`）；
同时保留 `create_subject` 兜底（`zz_lixue_southwest.txt:85-91` 同款）。
