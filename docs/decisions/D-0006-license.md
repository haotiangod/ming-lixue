# D-0006 许可证：GPL-3.0

**状态**：已定
**日期**：2026-11-07
**决定人**：用户

## 决定

本仓库所有代码、脚本、文档采用 **GPL-3.0**。全文见仓库根 `LICENSE`。

## 理由（用户原话）

> 「我们所有代码采取GPL-3.0协议」

`[AUTHORITY: 2026-11-07 01:43]`

## 范围（重要，写清楚以免误会）

| 属于 GPL-3.0 | 不属于 |
|---|---|
| `mod/` 下我们写的 `.txt`（event_modifiers / scripted_effects / decisions / events / on_actions / static_modifiers 等） | `mod/missions/Chinese_Missions.txt`、`DOM_Chinese_Missions.txt`、`common/religions/00_religion.txt` —— 这三份是**原版文件的整份副本**，版权属 Paradox，由生成脚本维护 |
| `tools/*.py`、`tools/*.sh` | `ref/` 下引用的原版片段与 mod 片段（版权属各自作者，只作引用） |
| `docs/` 下所有文档 | 第三方补丁（EU4 Unicode Patch，作者 VulonLok），不随本仓库分发 |
| `gfx/` 下我们生成的图标 | 游戏本体美术资源 |

## 为什么必须写清范围

GPL-3.0 只在**我们有权授权的部分**上生效。把 Paradox 的文件整份复制进仓库，我们无权对它们再授权——那不是「我们开源了原版」，那是无效声明。

生成脚本（`tools/make_missions_blank.py`、`make_religion.py`）属于我们，GPL 覆盖；它们读原版、写出副本，副本本身不入授权范围。

## 后果

- 别人可以 fork、改、再分发，但必须同样开源。
- 若将来要发布到创意工坊，需确认工坊条款与 GPL 不冲突（未验证）。
- 合作者提交代码即视为同意 GPL-3.0（写进 `CONTRIBUTING.md`）。
