# 西南土司与「土司」属国类型（M3 设计稿）

**起因**：`[用户 2026-11-14 00:03]`
> 「细化西南土司落在M3期。并根据日不落风云2000年设计新的附庸。卫所问题，现在不是有很大卫所吗」

对应决策：`D-0037`。**本文件是设计稿，代码未落**（M3 动地图时一起做）。
两个工坊 mod 的属国定义是**本机实读**的（路径见 §3），不是我凭印象写的。

---

## 1 先回答「现在不是有很大卫所吗」——是，而且卫所已经是一省一格

`_local/zzzz_lixue_provinces_l_english.yml` 实测，219 个省里以卫所/司/堡命名的是 **28 个**：

| 类型 | 个数 | 名单 |
|---|---|---|
| 卫 | 18 | 大宁卫、榆林卫、甘州卫、肃州卫、凉州卫、西宁卫、宁夏卫、施州卫、建昌卫、松潘卫、安南卫、天津卫、山海卫、威海卫、宁远卫、沈阳中卫、盖州卫、海州卫 |
| 所 | 1 | 宁武所 |
| 司 | 8 | 车里司、永顺司、石砫司、酉阳司、永宁司、水西司、干崖司、陇川司 |
| 堡 | 1 | 镇江堡 |

也就是说 **「一卫一省」这件事已经在跑了**（`ming_units.json` 里 type=卫 10、type=司 6、type=所 1，其余 司/卫 在边地 8 省里）。
你这句话点破的正是关键：**西南土司不该另起一套粒度**，按卫所的办法做就行——一司一省，不再往峒、寨一级切。

> 推论（我按这句改的口径）：M3 土司细化的单位是**宣慰司 / 宣抚司 / 长官司 / 招讨司**各级土司各占一省，
> 与卫所同级。原来 §13 担心的「CHGIS 只到府级、土司界要手工按山河划」，降到「把一个府切成几个司」的量级，
> 不再需要给每个峒寨定界。**工作量从「重做一遍地图」降到「云南边地切 20–30 个单元」。**

## 2 现状（做之前的样子）

- 云南边地目前只有「府」级：麓川切出的干崖司/陇川司是唯一先例（`tools/split_luchuan.py`）。
- 汉地 6 个「司」（永顺/石砫/酉阳/永宁/金川/水西）只是**省名**，没有对应的属国，仍由明直辖。
- 现有自定义属国只有一个：`lixue_vassal`（`copy_from = vassal` + 不占外交槽），给三宣六慰用（D-0028）。
- 所以「土司」现在是**地名**，不是**政治实体**。M3 要把它变成后者。

## 3 两个工坊 mod 的做法（本机实读）

| | 天朝日不落 `tusi_guo` | 风云世纪两千年 `jimi_di`（羁縻地） |
|---|---|---|
| 文件 | `1728520255/common/subject_types/CE_celestial_empire_subject_types.txt` | `2935149060/common/subject_types/gs_subject_types.txt` |
| 底盘 | `copy_from = default` | `copy_from = Chenfuguo_state`（臣服国，其底盘是 vassal） |
| 独立战争 | `can_fight_independence_war = no` | 继承臣服国（= can）|
| 宗主能否打它 | `overlord_can_attack = no` | 继承（= can）|
| 占外交槽 | `takes_diplo_slot = no` | 继承臣服国（= no）|
| 能否被吞并 | **`can_be_annexed = no`** | **`can_be_annexed = no`** |
| 能否被整合 | `can_be_integrated = no` | 继承（= no）|
| 进贡 | `can_send_tribute = yes` | 继承（= no，臣服国不走朝贡系统）|
| 自由渴望 | `base_liberty_desire = -50`（很低） | `-20` |
| 算边界 | `counts_for_borders = no` | 未设（默认 yes）|
| 用宗主宣称 | `can_use_claims = no` | 继承（= yes）|
| 强占地 | `seize_territory = no` | 未设 |
| 外交保护 | `overlord_protects_external = yes` | `no` |
| 能否有属国 | `can_have_subjects_of_other_types = no` | 继承 |
| 力量等级 | `relative_power_class = 1` | 继承臣服国（= 1）|

**两家的共识**（这条最重要）：**土司/羁縻地不能像附庸那样被吞并**（`can_be_annexed = no`），
要收只能走政治程序。这正好是「改土归流」的机制位置。

**两家的分歧**：天朝日不落把它做成「朝贡体系内的土司」（可进贡、不占槽、不打独立战、算内政），
风云把它做成「臣服国的一种」（可打独立战、能拿宗主宣称）。**我们取天朝日不落那一套**，
理由是明代土司在制度上确属「羁縻」而非「藩属」，且我们已有 `lixue_vassal` 覆盖「藩属」这一层。

## 4 我们的类型：`lixue_tusi`

拟放 `src/missions/common/subject_types/zz_lixue_subject_types.txt`（与 `lixue_vassal` 同文件）。
字段全部取自上面两家在 1.37 用过的写法，不引入未验证字段：

```txt
lixue_tusi = {
	copy_from = default

	# --- 图形（沿用原版附庸图标，不新增美术）---
	sprite = GFX_icon_vassal
	diplomacy_overlord_sprite = GFX_diplomacy_leadvassal
	diplomacy_subject_sprite = GFX_diplomacy_amvassal

	# --- 政治属性 ---
	can_fight_independence_war = no		# 土司不举旗；反了走事件，不走独立战争
	overlord_can_attack = no			# 明不能直接打自己的土司（要打先「改土归流」出师有名）
	joins_overlords_wars = yes			# 调土兵从征（明代的「土兵」就是这个）
	takes_diplo_slot = no				# 不占外交槽（与 lixue_vassal 一致）
	can_be_annexed = no					# 不能当附庸吞并——只能改土归流（两家共识）
	can_be_integrated = no
	can_send_tribute = yes				# 进贡（朝贡体系内）
	can_have_subjects_of_other_types = no
	can_use_claims = no
	seize_territory = no
	counts_for_borders = yes			# 与天朝日不落不同：我们的土司在境内，算边界
	overlord_protects_external = yes
	relative_power_class = 1
	base_liberty_desire = -50			# 土司默认很安分（史料：土司之患多在承袭争立，不在谋叛）
	liberty_desire_development_ratio = 2
	trust_on_start = 10
	has_colonial_parent = yes			# 让它在属国地图模式里染色
}
```

### 4.1 与两家不同的两处，以及理由

| 差异 | 天朝日不落 | 我们 | 为什么 |
|---|---|---|---|
| `counts_for_borders` | no | **yes** | 它的土司多在境外羁縻区（不刷边才对）；我们的土司在云南境内，属明的疆域边缘，不刷边会让西南边界缩水 |
| 进贡 | yes | yes（同） | 明代土司「三年一贡」是制度，保留 |

### 4.2 刻意**不**做的

- 不做「土司能升级成藩属」这类 `subject_type_upgrades`：那是给殖民地用的perks 系统，语义不符。
- 不写 `overlord_opinion_modifier = is_tusi_guo`：那需要在 `common/opinion_modifiers` 里新建一个修正，
  而引擎对不存在的名字是**静默忽略**（见 `AI-ERRORS.md` P??），先不加，等 M3 一起补。

## 5 改土归流（唯一的「收」法）

土司既然 `can_be_annexed = no`，就只能走转换。做法用原版效果 `change_subject_type`
（原版用例 `events/ColonialNation.txt:4679`，在属国自己的 scope 里写）：

```txt
# 决议：改土归流（在明的 scope 里点，效果落到属国）
change_subject_type = { subject_type = lixue_vassal }
```

设计口径（待判）：

| 项 | 拟值 | 理由 |
|---|---|---|
| 前置 | 该土司 `is_subject_of_type = lixue_tusi`，且明的意识形态 ≥ +40（华夷应防以上） | 改土归流是「齐其政」的强制面，得先有排他的政治资本 |
| 代价 | 威望 −25、该省 +8 叛乱 5 年、与该土司关系 −100 | 史料：改土归流必反，反必用兵 |
| 结果 | 变成 `lixue_vassal`（可吞并的附庸）→ 再吞并即成为流官州县 | 两步走，避免一键吞并 |
| 反向 | 不做「流官复土」 | 明代极少回退 |

## 6 与 `lixue_vassal` 的分工

| | `lixue_tusi`（新） | `lixue_vassal`（已有） |
|---|---|---|
| 用在哪 | 云南/贵州/四川边地世袭土司 | 三宣六慰、缅甸诸国（D-0028） |
| 能否吞并 | **不能** | 能（`copy_from = vassal`） |
| 独立战争 | 不能 | 能（继承附庸） |
| 史料对应 | 羁縻土司（世袭、不编户、不输赋） | 藩属/附庸（内附而有君臣之分） |

## 7 M3 落地步骤（按顺序，前一步不通不做下一步）

1. **定名单**：从《明史·土司传》与《读史方舆纪要》列云南承宣布政司境内的宣慰司/宣抚司/长官司
   （拟 20–30 个），与现有 219 省对照，标出「已有省」与「要新切」。
2. **切省**：仿 `split_luchuan.py`，一个司一省，边界按府界内再分（不追求精确到峒寨）。
3. **建国家**：给每个土司建一个 tag（`history/countries`），宗教用 `confucianism` 或本地信仰，
   政府改革用土司制（可复用原版 `tribal_federation` 或新建）。
4. **挂属国**：开局 `create_subject = { subject_type = lixue_tusi }`；已在明的土司直接挂。
5. **测试清单**（进游戏逐条看）：
   - 外交面板图标与类型名显示正常（不是裸键名）
   - 土司不占外交关系槽
   - 点不动「吞并」；能点「改土归流」，转成 `lixue_vassal` 后可吞
   - 土司不进独立战争；明被宣战时土司跟战
   - 属国地图模式染色正常

## 8 未验证 / 风险

| 项 | 状态 | 怎么验 |
|---|---|---|
| `copy_from = default` 是否连带 `can_send_tribute` 的 UI 入口 | 未验（天朝日不落这么写且能进游戏） | M3 第 4 步时看外交面板 |
| `lixue_tusi` 是否需要 `sprite` 三行全写 | 未验（原版 53 个类型大多三行都写） | 同上；缺图标就是空白 |
| 土司 tag 数量上限 | 未验 | 20–30 个 tag 属正常量级（原版有 700+） |
| 改土归流后省份是否自动变「流官」（政府改革、自治度） | 未验 | 效果里另加 `add_country_modifier` 或改政府改革 |
