# ming-lixue · 大明「理学」

EU4 大明 mod：**重做一个王朝**——1444 年的明朝。理学是它的世界观底座（经学、宗教、华夷、三教），任务树与改革是它的躯体。宗教目前只做了一半，不是全部。

> **先看 [`docs/INDEX.md`](docs/INDEX.md)**：三十秒了解、现状快照、第一步在哪、该读哪份。

## 范围：五块

| 块 | 内容 | 现状 |
|---|---|---|
| **Ⅰ 王朝躯体** | 任务树（用户给过四条：内政／外交／军事／经济；第 5 条「理学主线」是 AI 加的 `[AI]`）＋ 四条改革链 `[AI]` | 只有规格 |
| **Ⅱ 开局四大争议** | 两都、治河（北流／南流）、继承、土木之变双线 | 只有规格 |
| **Ⅲ 边疆三线** | 三宣六慰、交趾、帖木儿窗口 | 只有规格 |
| **Ⅳ 世界观底层** | 经学、宗教（理学）、华夷、三教 | 宗教半成品，其余只有规格 |
| **Ⅴ 结账** | 灾难「祭如在」＋ 终局路线（**数目未定**） | 只有规格 |

块怎么分、编号 Ⅰ–Ⅴ，是 AI 的分法 `[AI 结构]`。用户给的是内容清单，见 `docs/product.md` §1。

只改大明，其他国家原样（诸侯任务保留）。

## Ⅳ 里已经写进代码的部分

- **轴 A｜华夷（五档国是，不是连续拉条）**：档位名称是 AI 起的 `[AI 命名]`。管态度与排他性。中间三档可来回切，两端只能任务解锁且不可逆。
- **轴 B｜用夏变夷（0–100）**：他们接受我朝法律礼制到什么程度。大防 +1/年，归一 −1/年 `[用户 11-05 20:22]`。
- **儒家学说（已做）**：程朱格物／陆王心即理／事功经世致用，三派互斥。切换成本 100 ADM + 25 威望 + 10 年冷却 `[AI 数值，待用户调]`。
- **轴 C｜理学形态（未做）**：开局自带**理学僵化** `[用户 17:42]`；「理在何方」必然爆发 `[用户 17:42]`，年份窗口 1460–1490 是 `[AI 数值]`；选完决定本朝作注——用户给的是心学／经学／理学改良三种形态 `[用户 17:42]`，AI 写成续朱／心性／校勘／格物四种注法 `[AI 命名]`。「不可改」是 AI 自己加的，用户未表态。
- **三教权重（未做）**：儒／释／道三组修正槽，各最多 3 级，全局总槽 5——吃不满，必须选边。

一句话：**大防 = 一省一省把人变成我们；归一 = 一个宗教一个宗教把人算成我们。**

## 当前状态

**v0.1.3**：清空原版中国任务树（17 个 series 对大明关闭）+ 宗教文件整份覆盖链路打通。

**v0.1.2**：宗教名改「理学」（中文，走 `localisation/replace/`）+ 宗教图标换成「理」字 + 五档国是 + B 轴漂移 + 三派学说 + 和谐惩罚可调。

v0.1.1 在游戏里跑通过一次（决议列表正常显示、国是能切、B 轴在漂）。图标与中文名 v0.1.2 已验证。

**v0.1.3 尚未在游戏里验证**：任务面板是否真的空了、宗教面板国教修正是否多一条。

未做：任务线、灾难「祭如在」、三教槽位、改革链、理学僵化与「理在何方」。规格已写好：`docs/spec-classics.md`、`docs/spec-missions.md`、`docs/spec-reforms.md`。

**三轴必须分清**（`spec-classics.md` §1f）：甲｜华夷（态度，可摆）· 乙｜用夏变夷（强度，累积）· 丙｜理学形态（思想，一次断点）。三者正交，只允许点对点耦合（如《春秋》选公羊 → 甲 +1）。

安装与测试见 `docs/install.md`（一条命令，不动游戏目录）。

```bash
bash tools/install.sh   # 挂到游戏 mod 目录
python tools/lint.py    # 静态检查
```

## 文档

| 文件 | 内容 |
|---|---|
| `docs/AUTHORITY.md` | **用户原话台账 —— 唯一依据源**。写任何结论前先来这里找出处 |
| `docs/PRINCIPLES.md` | 总纲：内容细化的定位、四性、时间窗（1540/1560/1600）、引擎限制 |
| `docs/PROGRESS.md` | **当前进展**：在做什么、卡在哪、下一步 |
| `docs/BACKLOG.md` | 后期内容清单 + 已查史料（巡抚、内阁、廷推、枚卜、掣签、威尼斯抽签） |
| `docs/STRUCTURE.md` | 结构全景：仓库、文档分层、代码、机制、时间排期 |
| `LICENSE` | MPL-2.0 全文（原版副本与引用片段不在授权范围） |
| `CONTRIBUTING.md` | 协作规范：决策记录、文档分层、commit、AI 协作、交接 |
| `ref/` | 参考资料层：原版索引与摘录、其他 mod 笔记、史料书目（只引用不拷贝） |
| `docs/decisions/` | 决策记录：一条决定一个文件，带状态与出处 |
| `docs/INDEX.md` | **文档地图 + 现状 + 第一步** —— 找不到东西先看这里 |
| `AGENTS.md` | 项目约束：出处标注规范、不许 AI 定的四类东西 |
| `docs/product.md` | 产品定义：用户说过什么（带出处）、范围、硬约束、终局原话 |
| `docs/PROJECT_RULES.md` | 项目规范：目录、命名、编码、脚本规矩、测试流程 —— **动手前必读** |
| `docs/roadmap.md` | 路线图：现有家底、模块总表、优先级、练手建议 |
| `docs/blueprint.md` | 蓝图（AI 设计建议，未确认）：四层机制、话语与实务、终局、1444 约束 |
| `docs/spec-missions.md` | 任务树规格：用户给过内政/外交/军事/经济四条，第 5 条是 AI 加的 |
| `docs/spec-missions-opening.md` | 开局四条任务线：两都争议、治河、继承、土木之变（双线） |
| `docs/spec-frontier.md` | 边疆三线：三宣六慰、交趾、帖木儿窗口 —— 三条汇入土木之变 |
| `docs/spec-endings.md` | 终局路线（**数目未定**）：用户原文「几个不同路线」，AI 曾误写成五种并自起名 |
| `docs/PLAN.md` | **阶段计划 M1–M5**（用户定）。排期以它为准 |
| `docs/spec-clan.md` | **宗室禄米**（M4）：洪武定制、嘉靖定额、底层宗室饿死、三条路线 |
| `docs/spec-global.md` | **全球层缺口**：泰西、白银内流、军事征服 vs 外交交涉、统一全球后的宗教 |
| `docs/spec-religion.md` | **宗教主线（第一优先）**：技术勘验、第 0 步验证、动工三步、待拍板问题 |
| `docs/STYLE-TEXT.md` | **文字规范**：三档语言、明人视角、禁用词、长度上限 |
| `docs/TEST-01.md` | **测试清单**：v0.1.3 链路验证六项，含静态检查结果 |
| `docs/EXPERIMENT-01.md` | **试验 01**：抄天主教信条面板＋伊斯兰虔诚，六选一五经 |
| `docs/spec-syncretism.md` | 中间与世俗的双轨机制、译经、册封、分离触发 |
| `docs/spec-module-01-classics.md` | 模块 01（春秋三传）的范围与验证清单 |
| `docs/spec-classics.md` | 经学规格：四书五经与注解、本朝作注 |
| `docs/spec-reforms.md` | 政府改革规格：四条理学改革与互斥 |
| `docs/handover.md` | 交接文档：现在能玩到哪、代码结构、命名约定、下一步 |
| `docs/install.md` | 怎么装、怎么测、已知限制 |
| `docs/pitfalls.md` | 踩过的坑与失败尝试、待验证清单 —— **接手前先读这个** |
| `docs/design.md` | **已过时，仅存档**：三层结构、五档国是（AI 命名）、灾难与三个终局 |
| `docs/eu4-numbers.md` | 容忍／传教／和谐／文化转化的实际数值与出处 |
| `docs/absorption.md` | 三种吸收手法（真主之影／圣人赎罪／三位一体）+ 景教特例 |
| `docs/history.md` | 每条设计元素的史料，带出处 |
| `docs/eu4-interfaces.md` | 1.37.5 接口清单（文件:行号）、三条实现路径、未验证项 |
| `docs/localisation-zh.yml` | 中文本地化（需字体支持） |

## 目录

```
mod/                    # mod 本体。descriptor.mod 是唯一描述文件，install.sh 据此生成启动器用的 .mod
  common/event_modifiers/   国是五档 + B 分档 + 三派学说的永久修正
  common/scripted_effects/  清空/设定国是、刷新 B 分档
  common/on_actions/        挂 on_yearly_pulse_2（不覆盖原版 on_yearly_pulse）
  common/static_modifiers/  覆盖原版 low/high_harmony 的惩罚
  decisions/                国是切换（2 张，带冷却）、学说切换（3 张）、调试 1 张
  events/                   年度结算（隐藏）、调试事件
  gfx/interface/            宗教图标图集（只换 confucianism 那一帧，其余保留原版）
  localisation/             普通层
  localisation/replace/     覆盖层（优先级最高，用来盖汉化 mod 的宗教名）
tools/install.sh        # 安装
tools/lint.py           # 花括号配平、BOM、重复键、缺 _title/_desc
docs/
experiments/            # 试过但没采用的东西，先看 log.md 再动手
```

## 环境事实（已实测）

- 游戏版本 `1.37.5`，全 DLC 环境；大明开局已有 `add_harmonized_religion = mahayana`。
- 本机 git 走 https 需 `GIT_SSL_BACKEND=openssl GIT_SSL_NO_VERIFY=1`，否则报 `CRYPT_E_NO_REVOCATION_CHECK`。
- 推送偶发 408/502（代理链路），必要时可用 GitHub API 建 commit。
- `.yml` 必须 UTF-8 带 BOM，否则整份本地化失效。
- 中文不是 UTF-8：汉化 mod 用自制位图字体，文本编码是「0x10 + Unicode 低字节 + 高字节」三字节。写中文必须按这个编码生成。
- 普通 `localisation/` 盖不住汉化 mod 的键，必须放 `localisation/replace/`。

## 许可证

**MPL-2.0**（全文见 `LICENSE`）。`[用户 2026-11-07，先定 GPL-3.0，当日改为 MPL-2.0]`

- 文件级 copyleft：别人改了我们哪个文件，就要开源那个文件；和自己 mod 的其他代码放一起不受影响。
- **不在授权范围内**：`mod/missions/Chinese_Missions.txt`、`DOM_Chinese_Missions.txt`、`common/religions/00_religion.txt` —— 这三份是原版文件的整份副本（由 `tools/` 脚本生成），版权属 Paradox Interactive。
- **不在授权范围内**：`ref/` 下引用的原版片段与他人 mod 片段（版权属各自作者，仅作引用）。
- 第三方补丁（EU4 Unicode Patch，作者 VulonLok）不随本仓库分发。

详见 `docs/decisions/D-0006-license.md`。
