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
- **轴 C｜理学形态（已进代码，未实跑）**：开局**理学僵化** 40，每年 +1，上限 120 `[用户 22:01]`；僵化 ≥100 每月掷骰、≥120 必发**心学**（真宗教，非事件 flag）；心学传播后爆灾难**「理在何方」**；灾难里四选一：言之有理（转心学）／返于注疏（转经学）／异端学说／理学正道 `[用户 22:26]`。**实学是理学内部 buff，不是宗教** `[用户 22:26]`。
- **旧「三派学说」已删**：程朱／陆王／事功那套代码在 0521d26 前后已移除，不要再按它设计。
- **三教权重（未做）**：儒／释／道三组修正槽，各最多 3 级，全局总槽 5——吃不满，必须选边。

一句话：**大防 = 一省一省把人变成我们；归一 = 一个宗教一个宗教把人算成我们。**

## 当前状态

**2026-11-07 23:30**：宗教已做成**三派**（理学 `confucianism` / 心学 `xinxue` / 经学 `jingxue`），灾难「理在何方」照原版 `religious_turmoil` 重写，第二时代条件已接心学。**全部只过了 `tools/lint.py`（0 错），没有一次实跑验证。**

<!-- AI 注意：下面这一段的验证状态必须如实维护，不要把「写完了」写成「跑通了」。 -->

| 块 | 状态 |
|---|---|
| 三宗教 + 图标（图集 32 帧） | 已写，未实跑 |
| 灾难「理在何方」（原版结构） | 已写，未实跑 |
| 心学出现 = `enable_religion` + 宗教中心 | 已写，未实跑 |
| 第二时代 `can_start` 加心学 | 已写，未实跑 |
| 实学 buff / 三条路线修正 | 已写，未实跑 |
| 华夷五档、乙轴、经学七项、四条决议 | 部分在 v0.1.x 见过效果，改动后未复验 |
| 任务树、开局争议、边疆、宗室、终局 | 一行代码都没有 |

**已知死代码**：`mod/common/personal_deities/zz_lixue_jing.txt`（儒教已无 `personal_deity`，不生效）。

**v0.1.3 的历史**：清空原版中国任务树（17 个 series 对大明关闭）+ 宗教整份覆盖链路打通，未验证。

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
| `docs/EVENTS.md` | **事件 ID 表**：14 个 id、触发条件、做什么、控制台测试命令 |
| `docs/ENGINE-FACTS.md` | **引擎事实台账**：已核的原版字段与行号，未核清单 |
| `docs/AI-ERRORS.md` | **AI 错误台账**：E01–E11 案例 + 自查清单 |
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
  common/ages/              第二时代 can_start 接心学（整份覆盖，原版副本）
  common/disasters/         「理在何方」，照原版 religious_turmoil 结构
  common/event_modifiers/   华夷五档 + B 分档 + 三条路线 + 实学
  common/religions/         整份覆盖：lixue_group 内理学/心学/经学
  common/on_actions/        年度（on_yearly_pulse_2）、月度（on_monthly_pulse）
  common/scripted_effects/  华夷/B 轴刷新
  common/static_modifiers/  覆盖原版 low/high_harmony
  common/personal_deities/  死文件，不生效
  decisions/                四条：查僵化、查华夷、重定经学、加强向外探索
  events/                   21 个：年度结算、心学/经学出现、灾难四选一、实学
  gfx/interface/            宗教图标图集 32 帧（理/心/经，其余原版）
  interface/                宗教面板 + 两份 gfx 覆盖（只为 noOfFrames = 32，必须无 BOM）
  localisation/             普通层
  localisation/replace/     覆盖层（盖汉化的宗教名）
  history/provinces/        汉地 107 省的整份覆盖（只改 dev 三项，见 spec-provinces.md）
  missions/                 清空原版中国任务树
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
