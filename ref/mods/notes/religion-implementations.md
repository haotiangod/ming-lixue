# 儒教机制：原版结构 + 四份 mod 实现对比

> 用途：宗教是当前第一主线（`PRINCIPLES.md` §5），动工前要知道有哪些现成写法可以抄、哪些坑别人已经踩过。
> 本文只记录**技术实现**，不评价设计好坏。所有「可借用」都是 `[AI 判断]`，不是结论。

## 0 原版 1.37.5 的底子（实测，非推测）

`common/religions/00_religion.txt:1553`，`eastern` 组内，儒教整块只有 12 行：

```
confucianism = {
	color = { 214 229 140 }
	icon = 9
	country = {
		tolerance_heretic = 2
		adm_tech_cost_modifier = -0.1
	}
	country_as_secondary = {
		adm_tech_cost_modifier = -0.1
		stability_cost_modifier = -0.1
	}
	heretic = { TAOIST }
	uses_harmony = yes
}
```

三条实测结论：

1. **`uses_harmony = yes` 是儒教唯一的机制字段。** 没有 `aspects`、没有 `religious_schools`、没有 `personal_deity`。原版儒教的所有「内容」都在引擎硬编码的和谐系统里。
2. **`religious_schools` 不是通用流派机制。** 全文件只在 `muslim` 组出现一次（`:865`），内容是「邀请学者」（`can_invite_scholar`、`potential_invite_scholar`），绑定伊斯兰的学派系统。**不能直接搬给儒教用。**
3. **`heretic = { TAOIST }` 是个被忽略的字段。** 原版把道教定义成儒教的「异端」——即同一宗教内部的正统／异端关系，不是宗教之间的关系。这意味着引擎层面已经预设「儒道是一家的两支」。佛教（`mahayana`）则是东方组内的独立宗教。**三教关系有一半已经写在原版数据里。**

`aspects = {` 在原版出现四次（`:335` `:372` `:412` `:2450`），属于基督教组（protestant / reformed / anglican / hussite）。

## 1 书与剑（Sword and Books）

- 创意工坊：完整版 `846671075`；**儒教分支版 `1350253537`**（只改儒教，适合单独取用）
- 作者：红阳 Pioneer
- 1.35 时代，未确认 1.37 可用

**儒教实现（据作者自述 + 商店页）**：

| 做法 | 细节 |
|---|---|
| 用新教信条系统 | 儒教获得 `aspects`，但与基督教不同的一套 |
| 第二宗教系统 + 教化系统 | 「全宗教可教化，无论是否处于东方宗教组」 |
| 教化 = 同化 | 每个被和谐（harmonized）宗教的省份**转成儒教**；新得省份同样生效 |
| 传教士 = 加速器 | 1 个传教士 +25% 教化速度 |
| 传教强度 = 年度和谐 | 2% 传教强度 → +0.5 年度和谐 |
| 新增 10 个宗教 | 都走和谐系统 |

**可借用的点**：把「和谐」从「一次性点掉」改成**持续转化**，并且让传教士参与——这正好解决我们「乙轴/同化速度太慢」的问题（100 年才满，违反 §4）。

**风险**：它把 harmony 用成「转化进度」而非「共存度」，语义方向和我们「用夏变夷」不一定一致。

## 2 皇明两百州（Great Ming Two Hundred Provinces）

- 创意工坊：`2187691560`
- 4 年前，1.3x 时代

**儒教实现**：**删掉原版和谐机制**，另补「东方宗教组内征服圣城效果」。

**可借用的点**：它证明了**整块删掉 `uses_harmony` 是可行的**——如果我们的设计最终不需要 harmony，不必被这个字段绑死。

**风险**：删掉之后，引擎里「harmonized 省份」的一系列硬编码行为（算统一、禁传教、可转文化）也一起没了，要自己补。**这是最贵的一条路**，只有确认不用才走。

## 3 Ming China Flavour

- 1.37.5，v5.3.1（**唯一与我们的游戏版本完全对得上的**）
- 作者：Art of War

**儒教实现**：

| 做法 | 细节 |
|---|---|
| Harmony 改名 | 改叫 **Traditionalism**（传统主义） |
| **一分为二** | 拆成 **Spiritual Confucianism** 与 **Philosophical Confucianism** 两条 |
| 宗教流派 | 给东方组加「Religious schools」，共 10 个 |

**可借用的点**：**「一分为二」正是我们「理学形态」想要的结构**——它用两条 harmony 分支表达「重修为」与「重义理」的分野。这条我们不用自己发明，可以看它怎么做字段（多半是两个变量 + 一组 `country_modifier`）。

**风险**：它说「Religious schools」，但原版 `religious_schools` 是伊斯兰专用——它多半是自造了一套 GUI 或借 `aspects`。**需要拆包确认**。

## 4 天朝日不落（本机已装，`1728520255` V11.0）

已实测 `common/religions/CE_religion.txt`（2169 行）：

- **新定义一批宗教，不是改一个**：`yangmingism`（阳明学）、`jingxueism`（经学）、`kongzism`（孔教）、`gongxueism`，加上重写的 `confucianism`。
- `confucianism` 块的写法：`uses_harmony = yes` + `personal_deity = yes` + **`aspects = { 内联十条 }`** + `aspects_name = LIXUE_ASPECTS` + `harmonized_modifier`。`on_convert` 里直接 `add_harmonized_religion` 补上 mahayana / taoism / animism。
- **「学派」就是「宗教」，而且是带宗教中心的宗教**：`yangmingism` 有 `will_get_center`（宗教中心生成条件），`allowed_center_conversion` 列了儒/孔教/神道/大乘/佛教/经学。等于把**新教改革中心**装到心学上。
- **四套信条（aspects）**：`LIXUE_ASPECTS`（理学）、`RUJIAO_DIANJI`（儒家典籍）、`XUESHI_POWER`、`KEXUE_POWER`。
  - 阳明学的十条是王门宗旨：发明本心、心即理、知行合一、人人尧舜、致良知、心四民说、四句教、事上磨练、简易工夫、一体之仁。
  - **`RUJIAO_DIANJI` 底下是明代人物**：`CE_daru_*` 共 **24** 条，朱升、高启、刘基、宋濂、方孝孺、解缙、金幼孜、三杨、吴与弼、商辂、陈献章、李东阳、杨廷和、夏言、杨慎、高拱、徐阶、顾宪成、孙慎行、陈龙正、钱谦益、顾炎武…… 每条还带一个语录子键（`_yulizi` / `_xunzhizhaiji`）。
  → **把人物做成可选信条**，玩家选一个 = 记住一个人 + 一句主张。这是"幻想重但有知识"最省力的实现法。
- **本地化编码与我们完全相同**：`localisation/replace/CE_religion_l_english.yml`（225 KB）是三字节自编码，且 `§Y` 颜色码与编码并存——**这条回答了之前的一个未知项**（见 §10）。

**必须实测**：`aspects` 的界面是否对非基督教宗教显示。字段能读不等于玩家点得到。

## 5 帝国风云（本机 `3354873804`，周朝题材）

这一家**做的是最彻底的一刀：自建宗教组**。

`common/religions/01_religion.txt`（1240 行）只定义一个组：

```
chinese_religions = {
    harmonized_modifier = harmonized_chinese_religions
    crusade_name = HOLY_WAR_CHINA
    religious_schools = { ... 15 个学派 ... }
}
```

- **它把伊斯兰的 `religious_schools` 拿来装诸子**。15 个学派：`daode`（道德/道家）、`liyue`（礼乐）、`fali`（法理）、`yinyang`（阴阳）、`kaogong`（考工）、`qingmiao`（清庙）、`jinlegalism` / `qilegalism`（晋法家/齐法家）、`simeng`（思孟）、`xihe`（西河）、`bingfa`（兵法）、`zongheng`（纵横）、`jiqiao`（技巧）、`youxia`（游侠）、`yangism`（杨朱）。
- 每个学派的 `on_invite_scholar`：`add_adm_power = -50`，挂一个 7300 天（20 年）的专属修正，`picture = "GFX_icon_muslim_school_xxx"`（**连图标资源名都沿用 muslim 前缀**）。
- 各学派给的修正互相不重叠，等于 15 条"国家路线"：法理给 `yearly_absolutism +0.2`（源码注释"年专制度"）、阴阳给 `stability_cost_modifier -0.1`（"稳定花费"）、考工给 `production_efficiency`、清庙给正统/奉献/共和/部落/功绩**五种政体合法性一起加**、晋法家给 `reform_progress_growth`、齐法家给 `idea_cost`、思孟给 `institution_spread_from_true_faith`、西河给 `global_heretic_missionary_strength`、兵法给军队专业化、纵横给外交官、技巧给 `technology_cost`、游侠给雇佣兵维护、杨朱给外交声望但 `global_unrest` 上升。
- **界面**：`interface/countryreligionview.gui` 比原版多 103 行（3486 → 3589），`countryreligionview.gfx` + `iu_religion.gfx` 补图标。

→ **这是"宗教流派"最完整的一份参考**：字段、动作、图标、界面全齐，而且题材就是中国。

**顺带一个更重要的发现**：这家把 `uses_harmony` 用在了 **roman_religion** 上（`00_religion.txt:26`，`harmonized_modifier = harmonized_roman_religion`）。→ **harmony 不是儒教专属机制，是字段**。

## 6 风云世纪两千年（本机 `2935149060` v18）

`common/religions/` 5 个文件，儒教仍在 `eastern` 组里，但做了三件事：

- **加异端**：`confucianism` 里 `heretic = { LEGALIST0 }`，法家被定义成儒教的**内部异端**（原版这里是 `TAOIST`）。保留 `adm_tech_cost_modifier -0.1`、`free_adm_policy = 1`、`local_missionary_strength -0.02`、`allowed_conversion = { taoist }`。
- **把法家做成独立宗教**：`legalist = { tolerance_heretic 3 / infantry_power 0.1 / governing_capacity 150 / global_unrest 2 / local_autonomy -0.25 / declare_war_in_regency = yes / harmonized_modifier = harmonized2_legalist }`。数值很猛，明显是"另一种玩法"而不是平衡微调。
- **阴阳家也做成宗教**：`geomancer`（阴阳五行）。

→ 它的路线是"**诸子=宗教**"（与天朝日不落的"学派=宗教"同路，但更早，2020–2021 年就在做，源码有作者署名日期）。

## 7 萬方景明（本机 `2334831204`）

`common/religions/hf_religion_group.txt` 里 `eastern` 组约 1762 行起，做了两件事：

- **加了一个平行宗教 `chinese_religion`**（华夏/民间信仰），与 `confucianism` 并存，`allowed_conversion` 指向 `confucianism / jingtian_fazu / taoist / chuanzhu`，国家修正 `all_estate_loyalty_equilibrium 0.1` + `adm_tech_cost_modifier -0.1`。
- 同文件把佛教组扩得很开（`white_lotus` 白莲教、`luoisme` 罗教、`shinto`、`bon` 等都在列）。

→ 路线是"**儒是儒，华夏是华夏**"，不合并、不替换。

## 8 经纬万邦（本机 `3832149216`）

`common/religions/` **目录不存在**，全 mod 零宗教文件。

→ **384 个任务、8 列面板，但宗教一个字没动。** 这说明"任务书做得大"和"宗教重写"是可以完全分开的两件事。

## 9 六条路线对比（现在有六个样本）

| mod | 走的路 | 载体 | 界面改动 | 对我们最有用的点 |
|---|---|---|---|---|
| 原版 | 一个儒教 + harmony | — | — | 基准 |
| **帝国风云** | **自建宗教组 + 15 学派** | `religious_schools` | 改 gui（+103 行） | **诸子=学派，动作=招学者（−50 ADM / 20 年修正）** |
| **天朝日不落** | **学派=宗教 + 宗旨=信条** | `aspects` + CoR | 未查 | **24 位明人做成可选信条，每条带一句语录** |
| **风云世纪两千年** | **诸子=宗教 + 异端组** | `heretic` + 独立宗教 | 未查 | 法家作为儒教内部异端的写法 |
| **萬方景明** | **加平行宗教** | 新 religion | 未查 | 儒与华夏民间信仰并置 |
| 书与剑 | 儒教用新教信条 | `aspects` | 未查 | 信条能跑 |
| Ming China Flavour | harmony 拆两条 | — | — | 1.37.5 版本对齐 |
| 皇明两百州 | 删 harmony | — | — | 反面样本（最贵） |
| **经纬万邦** | **完全不碰宗教** | — | — | 证明任务与宗教可解耦 |

## 10 三条更正（推翻我之前的说法）

| 我之前的说法 | 实际 |
|---|---|
| 「`religious_schools` 是伊斯兰专用，不能给儒教做流派」 | **错**。帝国风云在 `chinese_religions` 组里定义了 15 个学派并跑通。但**要改 `countryreligionview.gui`**，否则界面不出 |
| 「harmony 是儒教专属」 | **错**。帝国风云给 `roman_religion` 加了 `uses_harmony = yes`。它是字段，不是宗教属性 |
| 「三字节自编码可能不认 `§Y` 颜色码」 | **可以共存**。天朝日不落 225 KB 的本地化全是三字节 + `§Y`，两者并存 |

## 11 待办

- [ ] 拆 `Ming China Flavour`，看「Spiritual / Philosophical」用什么字段实现
- [ ] 实测 `aspects` 的界面是否对非基督教宗教显示（书与剑、天朝日不落都只证明了"不崩"）
- [ ] 实测帝国风云的 `religious_schools` 界面：它的 gui 改动是哪 103 行，能否只搬这部分
- [ ] 确认 `will_get_center`（学派=宗教时的宗教中心）在我们这套 harmony 语义下会不会打架
