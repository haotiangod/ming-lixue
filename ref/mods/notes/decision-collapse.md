# 决议的「收束／展开」：三家 mod 的实现

`[AI 2026-11-07 实测]` 用户 13:53 指名查女仆之国与两个自动化 mod，问本 mod 有没有收束、没有就照这个做。

包内**没有**收束：`mod/decisions/` 只有两个文件、6 条决议、0 条 `major`、0 个开关 flag。

---

## 0 先排除一条路：原版没有「决议分类」

| 检查 | 结果 |
|---|---|
| `common/decisions/` 目录 | **不存在** |
| `common/decisions/categories/*.txt` | 不存在 |
| `interface/decisionsview.gui` 里 `category` / `tab` | 无匹配 |
| 原版本地化 `decision_category` | 无匹配 |

1.37.5 的决议面板是**一张平铺长表**，没有标签页、没有折叠控件。所以「收束展开」只能自己做，办法只有一个：**用 `potential` 控制显示**。

（我不确定更晚的版本是否加了 `common/decisions/categories/` 这类目录。本机 1.37.5 没有，而用户已说明 EU4 不再更新，所以对我们这一版，flag 法是唯一法。）

---

## 1 原理：一条决议当开关，其余靠 `potential` 看她脸色

决议面板显示什么，只由 `potential` 决定。所以：

```
一条开关决议（major）  ──effect──▶  set / clr 一个 flag
                                        │
其余 N 条决议的 potential ──────────────┘  要求（或不要求）这个 flag
```

点一下 → flag 翻转 → 下一次面板刷新时 N 条同时出现或同时消失。

**只有两种极性，选错会很别扭：**

| 极性 | `potential` 写法 | 初始观感 | 适合 |
|---|---|---|---|
| **正向：默认收束** | `has_country_flag = X` | 开局只看到 1 条入口 | 内容多、玩家不常用 |
| **反向：默认展开** | `NOT = { has_country_flag = X }` | 开局全铺出来，点一下收走 | 玩家常用，但嫌乱 |

三家 mod 两种都用了。

---

## 2 Advanced Automation XY（`2898287623`）：三层树，873 收成 21

最完整的一份，`decisions/AA_decision_menu.txt` 单文件 **3158 行**。

| 数 | 值 |
|---|---|
| 决议条数 | **873** |
| 菜单型决议（`AA_switch_*`） | **21** |
| 其中 `major = yes` | **1**（唯一的总目录） |
| 收束比 | 约 **1 : 42** |

三层结构（`potential` 里叠 flag，上一层的 flag 是下一层的门票）：

| 层 | 例 | `potential` 要求 | 条数 |
|---|---|---|---|
| **1 总目录** | `AA_switch_automation_menu` | `was_player = yes` | 1（`major = yes`） |
| **2 分类目录** | `AA_switch_colonization_automation_menu` | 总菜单 flag + 自己 | 8 |
| **3 功能开关** | `AA_switch_auto_colonization` | 总菜单 + 分类 + 自己 + 「已启动」 | 12 |
| （被收束的正文） | 各 `switch_*` | 总菜单 + 分类 | 852 |

**只有第 1 层是 `major`。** 所以收起状态下，整个 mod 在面板上只占顶部一格。

### 骨架（照抄即可）

```
country_decisions = {

	AA_switch_automation_menu = {
		potential = { was_player = yes }
		major = yes
		effect = {
			if = {
				limit = { has_country_flag = AA_FLAG_AUTOMATION_MENU_ENABLED }
				custom_tooltip = AA_TOOLTIP_CLOSE
				clr_country_flag = AA_FLAG_AUTOMATION_MENU_ENABLED
			}
			else = {
				custom_tooltip = AA_TOOLTIP_OPEN
				set_country_flag = AA_FLAG_AUTOMATION_MENU_ENABLED
			}
		}
		ai_will_do = { factor = 1 }
	}

	AA_switch_colonization_automation_menu = {
		potential = {
			was_player = yes
			has_country_flag = AA_FLAG_AUTOMATION_MENU_ENABLED
		}
		effect = { …同上，换自己的 flag… }
	}

	switch_auto_recall_missionary = {
		potential = {
			was_player = yes
			has_country_flag = AA_FLAG_AUTOMATION_MENU_ENABLED
			has_country_flag = AA_FLAG_MISSIONARY_AUTOMATION_MENU_ENABLED
		}
		…
	}
}
```

三个细节值得记：

1. **`was_player = yes` 而不是 `ai = no`。** 前者对「玩家曾经操控过的国家」成立，切到别国再切回来仍在；后者只看当前是否玩家。这个 mod 要的是前者。
2. **没有 `allow` 块。** 开关决议不该有「还不能点」的状态，`allow = { always = yes }` 都可以省。
3. **同一把开关控制「目录」和「功能」两级。** `AA_FLAG_COLON_AUTOMATION_MENU_ENABLED` 既开子目录、又开目录里的条目——一层 flag 管两层显示。

---

## 3 Automatic Operation（`2743798482`）：反向极性，一条决议收走全部

`decisions/AutoOperationDecisionDisplayControl.txt`，两个决议一共 36 行，是整个 mod 的显示总闸。

```
AO_display_decision = {        # 收起
	potential = { NOT = { has_country_flag = AODisplayDecision } }
	effect = { custom_tooltip = AO_display_decision_tooltip
	           set_country_flag = AODisplayDecision }
	major = yes
	ai_will_do = { factor = 0 }
}

AO_hidden_decision = {         # 展开
	potential = { has_country_flag = AODisplayDecision }
	effect = { custom_tooltip = AO_hidden_decision_tooltip
	           clr_country_flag = AODisplayDecision }
	major = yes
	ai_will_do = { factor = 0 }
}
```

**两条互为镜像，永远只有一条可见**——这是比「一条 if/else」更干净的做法：面板上文字直接就是「收起全部」或「展开全部」，玩家不用先点开才知道哪一头。

其余 14 个文件里的决议，`potential` 都写 `NOT = { has_country_flag = AODisplayDecision }`，即**默认展开**——因为这个 mod 的用法是「一次性点完一批」，平时希望它们都在。

对照 AA XY 的 if/else 单条：省一个决议位，但卡片标题是固定的（「自动化菜单」），玩家得靠 tooltip 才知道现在是开还是关。

---

## 4 女仆之国（`2494666673`）：混合，而且用了 `color`

| 数 | 值 |
|---|---|
| 最大单文件 | `ms_dec_formable_religious.txt` **1806** 个块 |
| `major = yes` | **72** 条 |
| `ms_menu_opening` 引用 | **54** 处 |
| `color = { r g b }` | 有（`255 105 180`） |

它的做法不是「全收进一条」，而是**分层混用**：

- `ms_decision_menu_open`（`major = yes`）切 `ms_menu_opening`，管一批常规条目；
- 另有 72 条 `major`，把可成立国家、宗教、神罗这类**大类**直接放顶部；
- `color` 给决议卡片上色，**同色即同类**——这是除收束之外的第二种归类手段，不占格子。

`color` 原版就在用（`decisions/EstateActionsBrahmins.txt:4` 等阶层行动），不是这个 mod 的发明。

**它给我们的启示**：收束不是唯一解。当条目只是「多」而不是「乱」时，**上色分组**比折叠更省操作——玩家一眼扫颜色就知道该看哪块。

---

## 5 原版自己的量级（说明 `major` 不稀罕）

| 数 | 值 |
|---|---|
| 决议文件 | 196 |
| `major = yes` | **249** |
| `{` 块总数（含内层，只作量级） | 约 7236 |

原版把 249 条决议放进顶部区。所以 `major` 不是「大事专用」的稀缺席位，而是**分区手段**：顶部区放「全期都可能点」的，长表放「条件苛刻、偶尔出现」的。

---

## 6 对本 mod 的判断

### 现在不需要

6 条决议、无 `major`、无开关。这个体量铺开看完全清楚，加收束是提前优化。

### 将来会有两批，性质不同

| 将来的决议 | 数量级 | 建议 |
|---|---|---|
| 国是切换（相邻两档） | 2–4 | **默认展开**，且可考虑 `major` |
| 三派学说切换 | 3 | 默认展开 |
| 宗教操作（度牒、毁淫祠、册封、译经） | 10–20 | **分类收束**（正向） |
| 任务辅助（守内虚外/扩张后的分支动作） | 不定 | 跟着分支 flag 走，本身即收束 |
| 调试用 | 少 | `potential = { always = no }` 或直接不进发布版 |

判断标准一句话：**玩家一局里会点几次？** 常点 → 展开；只点一两次 → 收进目录。

### 一处与已有笔记的关系

`decision-branch.md` 里经纬万邦的「决议做分支」也是决议，但那是**流程控制**（预览/确认），不是**显示控制**。两者可以叠：分支决议本身也该收进目录，否则四个家族 ×2 就是 8 条常驻。

---

## 7 待实测

- [ ] `major` 决议在 1444 开局、无 DLC 情况下是否照样显示在顶部区
- [ ] 切 flag 后决议面板是**立刻**刷新，还是要等月度结算／重开面板
- [ ] 正向收束时，被隐藏决议若已经「可点」（allow 满足）是否会顶掉目录顺序
- [ ] 中文三字节编码下 `custom_tooltip` 与 `color` 是否同时正常
- [ ] `was_player` 在多人游戏里的语义
