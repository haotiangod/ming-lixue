# 模块 01：经学最小版（春秋三传）

> **AI 设计建议，未确认。** 只有标 `[用户 日期 时间]` 的是原话。另注：明代科举《春秋》用胡传，三传降为经下分注，本模块的「三/四选一」写法需按 `spec-classics.md` §0 校正。

> 第一个能跑的练手模块。范围刻意压到最小：**一个任务、一个事件、三个修正**。
> 目的不是做完经学，是把「任务 → 事件 → 永久修正」这条链跑通。

## 1 为什么是它

- 不依赖宗教定义（不用碰 2600 行的 `00_religion.txt`）
- 不依赖 harmony 改造
- 一个模块同时验证四件事：任务能否挂载、任务能否触发事件、永久修正能否正确互斥、轴 flag 能否被推

## 2 范围（第一版只做这些）

| 项 | 内容 |
|---|---|
| 任务树 | 1 个，`slot = 5`，`potential = { tag = MNG }` |
| 任务 | `lixue_jx_chunqiu`：定《春秋》义例 |
| 事件 | `lixue.10`：三传取舍（左氏 / 公羊 / 谷梁） |
| 永久修正 | `lixue_jx_zuoshi`、`lixue_jx_gongyang`、`lixue_jx_guliang` |
| 本地化 | 任务名、事件标题与描述、三个修正名 |

**第一版不推 A 轴**。推轴涉及既有 flag 体系，等这条链验证通过再加。

## 3 定义

```txt
lixue_jx_chunqiu = {
	icon = mission_restore_order
	required_missions = { }
	position = 0
	trigger = {
		adm_tech = 4
		stability = 1
	}
	effect = {
		country_event = { id = lixue.10 days = 1 }
	}
}
```

事件三选一：

| 选项 | 修正 | 效果 | 思想史依据 |
|---|---|---|---|
| **左氏传** | `lixue_jx_zuoshi` | 稳定成本 −10% | 重礼法秩序，重名分与事实 |
| **公羊传** | `lixue_jx_gongyang` | 异教容忍 +1 | 「夷狄进于中国则中国之」，为用夏变夷提供经典依据 |
| **谷梁传** | `lixue_jx_guliang` | 正统 +0.3/年 | 重名分，严君臣之别 |

三者互斥，事件里用 `add_country_modifier`，切换不需要（一次定终身）。

## 4 文件清单

```
mod/missions/zz_lixue_missions.txt          新建
mod/events/zz_lixue_jingxue.txt             新建
mod/common/event_modifiers/zz_lixue_jingxue.txt   新建
mod/localisation/zz_lixue_jingxue_l_english.yml   新建
```

## 5 验证清单（进游戏逐条看）

| # | 看什么 | 期望 |
|---|---|---|
| 1 | 任务面板 | 出现「定春秋义例」，**且不与原版中国任务树重叠** |
| 2 | 完成条件 | 行政科技 4 + 稳定 +1 时任务可点 |
| 3 | 点击后 | 一天后弹出事件 |
| 4 | 选公羊 | 国家修正列表出现「公羊」修正，异教容忍 +1 |
| 5 | 修正名 | 不能显示为裸键名（说明本地化生效） |
| 6 | `error.log` | 无新增报错 |

**第 1 条是最大风险点**：原版两套中国任务树占了 slot 1–5，我们新开 slot 5 可能与 DOM 版撞位。撞了就说明必须覆盖原版文件并排除 MNG——这正是要测的东西。

## 6 已知风险

1. **slot 冲突**：DOM 版中国任务树用了 slot 1–5。可能出现两套任务同时显示，或新任务不显示。
2. **任务树文件必须带 `potential`**，否则会给所有国家显示。
3. **`icon` 必须用原版存在的 mission icon 名**，拼错会导致任务不显示且不报错。
4. 本地化键缺 `_title` / `_desc` 会导致显示裸键名，lint 能查。

## 7 做完之后

如果这条链跑通，接着按同样结构铺：

- 五经其余四部（诗、书、易、礼）
- 心学思潮累积 → 理心之辩
- 本朝作注

如果 slot 冲突解决不了，就回头处理与「大明·经纬万邦」的共存，那是所有任务线的前置。
