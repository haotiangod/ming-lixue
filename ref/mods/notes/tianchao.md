# 天朝日不落（workshop 1728520255）

> 版本：1.37 适配版。许可：未声明。
> **只记做法，不复制代码。**

## 1 它怎么改儒教

**关键发现：它不是覆盖原版 `00_religion.txt` 里的 `confucianism` 块，而是在另建的 `CE_religion.txt` 里重新定义同名宗教。**

| 文件 | 作用 |
|---|---|
| `common/religions/00_religion.txt:1553` | 原版 `confucianism`，它照抄过来但基本清空（`country = {}` 里全是注释） |
| `common/religions/CE_religion.txt:101` | **真正的定义**：`confucianism = {}` 带 `harmonized_modifier`、`aspects_name` |
| `common/religions/CE_religion_ex_harmony.txt` | 和谐相关的扩展 |
| `common/religions/DS_religion.txt`、`MZ_religion.txt` | 其他宗教组 |

**同名宗教重复定义谁生效**：它两份都放了同名块，实际行为需要实测确认（`[未验证]`）。

## 2 aspects（信条）怎么写的

**不是单独的 `common/religious_aspects/` 目录**（原版没有这个目录），而是**内联在宗教定义里**：

```
CE_religion.txt:142   aspects_name = LIXUE_ASPECTS
CE_religion.txt:170   aspects = { ... }
```

`aspects_name` 是本地化键前缀，`aspects = { }` 里逐条写效果。这套是原版圣公宗/新教的机制，任何宗教都能挂。

**对我们的意义**：经学的「注法」「信条」可以走这条路，不需要自造面板。`archive/blueprint.md` 里写「见 archive/spec-classics.md」的部分可以按这个结构落。

## 3 能借什么

| 想法 | 我们的用法 | 要复制代码吗 |
|---|---|---|
| 在自建文件里重定义同名宗教 | 我们可以不整份覆盖 2600 行，改成新建文件只写 `confucianism` 块 | 否，照结构自己写 |
| `aspects_name` + 内联 `aspects` | 经学信条系统 | 否 |
| `harmonized_modifier` 自定义 | 乙轴满值后的效果 | 否 |

## 4 不能借什么

- 它的 49 条 aspects 内容（那是它的设计，不是史料）
- 数值（它的平衡体系与本 mod 无关）
- 它的本地化文本

## 5 摘录

> `CE_religion.txt:140-142`
> `harmonized_modifier = harmonized_CE_confucianism`
> `aspects_name = LIXUE_ASPECTS`

（仅 2 行，用于说明字段名，不构成复制。）
