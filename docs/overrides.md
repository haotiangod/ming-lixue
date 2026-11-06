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
