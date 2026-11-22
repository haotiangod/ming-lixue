# ming-lixue · 大明「理学」

EU4 大明 mod：**重做一个王朝**——1444 年的明朝。理学是它的世界观底座（经学、宗教、华夷、三教），任务树与改革是它的躯体。宗教是三派真宗教，仍只有加载期验证，没有玩法实跑。

> **入口**：`AGENTS.md`（规则，唯一一份）→ `docs/AUTHORITY.md`（用户原话，唯一依据）
> → `docs/PROGRESS.md`（现在做到哪、卡在哪、下一步）。
> 想验一遍：`docs/TEST-01.md`。想查事件：`docs/EVENTS-INDEX.txt`。

## 设计原则（维护者用，不进游戏）

这一段只给维护者和审阅的 AI 看，**不写进游戏内文案**。它是对我们自己的约束：
反复越权、把解释塞进玩家弹窗时，回来读这一节。

**原则**：任务树是给玩家「有事可做、有账要结」的目标，不是复刻一条注定失败的史实。
节点写玩家能主动完成的治理目标，完成就有可见的回报；历史只提供出处与合法性，不提供挫败剧本。
各线之间讲平衡：同一条线不把好处堆满，玩家怎么选都有可玩的出口。

**例子**：原版法兰西、奥斯曼的任务写的是「占若干省、发展首都到若干、练若干近卫军」
——玩家在做目标、拿奖励，不是在读史书。我们照这个来：
「重申废奴」是提前消弭江南奴变的隐患，所得是稳定与商贸，不是重演顺治年间的索契暴动；
「行折银法」之后可选「广开银源」或「立宝钞信用」（丘濬三币：银为上、钞为中、钱为下），
两条都汇到税制改善，不走宝钞崩坏的老路。

设计意图的出处留在这里，不进 `localisation/`。更长的讨论见 `docs/DECISIONS.md`。


## 范围：五块

| 块 | 内容 | 现状 |
|---|---|---|
| **Ⅰ 王朝躯体** | 任务树（用户给过四条：内政／外交／军事／经济；第 5 条「理学主线」是 AI 加的 `[AI]`）＋ 四条改革链 `[AI]` | 只有规格（已归档） |
| **Ⅱ 开局四大争议** | 两都、治河（北流／南流）、继承、土木之变双线 | 只有规格（已归档） |
| **Ⅲ 边疆三线** | 三宣六慰、交趾、帖木儿窗口 | 只有规格（已归档）；西南地图细化已开第一批 |
| **Ⅳ 世界观底层** | 经学、宗教（理学）、华夷、三教 | 三宗教 + 灾难 + 五档已写进代码 |
| **Ⅴ 结账** | 灾难「祭如在」＋ 终局路线（**数目未定**） | 只有规格（已归档） |

块怎么分、编号 Ⅰ–Ⅴ 是 AI 的分法 `[AI 结构]`；用户给的是内容清单，见 `docs/AUTHORITY.md`。
只改大明，其他国家原样（诸侯任务保留）。旧设计稿在 `docs/archive/`，**只读，不当依据**。

## Ⅳ 里已经写进代码的部分

- **轴 A｜华夷（五档国是）**：< −60 夷夏归一／−60~−20 蛮夷有礼／−20~20 华夷有别（基准）／
  20~60 华夷应防／≥60 华夷大防。档位名称里「华夷应防」「华夷有别」是 `[用户]` 定的词。
- **两层分离**：意识形态层 `lixue_yishi`（−100~100，只决定档位、融合年数、转教省数）与
  行动层 `piety`（只在融合/转教时扣）。两者不混用。
- **合流**：按意识形态算 3/10/20/40/200 年（20 年为基准，五档按 `X=20/T−1` 反解），
  选目标后逐年倒计时，进度在决议 tooltip 里看得见，归零才真正 `add_harmonized_religion`。
- **轴 C｜理学形态**：开局**理学僵化** 40，每年 +1，上限 120 `[用户 22:01]`；僵化 ≥100 每月掷骰、
  ≥120 必发**心学**（真宗教）；心学传播后爆灾难**「理在何方」**；灾难里四选一：
  言之有理（转心学）／返于注疏（转经学）／异端学说／理学正道 `[用户 22:26]`。
  **实学是理学内部 buff，不是宗教** `[用户 22:26]`。
- **旧「三派学说」已删**：程朱／陆王／事功那套代码已移除，不要再按它设计。

一句话：**大防 = 一省一省把人变成我们；归一 = 一个宗教一个宗教把人算成我们。**

## 当前状态

**2026-11-09**：宗教三派、灾难、华夷五档、合流倒计时、实学 buff 全部写进代码；
云贵完成第一批切省（10 → 23 省，新增 id 4942–4954）；事件数以 `docs/EVENTS-INDEX.txt` 登记为准（会漂移，不写死）。
**验证只到加载期**（读过一次 `logs/error.log`，无解析错误；4 类待修项见 `docs/PROGRESS.md` §3.2）。
**玩法从未实跑。** 地图、事件数、dev 等会变的数字以 `docs/PROGRESS.md` 为准，本表不再重复。

| 块 | 状态 |
|---|---|
| 三宗教 + 图标（图集 32 帧） | 已写，加载期通过 |
| 灾难「理在何方」（原版结构） | 已写，未实跑 |
| 心学出现 = `enable_religion` + 宗教中心 | 已写，未实跑 |
| 第二时代 `can_start` 加心学 | 已写，未实跑 |
| 实学 buff / 三条路线修正 | 已写，未实跑 |
| 华夷五档、合流倒计时、转教按档位、经学七项、五条决议 | 已写，未实跑 |
| 云贵/四川/湖广/江南/北方+江西切省 + area 两次重划 / 汉地 dev（省数会漂移，见 `docs/PROGRESS.md`） | 地图生成通过，游戏内未核新省形容词（81 条）与 state 划分 |
| 任务树（西南链 4 条：四讨麓川 / 石烂江枯 / 安抚缅甸 / 三宣六慰） | 已写，未实跑 |
| 开局争议、宗室、终局 | 一行代码都没有 |

**已知死代码**：无。`mod/common/personal_deities/zz_lixue_jing.txt` 2026-11-11 起已生效（三宗教块均补 `personal_deity = yes`，六学说由它承载）。

## 安装与测试

```bash
python tools/build_module.py --all   # 第一步：从 src/ 生成 mod/ 下的构建产物（先做，否则 lint 会报缺文件）
bash tools/install.sh                # 挂到游戏 mod 目录（只写一个 .mod，不动游戏目录）
python tools/lint.py                 # 静态检查：花括号、BOM、重复键、缺 _title/_desc
```

`mod/map` 由 `bash tools/build.sh` 生成（两步：`rebuild_han.py` 重建汉地 → `split_luchuan.py` 切麓川本土），
依赖原版地图文件与 CHGIS 数据，本仓库不含。

`install.sh` 只做一件事：在 `~/Documents/Paradox Interactive/Europa Universalis IV/mod/`
下写 `ming_lixue.mod`，`path` 指向**本仓库**的 `mod/`。

- 改仓库里的文件 = 改游戏里的 mod，不用反复复制。
- 仓库搬家后重跑一次即可（它会重写 path）。
- 卸载 = 删掉那个 `.mod` 文件，游戏目录完全不动。

装完：EU4 启动器 → 播放集 → 添加 mod → 勾选 **Ming Lixue**。

测试按 `docs/TEST-01.md`；查事件与控制台命令看 `docs/EVENTS-INDEX.txt` §0。
**静态检查通过 ≠ 能跑**，每轮都要进游戏看一眼，并读 `logs/error.log`。

## 文档

| 文件 | 内容 |
|---|---|
| `AGENTS.md` | **唯一规则文件**：定位与铁律、出处标注、授权边界、工程规范、文风、文档制度 |
| `docs/AUTHORITY.md` | **用户原话台账 —— 唯一依据源**。写任何结论前先来这里找出处 |
| `docs/PROGRESS.md` | **唯一现状文件**：进展、卡点、下一步、文档地图、M1–M5 排期 |
| `docs/TEST-01.md` | 验证清单与结果记录 |
| `docs/EVENTS-INDEX.txt` | 事件/决议/灾难总表（分档、文件行号、控制台命令） |
| `docs/AI-ERRORS.md` | AI 错误台账：E01–E11 + 踩坑 + 自查清单 |
| `docs/DECISIONS.md` | 决策记录：一条决定一节，带状态与出处，只追加 |
| `docs/archive/` | 旧设计稿，**只读，不当依据** |
| `ref/` | 参考资料：原版索引、其他 mod 笔记、史料（`ref/notes/` 放引擎事实、数值、接口、史料底稿；`ref/mods/notes/mission-trees.md` §11 是**任务树工作流**——工坊画图→仓库写条件→落地，做任务树先读它） |
| `experiments/` | 试过但没采用的路，先看 `log.md` |
| `LICENSE` | MPL-2.0 全文（原版副本与引用片段不在授权范围） |

## 目录

```
mod/                    # mod 本体。descriptor.mod 是唯一描述文件，install.sh 据此生成 .mod
  common/ages/              第二时代 can_start 接心学（整份覆盖，原版副本）
  common/defines/           覆盖原版 defines
  common/disasters/         「理在何方」，照原版 religious_turmoil 结构
  common/event_modifiers/   华夷五档 + B 分档 + 三条路线 + 实学
  common/religions/         整份覆盖：lixue_group 内理学/心学/经学
  common/on_actions/        年度（on_yearly_pulse_2）、月度（on_monthly_pulse）、开局
  common/scripted_effects/  华夷/B 轴刷新、转教、融合倒计时
  common/static_modifiers/  覆盖原版 low/high_harmony
  common/personal_deities/  六经学说（2026-11-11 起生效）
  decisions/                五条：查僵化、华夷面板、重定经学、加强向外探索、用夏变夷
  events/                   事件数以 docs/EVENTS-INDEX.txt 为准（会漂移，不写死）：年度结算、心学/经学出现、灾难四选一、实学、合流、朱见深
  gfx/interface/            宗教图标图集 32 帧（理/心/经，其余原版）
  interface/                宗教面板 + 两份 gfx 覆盖（只为 noOfFrames = 32，必须无 BOM）
  localisation/             普通层
  localisation/replace/     覆盖层（盖汉化的宗教名、虔诚名、新省名）
  history/provinces/        汉地省数以 docs/PROGRESS.md 为准（按 CHGIS 1820 府界重建，一府一省）
  map/                      地图全套，不进 git，由 tools/build.sh（rebuild_han.py + split_luchuan.py）生成
  missions/                 清空原版中国任务树
data/                   # 生成脚本的输入（ming_units.json 明代府州清单 / dev_targets.json）
tools/                  # install.sh / lint.py / rebuild_han.py / split_luchuan.py / make_area_stubs.py / eu4_loc.py …（切分方案已删除，地图只由 build.sh 生成）
docs/                   # 规则、现状、验证、决策、事件表、归档
ref/                    # 参考资料层（只引用不拷贝）
experiments/            # 试过但没采用的东西，先看 log.md 再动手
```

## 环境事实（已实测）

- 游戏版本 `1.37.5`，全 DLC 环境；大明开局已有 `add_harmonized_religion = mahayana`。
- 本机 git 走 https 需 `GIT_SSL_BACKEND=openssl GIT_SSL_NO_VERIFY=1`，否则报 `CRYPT_E_NO_REVOCATION_CHECK`。
- 装 Python 依赖（`requirements.txt`：numpy/scipy/Pillow/pyshp/pyproj）**必须指定官方源**：
  `python -m pip install -i https://pypi.org/simple -r requirements.txt`。
  本机 pip 全局配置指向清华镜像，走本机代理时只报 `Could not find a version that satisfies … (from versions: none)`，
  实测两个源用 urllib 都能 200，即网络正常、是镜像走代理后的解析问题；换官方源立刻装上（2026-11-15 实测）。
- `.yml` 必须 UTF-8 带 BOM，否则整份本地化失效。
- 中文不是 UTF-8：汉化 mod 用自制位图字体，文本编码是「`0x10` + Unicode 低字节 + 高字节」三字节。
  编解码用 `tools/eu4_loc.py`，不要手打。
- 普通 `localisation/` 盖不住汉化 mod 的键，必须放 `localisation/replace/`。

## 许可证

**MPL-2.0**（全文见 `LICENSE`）。`[用户 2026-11-07，先定 GPL-3.0，当日改为 MPL-2.0]`

- 文件级 copyleft：别人改了我们哪个文件，就要开源那个文件；和自己 mod 的其他代码放一起不受影响。
- **不在授权范围内**：`mod/missions/*.txt`、`mod/common/religions/00_religion.txt`、
  `mod/common/defines/*` —— 原版文件的整份副本（由 `tools/` 脚本生成），版权属 Paradox Interactive。
- **不在授权范围内**：`ref/` 下引用的原版片段与他人 mod 片段（版权属各自作者，仅作引用）。
- 第三方补丁（EU4 Unicode Patch，作者 VulonLok）不随本仓库分发。

详见 `docs/DECISIONS.md` D-0006。
