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

## 4 天朝日不落（本机已装）

- 创意工坊 `1728520255`（本机 `steamapps/workshop/content/236850/`）
- 已实测：`common/religions/CE_religion.txt:101` **重新定义同名 `confucianism`**，`aspects = {}` 直接内联在宗教块里，**不存在 `common/religious_aspects/` 目录**。

**可借用的点**：非基督教宗教加 `aspects` 是能跑的（至少不崩）——这点它和书与剑都验证过。

**必须实测的问题**：`aspects` 的**界面**是否对非基督教宗教显示。字段能读不等于玩家点得到。这是动工第一件要验的事。

## 5 四份对比

| | 和谐字段 | aspects | 转化语义 | 版本匹配 | 可借用度 |
|---|---|---|---|---|---|
| 原版 | 保留，唯一机制 | 无 | 点掉即共存 | 1.37.5 | 基准 |
| 书与剑 | 保留，改语义 | **有**（自造套） | 教化→转教 | 1.35 | 高（语义要改） |
| 皇明两百州 | **删除** | 无 | 圣城效果 | 1.3x | 低（最贵） |
| Ming China Flavour | 保留，**拆两条** | 疑自造 | 不明 | **1.37.5** | **最高** |
| 天朝日不落 | 保留 | 有（内联） | 不明 | 1.37 | 中（本机可拆） |

## 6 待办（拆包验证）

- [ ] 拆 `Ming China Flavour`，看「Spiritual / Philosophical」用什么字段实现
- [ ] 拆 `1728520255`（本机已有），确认 `aspects` 的 UI 是否显示
- [ ] 验证：给 `confucianism` 加 `aspects` 后，是否与 `uses_harmony` 冲突
