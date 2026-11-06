# 交接文档

> 写给未来的自己，或者接手的人。目标：**不看聊天记录也能继续做下去。**

## 这是什么

EU4（1.37.5）mod：**重做 1444 年的大明**，宗教只是其中一块 `[用户 11-06 20:42]`。当前已动工的是宗教层，核心是三层结构（**这些层次与档数都是 AI 的设计，未经用户确认**）：
1. **国是**（华夷轴）——用户说过的是「两档：华夷大防与夷夏归一」`[用户 11-05 20:09]`，AI 做成了五档；两端档名（严夷夏之防／天可汗）也是 `[AI 命名]`；
2. **用夏变夷（B 轴，0–100）**，他们接受我朝法律礼制的深度，大防 +1/年、归一 −1/年 `[用户 11-05 20:22]`；
3. **儒家学说**（程朱／陆王／事功，三派互斥）`[AI 结构]`。

设计依据：先看 `AUTHORITY.md`（用户原话）与 `product.md`（按出处重写）；`design.md` 已过时，仅存档。史料在 `docs/history.md`，数值尺度在 `docs/eu4-numbers.md`。

## 现在能玩到什么程度

已经能进游戏（v0.1.0）：

| 能做 | 怎么看到 |
|---|---|
| 宗教改名 理学 | 宗教页签显示 Lixue |
| 五档国是切换 | 决议列表：Shift the State Doctrine…… |
| B 轴年度漂移 + 分档修正 | 每年自动结算，修正列表里出现 Assimilation: xxx |
| 三派学说互斥切换 | 决议列表：Adopt the Doctrine of…… |

还没做：任务线、灾难「祭如在」、吸收手法、三教槽位、极端档的任务解锁（现在是临时用 B 值代替）。

## 怎么装

```bash
bash tools/install.sh
```
脚本只往 `Documents/Paradox Interactive/Europa Universalis IV/mod/` 写一个 `ming_lixue.mod`，不碰游戏目录。
然后在启动器里加到播放集、勾选。卸载就删那个文件。

**仓库搬家后**：重跑一次 `install.sh`，它会把 .mod 里的 path 改成新路径。

## 代码结构

```
mod/
  descriptor.mod                   ← 唯一描述文件，.mod 由 install.sh 从它生成
  common/event_modifiers/
    zz_lixue_guoshi.txt            ← 五档国是修正
    zz_lixue_xueshuo.txt           ← 三派学说修正
  common/scripted_effects/
    zz_lixue_effects.txt           ← 国是「先清后挂」
    zz_lixue_xueshuo_effects.txt   ← 学说「先清后挂」
  common/on_actions/
    zz_lixue_on_actions.txt        ← 挂在 on_yearly_pulse_2（原版空槽）
  decisions/
    zz_lixue_guoshi_decisions.txt  ← 国是切换（带 10 年冷却）
    zz_lixue_xueshuo_decisions.txt ← 学说切换（100 ADM + 25 威望 + 10 年冷却）
  events/
    zz_lixue_yearly.txt            ← lixue.1 年度结算；lixue.2 调试
  localisation/
    zz_lixue_l_english.yml
    zz_lixue_xueshuo_l_english.yml
tools/
  install.sh                       ← 挂载/搬家
  lint.py                          ← 提交前跑一次
experiments/                       ← 失败尝试的存档，见其 README
```

## 命名约定

- 所有 id 前缀 `lixue_`，文件名前缀 `zz_`（尽量晚加载，避免被别的 mod 覆盖）。
- A 轴用 **country flag**（`lixue_a_m2`…`lixue_a_p2`）+ 对应修正，不用数值变量——flag 在 `debug_mode` 下能直接看。
- B 轴用**变量** `lixue_yongxia`（0–100），因为它要连续漂移。
- 改档一律走 `lixue_set_guoshi_*` / `lixue_set_xueshuo_*`，不要直接 `add_country_modifier`，否则会同时挂两个档。

## 已经踩过的坑

见 `docs/pitfalls.md`。最短版本：**先查数值值域，再写修正**；**名词先查原典**。

## 下一步（按优先级）

1. 极端档的任务解锁（现在临时拿 B ≤ 20 顶替 `lixue_mission_po_xie` 旗标）。
2. 灾难「祭如在」（设计在 `docs/design.md` §6）。
3. 三教槽位（第 2 层，见 design §2）。
4. 任务线「重申祭祀」与终局路线（**数目未定**，见 `spec-endings.md` 头部）。
5. 中文本地化：现在只有英文。要中文，两条路——把 l_english 内容换成 GBK 编码（参考已装的「大明·经纬万邦」做法），或装字体 mod 后用 UTF-8。
