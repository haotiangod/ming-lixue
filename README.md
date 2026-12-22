# ming-lixue · 大明「理学」

《欧陆风云 IV》1444 年大明内容细化 Mod。以明代政治、制度、思想与边疆为题材，围绕王朝内政、外交、军事、财赋与宗教展开。在史实基础上容许有据可循的架空推演，使完成任务、制度改革及区域经营都有切实的游戏反馈。强度定位参考原版大明这类终局国家。

## 开发状态

目前为**初稿开发版**。106 项任务的拓扑与 Forge 参考树同步，条件、奖励、图标和描述已形成初稿，部分事件和宗教机制已在游戏中验证。任务条件、奖赏和平衡仍将经过持续实测和调整。

主要内容包括明代府州与边疆地图细化、两都与治河、宗室及科举、军事和财政改革、经略海疆与陆地边疆，以及以理学、心学、经学和华夷观为核心的思想宗教系统。理心之辩、华夷观、三教关系、宗教发展路线及后续终局内容仍会进一步细化。

最新开发进度、未完成内容及验证情况详见 [docs/PROGRESS.md](docs/PROGRESS.md)。贡献者请参阅 [AGENTS.md](AGENTS.md) 与 [docs/AUTHORITY.md](docs/AUTHORITY.md)。

## 安装与测试

```bash
python tools/build_module.py --all   # 第一步：从 src/ 生成 mod/ 下的构建产物（先做，否则 lint 会报缺文件）
python tools/build_loc.py           # 将明文本地化编译为游戏格式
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

## 打包与工坊更新

先按需运行 `bash tools/build.sh` 重建地图，再运行 `python tools/build_loc.py` 生成本地化。发布前更新 `mod/descriptor.mod` 的版本。打包命令会核对源码和生成文件，验证「再起茶马」的高亮以及 1444 年开局堡垒和贸易中心。

```powershell
# 生成内测 ZIP，并复核 ZIP 的文件清单与 SHA-256
.\tools\package_release.ps1

# 从完整 mod/ 生成工坊上传目录，沿用现有条目的名称、编号和封面
.\tools\package_release.ps1 -WorkshopTemplate '上一版的工坊目录'

# 更新原有条目后，对照上传目录核验订阅端的文件
python tools/package_release.py verify 'Steam 订阅目录' --reference '已验证的上传目录'
```

工坊目录生成在 `release/ming_lixue_<version>_workshop/`，可用 `-OutputDirectory` 指定输出位置。上传时选用这个目录。它无需注册到启动器的模组目录。下载校验通过后开一局 1444 年大明，悬停「再起茶马」并查看北京、南京的堡垒，完成游戏内验证。

## 文档

| 文件 | 内容 |
|---|---|
| `AGENTS.md` | **唯一规则文件**：定位与铁律、出处标注、授权边界、工程规范、文风、文档制度 |
| `docs/AUTHORITY.md` | **用户原话台账 —— 唯一依据源**。写任何结论前先来这里找出处 |
| `docs/PROGRESS.md` | **唯一现状文件**：进展、卡点、下一步、文档地图、M1–M4 排期 |
| `docs/TEST-01.md` | 验证清单与结果记录 |
| `docs/EVENTS-INDEX.txt` | 事件/决议/灾难总表（分档、文件行号、控制台命令） |
| `docs/AI-ERRORS.md` | AI 错误台账：E01–E11 + 踩坑 + 自查清单 |
| `docs/DECISIONS.md` | 决策记录：一条决定一节，带状态与出处，只追加 |
| `docs/WORKFLOW-HOTFIX.md` | 热修复流程记录：查最新存档与 error.log、构建与静态检查、推送、工坊包同步与上传 |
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
  missions/                 原版中国任务树覆盖及新的大明任务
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
