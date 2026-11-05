# ming-lixue · 大明「理学」

EU4 大明 mod：把儒教改造为**理学**。两条轴 + 一层儒家学说（三教权重还没做）。

- **轴 A｜华夷（五档国是，不是连续拉条）**：严夷夏之防 ←→ 天可汗。管态度与排他性。中间三档可来回切，两端只能任务解锁且不可逆。
- **轴 B｜用夏变夷（0–100）**：他们接受我朝法律礼制到什么程度。大防 +1/年，归一 −1/年。
- **儒家学说（已做）**：程朱格物／陆王心即理／事功经世致用，三派互斥，切换要 100 ADM + 25 威望 + 10 年冷却。
- **三教权重（未做）**：儒／释／道三组修正槽，各最多 3 级，全局总槽 5——吃不满，必须选边。

一句话：**大防 = 一省一省把人变成我们；归一 = 一个宗教一个宗教把人算成我们。**

## 当前状态

**v0.1.1 可进游戏**：改名 + 五档国是 + B 轴漂移 + B 分档修正 + 三派儒家学说。

未做：任务线、灾难「祭如在」、三教槽位、极端档的任务解锁（现在临时拿 B ≤ 20 顶替旗标）。

静态检查过了，**还没在游戏里实跑过**。

安装与测试见 `docs/install.md`（一条命令，不动游戏目录）。

```bash
bash tools/install.sh   # 挂到游戏 mod 目录
python tools/lint.py    # 静态检查
```

## 文档

| 文件 | 内容 |
|---|---|
| `docs/handover.md` | 交接文档：现在能玩到哪、代码结构、命名约定、下一步 |
| `docs/install.md` | 怎么装、怎么测、已知限制 |
| `docs/pitfalls.md` | 踩过的坑与失败尝试、待验证清单 —— **接手前先读这个** |
| `docs/design.md` | 三层结构、五档国是、与原版机制的接口、灾难与三个终局 |
| `docs/eu4-numbers.md` | 容忍／传教／和谐／文化转化的实际数值与出处 |
| `docs/absorption.md` | 三种吸收手法（真主之影／圣人赎罪／三位一体）+ 景教特例 |
| `docs/history.md` | 每条设计元素的史料，带出处 |
| `docs/eu4-interfaces.md` | 1.37.5 接口清单（文件:行号）、三条实现路径、未验证项 |
| `docs/localisation-zh.yml` | 中文本地化（需字体支持） |

## 目录

```
ming_lixue.mod          # 给游戏启动器看的描述文件（install.sh 会拷到 mod 目录）
mod/                    # 这就是 mod 本体
  common/event_modifiers/   国是五档 + B 分档 + 三派学说的永久修正
  common/scripted_effects/  清空/设定国是、刷新 B 分档
  common/on_actions/        挂 on_yearly_pulse_2（不覆盖原版 on_yearly_pulse）
  decisions/                国是切换（2 张，带冷却）、学说切换（3 张）、调试 1 张
  events/                   年度结算（隐藏）、调试事件
  localisation/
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
