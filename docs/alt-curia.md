# 备选方案：用原版教廷（papacy）承载宗教 UI

> 状态：**已从现役代码移除，仅留档**。`[用户 2026-11-07 19:39]`「把这个教廷等等作为备选方案留档」。
> 现役方案改为伊斯兰机制（虔诚 + 学派），见 `mod/common/religions/00_religion.txt` 的 `lixue_group`。

## 1 做过什么

| 步骤 | 文件 | 结果 |
|---|---|---|
| 在儒教块挂 `papacy = { papal_tag = MNG; seat_of_papacy = 1821; election_cost = 5 }` | `common/religions/00_religion.txt` | 右下角出现教廷按钮，窗口能开 |
| 六经做成教廷行动（`cost = 50` 教廷影响，`duration = -1` 永久修正） | 同上 | 窗口右上出现 6 个图标 |
| 六经做成金玺诏书（`PICK_GOLDEN_BULL_COST = 0`） | `common/golden_bulls/00_golden_bulls.txt`、`common/defines/zz_lixue_defines.lua` | 面板可开，六条未及实测 |
| 面板里的教廷数值换成虔诚条 | `interface/countryreligionview.gui` | 未实测；改的是 `catholic_specific_window`，会连带天主教 |

提交：`2ce610a`（教廷 + 行动）、`20c0488`（诏书 + 虔诚）。回滚参考这两条。

## 2 为什么留档而不用

1. **金玺诏书是全教共遵**：原版文本 `PAPAL_BULL_EXPLANATION` 写明「benefits all Catholic Countries」，且「last until the current Pope dies」。承载不了「各国遵循不同注本」的需求。
2. **教廷窗口的枢机表是引擎数据**（按省份/发展度生成的枢机），脚本不能换数据源，只能整块隐藏。
3. **面板里的教廷块属于 `catholic_specific_window`**：带 `papacy` 的宗教会读这个窗口，删它等于连带改天主教，和「两教独立」的前提冲突。
4. 教廷真正有用的只有两点：**独立窗口不占面板**、**能看时间类数值**。这两点用别的机制也能达到。

## 3 实测到的事实（可复用）

- `papal_tag = MNG` 时，大明在「在职的枢机」表里几率 **100%**，即大明就是教廷控制者。
- 原版 `PICK_GOLDEN_BULL_COST = 400` 付的是教廷国库；大明开局国库 1.92，不改常量点不动。
- 教廷窗口的文件是 `interface/papacy.gui`，行动列表 `action_gridbox`（4×40px 图标），金玺诏书按钮 `pick_golden_bull_button`。
- 1.37 支持 `common/defines/*.lua` 只写一行覆盖常量（女仆之国同法）。

## 4 若要复活

1. 从 `2ce610a` / `20c0488` 取回文件；
2. 儒教块重新挂 `papacy`；
3. 决定六经走「教廷行动（每国自选、可锁）」还是「金玺诏书（全教共遵、换代失效）」——两者语义不同，不能混。
