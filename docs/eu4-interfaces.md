# EU4 接口清单（1.37.5 实测）

> 全部路径相对 `C:\Program Files (x86)\Steam\steamapps\common\Europa Universalis IV`。行号为 1.37.5 实测。
> 本机 mod 目录：`C:\Users\MI\Documents\Paradox Interactive\Europa Universalis IV\mod`。

## 1 宗教本体

| 项 | 位置 | 说明 |
|---|---|---|
| 儒教定义 | `common/religions/00_religion.txt:1553-1566` | 13 行，核心 `uses_harmony = yes`、`heretic = { TAOIST }`、`icon = 9` |
| 宗教显示名 | `localisation/text_l_english.yml:488` | `confucianism:0 "Confucian"`。改名只动这一行 |
| 和谐常量 | `common/defines.lua:2618-2621` | `STARTING_HARMONY` / `YEARLY_HARMONY_INCREASE` / `HARMONY_LOSS_PER_DEV_CONVERTED` / `YEARLY_HARMONY_INCREASE_WHEN_HARMONIZING` |
| **和谐档位效果** | `common/static_modifiers/00_static_modifiers.txt:1797-1813` | `high_harmony` / `low_harmony` 两个 static modifier，**整份可覆盖**。（此处曾误写为「引擎硬编码」，已更正） |
| 大明初始 | `history/countries/MNG*.txt:1-7` | `government = monarchy` + `add_government_reform = celestial_empire` + `religion = confucianism` + `add_harmonized_religion = mahayana` |

**改宗教的两条硬规则**（EU4 wiki `Religion_modding`）：

1. 改现有宗教 / 往现有宗教组里加宗教 → **必须整份复制 `00_religion.txt` 到 mod 里改，文件名不能改**（当前 2600 行）。
2. 新建**宗教组** → 可以在 `common/religions/` 下新建任意文件名。

**引用量化**（决定走新建宗教的迁移成本）：`religion = confucianism` 出现在 128 个省份历史文件、27 个国家历史文件、16 个事件文件、4 个决议文件。

## 2 可脚本化的「拉条」只有两套

### 2.1 隔离主义（isolationism）

- `common/isolationism/00_shinto.txt`：5 档，每档 `isolation_value` + `modifier {}`，**完全可写**。
- 推动：`add_isolationism = ±1`（见 `events/Shinto.txt:380,477,771…`）；判断：`isolationism = 4`。
- 事件脚本：`common/incidents/00_isolationism.txt`，`potential = { religion = ... }`，MTTH 驱动。原版已有 `incident_neo_confucianism`（幕府的「朱子学」事件）。
- 面板：`interface/countryreligionview.gui:659-720` 的 `shinto_specific_window`（隔离条 + 可能事件框）。
- **限制**（wiki 原文）：档位数值「can only be changed globally and is defined for every country using this mechanic」。幕府会一起吃你的档位修正。**原版没有任何玩家能点按钮推条**，只能靠 incident 事件推。

### 2.2 政府机制条（government_mechanics）

- 字典：`common/government_mechanics/readme.txt`（完整规格，必读）。
- 样例：`26_divine_authority.txt`（`min = -100` / `max = 100` / `range_modifier` 分档 / `scaled_modifier` / `reverse_scaled_modifier` / `interactions` 带 `cooldown_years`、`cooldown_token` 做互斥）。
- 挂载：需要一条政体改革（`common/government_reforms/*.txt` 里 `mechanic_id` 列表）。
- 优点：原生双极条、原生按钮、原生 tooltip、原生分档修正。缺点：只在政体面板，不在宗教面板；只有拥有该政体的国家有。

## 3 界面自加元素

- `common/custom_gui/*.txt`：`custom_button` / `custom_text_box`，字段 `name` / `potential` / `trigger` / `effect` / `tooltip` / `frame`。
- 在 `.gui` 里对应元素加 `scripted = yes` 才会去读 custom_gui。
- 文本内容 = **与 `name` 同名的本地化键**，键内可写 `[ROOT.GetName]` 一类命令；按数值分档显示要配 `customizable_localization`。
- 1.37 起支持自定义容器（`windowType` 形式的 custom gui）。
- 本机现成样例：已装的「大明·经纬万邦」用 `common/custom_gui/cc_ming_gui.txt` + `interface/countrymissionsview.gui:51-65`，元素带 `scripted = yes`。**这条在你的机器上已被验证能跑。**

⚠ `custom_gui` **没有进度条控件**。「拉条」在这个方案里只能用「五格图标 + 高亮当前档」或纯文字模拟。

## 4 任务书

- `missions/*.txt`，顶层块 `slot = 1/2/3` 是面板分页。
- 大明现用两套：`missions/Chinese_Missions.txt`（`NOT = { has_dlc = "Domination" }`）和 `missions/DOM_Chinese_Missions.txt`（`tag = MNG`）。
- **同一 slot 不能有两套同时匹配**。已装的「大明·经纬万邦」的做法是覆盖原版这两个文件、在 potential 里加 `NOT = { tag = MNG }` 把自己让位（`Chinese_Missions.txt:27-30`、`DOM_Chinese_Missions.txt:23-31`）。任何新任务 mod 都会和它撞，必须二选一或改它的文件。

## 5 三条实现路径

| | 轴 A 怎么存 | 轴 B 怎么存 | 面板 | 代价 |
|---|---|---|---|---|
| **甲** | government_mechanics power（-100…100 + range_modifier + 两个推条按钮） | country variable + 每月 on_action 检查、切换 country_modifier | 政体面板 | 需一条政体改革；非天命国没有；条的位置不对（不在宗教面板） |
| **乙** | country variable + 每月 on_action | 同上 | **宗教面板**（custom_gui 挂进去） | 100% 自研；拉条只能用五格图标模拟；`countryreligionview` + custom_gui 这个组合**没人验证过** |
| **丙** | 复用 isolationism 五档 | country variable | 宗教面板原生 | 档位数值与幕府全局共享，档位名也共享；无推条按钮 |

**我的判断**（判断，不是结论）：**先做乙的冒烟测试**。花半小时只做一件事——把一个 `custom_button` 挂进 `countryreligionview.gui`，点一下设个变量，能跑通再谈别的。跑通了乙成立，整个设计不受幕府共享和政体绑定的限制；跑不通就退甲的 A + 乙的 B，接受「条在政体面板」这个妥协。

丙我建议直接放弃：档位数值被幕府共享意味着你的理学 buff 会同时 buff 到日本，档位名也没法单独改。

## 6 未验证项（动手前必须实测）

1. `countryreligionview.gui` 里用 `scripted = yes` 挂 custom_gui 元素，作用域是否正确、会不会崩。wiki 说 1.37 起不在 scope 表内的窗口继承父窗口 ROOT——对这条有利，但没实测。
2. 自定义宗教的 `YOURRELIGION_specific_window` 是引擎按 religion id 找，还是按机制找。wiki 只在讲新教/圣公会 aspects 时提到，未说明隔离主义情形。
3. 若走丙，非 shinto 宗教带 `uses_isolationism = yes` 时面板是否显示。
4. `custom_text_box` 能否显示国家变量的具体数值。按 wiki 说法只能显示同名本地化键，值要靠 `customizable_localization` 按 trigger 选键——五档能显示，连续数值不能。

## 7 mod 骨架（所有路径通用）

```
Documents/Paradox Interactive/Europa Universalis IV/mod/
├─ ming_lixue.mod          # 描述文件，path 指向下面这个目录
└─ ming_lixue/
   ├─ descriptor.mod
   ├─ common/  events/  decisions/  missions/  localisation/  interface/  gfx/
```

`.mod` 必备字段：`version` / `tags` / `name` / `supported_version="1.37.*"` / `path`。参考本机已装 mod 的实际写法（`Documents\...\mod\ugc_3035058405.mod`）。
