# 原版代码索引（1.37.5）

> 路径相对游戏根目录（Steam 默认 `<Steam 库>/steamapps/common/Europa Universalis IV`，可用 `EU4_DIR` 覆盖）。
> **这里只记位置，不贴整份文件。** 需要深读时跑 `python tools/mirror_ref.py`，相关文件会镜像到 `_local/ref/game/`。

## 1 按「我要做什么」查

| 我要改 | 读这个 | 备注 |
|---|---|---|
| 宗教定义 / 加字段 | `common/religions/00_religion.txt` | 儒教在 1553–1566。改现有宗教必须整份覆盖 |
| 载入顺序 / 同名声明的胜负 / 编码规范 | `plang-notes.md`（不在游戏目录，是《P语言》教程的摘记） | **文件名同→整份替换；条目同→`/common` 多先抢占后**。见笔记 §2① |
| 宗教显示名 | `localisation/*_l_english.yml` | `confucianism` 键 |
| 和谐机制常量 | `common/defines.lua:2618-2621` | 起始值、年增、转化扣减 |
| 和谐高低档效果 | `common/static_modifiers/00_static_modifiers.txt` | `high_harmony` / `low_harmony`，可整份覆盖 |
| 宗教信条（aspects） | `common/religions/00_religion.txt` 的 `aspects_name` + `common/religious_aspects/` | 天朝日不落用它做了 49 条 |
| 任务树 | `missions/*.txt` | 中国两套：`Chinese_Missions.txt`、`DOM_Chinese_Missions.txt` |
| 事件 | `events/*.txt` | 找同类的看写法，别从零写 |
| 年度脉冲 | `common/on_actions/00_on_actions.txt` | 只用预留空槽 `on_yearly_pulse_2` 到 `_5` |
| 省份历史 | `history/provinces/*.txt` | 一省一宗教一文化，见 `limits.md` L1/L2 |
| 大明开局 | `history/countries/MNG - Ming.txt` | 政体、改革、宗教、已和谐宗教 |
| 政府改革 | `common/government_reforms/*.txt` | 天命 `celestial_empire` 在这里 |
| 政体机制条 | `common/government_mechanics/` | 有 `readme.txt`，是原生「拉条」的唯一现成方案 |
| 灾难 | `common/disasters/*.txt` | 结构：potential / can_start / progress / effect |
| 决议 | `decisions/*.txt` | 玩家可见按钮 |
| 永久修正 | `common/event_modifiers/*.txt` | 我们的一档一修正 |
| 国家理念 | `common/ideas/*.txt` | 大明在 `00_country_ideas.txt` 或国别文件 |
| 界面元素 | `interface/*.gui` | 宗教面板 `countryreligionview.gui` |
| 自定义界面 | `common/custom_gui/*.txt` | 配合 `.gui` 里 `scripted = yes` |
| 本地化中文编码 | 见 `AGENTS.md` §3 | 三字节位图字体编码，不是 UTF-8 |

## 2 已核实的行号（改动前重新确认）

| 文件 | 行 | 内容 |
|---|---|---|
| `common/religions/00_religion.txt` | 1553–1566 | `confucianism` 整块 |
| `common/defines.lua` | 2618–2621 | 四个和谐常量 |
| `common/static_modifiers/00_static_modifiers.txt` | 1797–1813 | `high_harmony` / `low_harmony` |
| `localisation/text_l_english.yml` | 488 | `confucianism:0 "Confucian"` |

**原版一更新行号就会漂。** 核对方法：`grep -n "confucianism = {" common/religions/00_religion.txt`。

## 3 社区写法参考（不是原版）

| 想学 | 看哪个 mod | 在我们的笔记里 |
|---|---|---|
| 宗教 aspects 怎么堆到 49 条 | 天朝日不落 | `ref/mods/notes/tianchao.md` |
| 任务树整份替换 + 让位给自己 | 大明·经纬万邦 | `ref/mods/notes/jingwei.md` |
| 空文件关掉整套任务 | 萬方景明 | `ref/mods/notes/wanfang.md` |
| 中文编码与字体 | 中文语言 mod 系列 | `ref/mods/notes/localisation.md` |

## 4 缺失的文档

Paradox 不提供完整的 trigger / effect 列表，只有 wiki。所以：

- 写脚本前先 `grep` 原版找同类写法，**不要凭记忆写**。
- 找不到先例的写法，先在 `experiments/log.md` 记一条，跑通了再进正式代码。
