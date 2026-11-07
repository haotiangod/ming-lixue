# 试验 01：aspects + piety 兼容性

`[AI 2026-11-07 17:07 起]` 本文记录一次**技术试验**，不是设计定稿。所有命名、数值、修正方向均为占位，等用户拍板。

## 1 用户指令（原话）

> 我们想法是类似兼容的，你看基本很多也有，做一个类似学者或者兼容机制，选择几个选项：五经遵从：1.无所偏私，2.遵从春秋……，6.
> 同时天主教的面板可以照抄一下，女仆之国等都做到了，几个buff后面写
> 同时在把伊斯兰教的虔诚也抄上去看看，左边是夷夏平等，右边是用夏变夷，Buff先用伊斯兰的。
> 先这样做看看能不能兼容，和谐度先隐藏掉?或者用别的办法。

## 2 抄的两样东西，抄自哪里

| 抄什么 | 原版字段 | 先例 |
|---|---|---|
| **天主教信条面板**（六选一） | `uses_church_power = yes` + `aspects = { … }` + `aspects_name` | 天朝日不落的 `yangmingism`：`uses_harmony` + `uses_church_power` **同时开**，跑在 1.37 |
| **伊斯兰虔诚条**（−100…+100 左右轴） | `uses_piety = yes` | 原版只给 `sunni` / `shiite` / `ibadi` 三家 |

**没有抄的那一个**：改革渴望（`add_reform_desire`）是**全局值**、只服务天主教，没有国家限定，按国家用不了。

## 3 本轮做了什么

### 3.1 宗教块（`mod/common/religions/00_religion.txt`，confucianism）

在原有 `uses_harmony = yes` 之后追加：

```
uses_church_power = yes     # aspects 的点数来源，上限 200
uses_piety = yes            # 左右轴
aspects = { 六个 }
aspects_name = LIXUE_ASPECTS
```

**`uses_harmony` 保留。** 原因：删它会一并丢掉三件引擎行为（和谐省份算统一、禁传教、可转文化），代价太大。先看两条能不能并存。

### 3.2 六选一怎么锁死

`aspects` 本身是「可反复购买的临时 buff」，没有「选一次定死」的语义。用 flag 补：

```
potential = {
    religion = confucianism
    NOT = { has_country_flag = lixue_jing_locked }   # 买过任意一个就锁
}
effect = {
    add_country_modifier = { name = … duration = -1 }
    set_country_flag = lixue_jing_locked
}
```

买下任意一个 → `lixue_jing_locked` → **其余五个的 `potential` 立刻失效，从面板消失**。
锁死不靠删决议，靠条件自然失效。

### 3.3 六个选项（`mod/common/church_aspects/zz_lixue_aspects.txt`）

| # | 键 | 名 | 占位修正 |
|---|---|---|---|
| 1 | `lixue_jing_wusuopian` | 无所偏私 | 正统 +0.5/年、理念花费 −2% |
| 2 | `lixue_jing_yi` | 尊易 | 稳定花费 −5% |
| 3 | `lixue_jing_shu` | 尊书 | 治理容量 +50 |
| 4 | `lixue_jing_shi` | 尊诗 | 威望 +0.5/年 |
| 5 | `lixue_jing_li` | 尊礼 | 正统 +1.0/年 |
| 6 | `lixue_jing_chunqiu` | 尊春秋 | 外交声誉 +1.0 |

**命名是我起的**（除「无所偏私」是你原话），**数值全是我拍的**，两者都要你改。
修正定义在 `mod/common/event_modifiers/zz_lixue_jing.txt`。

### 3.4 虔诚的左右映射

| 位置 | 原版含义 | 本 mod 拟作 |
|---|---|---|
| 负数（左，`negative_piety`） | Mysticism 神秘主义 | **夷夏平等** |
| 正数（右，`positive_piety`） | Legalism 教条 | **用夏变夷** |

**Buff 暂用原版**（`positive_piety`：科技成本 −10%、人力 +20%、税收 +20%；`negative_piety` 见 `00_static_modifiers.txt:890`）。这两组修正是**全宗教共用**的，不像 aspects 能每宗教自定义；将来要改成我们的，就是覆盖这两个 static modifier。

## 4 进游戏先看这四条

1. **宗教面板是否出现「信条」按钮**（`uses_church_power` 生效）——这是整条路的生死线。
2. **六个信条是否都能看到**，点一个是否扣 church power（上限 200）。
3. **买一个之后其余五个是否消失**（flag 锁死是否奏效）。
4. **虔诚条是否出现**，且与和谐条能否**同时显示**（这是本轮最大的未知）。

## 5 已知风险

| 风险 | 后果 | 回退 |
|---|---|---|
| 引擎对非伊斯兰宗教不认 `uses_piety` | 虔诚条不出现，或数值算了但不显示 | 退回「变量 + 分档修正」自造 |
| `uses_harmony` 与 `uses_piety` 抢同一块界面 | 只显示一个，或两个叠在一起 | 二选一；若删 harmony，要自己补三件硬编码行为 |
| `uses_church_power` 对非基督教宗教不认 | 信条面板不出现 → 整条 aspects 路失效 | 退回 flag + 决议（`decision-collapse.md` 的做法） |
| 六个 aspect 的 `potential` 未生效 | 买完还能继续买，六选一变成六全买 | 改用 `trigger` 挡 |

## 6 关于「和谐度先隐藏」

**做不到单独隐藏。** `harmony` 的显示与行为是同一个字段 `uses_harmony` 控制的：

- 去掉 → 条消失，但「和谐省份算统一、禁传教、可转文化」三件行为一起消失；
- 保留 → 条还在，无法只藏界面。

所以本轮**保留**，先看它和虔诚条会不会打架。若两条并存太乱，下一步再决定砍哪条——这个决定要等看到实际界面再定，现在定是瞎猜。
