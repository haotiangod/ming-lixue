# 覆盖清单（原版文件）

> 每覆盖一个原版文件，在这里登记一行。规则见 `PROJECT_RULES.md` §4 第 7 条。
> **所有覆盖文件都由脚本生成，不手改。** 原版更新后重跑对应脚本。

## 清单

| 覆盖文件 | 原版行数 | 生成脚本 | 改了什么 | 为什么必须整份覆盖 |
|---|---|---|---|---|
| `missions/Chinese_Missions.txt` | 178 | `tools/make_missions_blank.py` | 2 个 series 的 `potential` 加 `NOT = { tag = MNG }` | 同一 slot 不能有两套任务并存；大明要空出 slot 1–5 给我们的任务树 |
| `missions/DOM_Chinese_Missions.txt` | 7480 | `tools/make_missions_blank.py` | 15 个 `ming_missions_*` 的 `potential` 加 `NOT = { tag = MNG }` | 同上（本机有 Domination，实际生效的是这份） |
| `common/religions/00_religion.txt` | 2600 | `tools/make_religion.py` | 替换 `confucianism` 整块（当前只加了一条 `tolerance_own = 1`） | EU4 没有「只改一个宗教」的字段级机制，只能整份替换 |

## 逐条说明

### missions（清空原版任务树）

**做法**：整份复制，只给大明能看到的 series 的 `potential` 加一条 `NOT = { tag = MNG }`。

**没有采用「把文件删空」**，理由三条：

1. 原版 mission 之间有 `required_missions` 交叉引用，删一半会留下悬空引用
2. `chinese_kingdoms_1..5` 是给分裂中国的诸侯用的，删了大明之外的国家也没任务
3. 整份复制 + 加一条排除，是社区已在用的做法（大明·经纬万邦就这么干）

**关掉的 15 个 series**（DOM 版）：

```
ming_missions_1             ming_missions_4
ming_missions_1_b           ming_missions_4_generic
ming_missions_1_c           ming_missions_4_dynamic_1
ming_missions_2             ming_missions_4_dynamic_2
ming_missions_2_b           ming_missions_4_b
ming_missions_3             ming_missions_4_moh
ming_missions_3_b           ming_missions_5 / ming_missions_5_b
```

**没动的**：`chinese_kingdoms_1..5`（诸侯任务，potential 里不含 MNG）。

**验证**：`diff` 原版与生成文件，应该只有 15 行新增（DOM 版）/ 2 行新增（无 DLC 版）。

### religions（宗教覆盖）

**做法**：整份复制，用脚本里的 `OUR_CONFUCIANISM` 常量替换 `confucianism` 整块（原版 1553–1566 行）。

**当前状态**：练手版，只加了一条 `tolerance_own = 1`，用来验证「整份覆盖 + 只改一个宗教」这条路。数值是占位。

**验证**：`diff` 应该只有 1 行新增。

## 与其他 mod 的冲突

| mod | 冲突文件 | 处理 |
|---|---|---|
| 大明·经纬万邦 | `missions/Chinese_Missions.txt`、`missions/DOM_Chinese_Missions.txt` | 它不在「自己的Mod」播放集里。若同集启用，**我们排在它之后**（加载越晚越优先） |

启动器里改播放集顺序，别改 `.mod` 文件。

## 别的 mod 怎么替换任务树（实测了本机五个）

`missions/*.txt` 是**文件级替换**：mod 里有同名文件，原版那份整个不加载。所以只要放一个文件进去，里面写什么就是什么，原版对应的 series 全部消失。

本机实测：

| mod | Chinese_Missions.txt | DOM_Chinese_Missions.txt | 做法 |
|---|---|---|---|
| 原版 | 178 行 | 7480 行 | — |
| 萬方景明 | **0 行（空文件）** | 4352 行 | 空文件直接关掉整个 series；DOM 版整份改写 |
| 风云世纪两千年 v18 | 1576 行 | 6179 行 | 整份复制后逐 series 改写 |
| 天朝日不落 | 180 行 | 7514 行 | 整份复制，微调 |
| 大明·经纬万邦 | 309 行 | 11374 行 | 整份复制 + 加 `NOT = { tag = MNG }` 让位给自己新建的 series |

**结论：空文件也能跑**（萬方景明就是 0 行）。所以「能不能替换」不是问题，问题是要不要保留别人的任务。

### 三种做法与代价

| 做法 | 谁受影响 | 代价 |
|---|---|---|
| **空文件 / 整份替换** | 所有东亚国家都没有这套任务 | 最省；但 `chinese_kingdoms_*` 也一起没了，分裂中国的诸侯国变空白 |
| **整份复制 + 改 potential**（我们） | 只有大明 | 仓库里多 7600 行原版内容，原版更新要重跑脚本 |
| **整份复制 + 重写每个 mission**（风云世纪、经纬万邦） | 取决于写法 | 工作量最大，等于重做整套任务树 |

我们选第二种，因为：将来诸侯国那套（`chinese_kingdoms_*`）还要留着给别的国家用，或者以后可能要给它们写任务。如果确定永远不管它们，换成空文件能省 7600 行。

**2026-11-06 用户确认：只改大明，别的国家先不动。** 所以维持第二种做法，不换成空文件。
