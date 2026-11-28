# 中文本地化与人名：正确方法与失败边界

> 2026-11-28 定稿。只写「现在该怎么做」与「以前为什么失败」。
> 引擎事实带 `文件:行`；项目实现带路径。每次实验的原始输出见
> `docs/TRACE/2026-11-27.md` 与 `docs/TRACE/2026-11-28.md`。

## 0 一句话

**普通文本走 `_local/*.yml` 编码链路；历史脚本里的姓名不走 localisation，用 `«中文»`；
固定人名写成一整串（姓 名）；随机人名只能靠 `dynasty_names` 的 `0xBF` 把姓顶到前面，
引擎拼装顺序改不了。**

## 1 普通文本：唯一链路

1. 明文只改 `_local/*.yml`（UTF-8 **带 BOM**，可直接写中文）。
2. 跑 `python tools/build_loc.py`：编码成「`0x10` + Unicode 低字节 + 高字节」三字节，
   写入 `mod/localisation/`；`zzzz_` 开头的进 `mod/localisation/replace/`（覆盖层，优先级最高，
   用来盖汉化 mod 的同名键）。
3. 不许手打、不许手跑 `eu4_loc.py encode` 单文件（必漏）；校验用 `build_loc.py --check` / `--verify`。
4. `.txt` / `.gui` / `.gfx` **一律无 BOM**；只有 `.yml` 带 BOM（见 `AGENTS.md` §8.1）。
5. 名字池里的中文**必须带引号**：写 `"«瞻基»"`，不能写裸 `«瞻基»`。
   裸写法编码后没有引号，引擎不认；补充包与天朝日不落都是带引号（`tools/import_culture_names.py:109-111`，
   证据见 `docs/TRACE/2026-11-28.md:4-20`）。

## 2 不走 localisation 的文本：历史脚本姓名

`history/countries`、`define_ruler` / `define_heir` / `queen` 的 `name` / `dynasty`
**不查本地化键**；写 loc 键会原样显示键名（`docs/PROGRESS.md` 2026-11-27 段）。

正确写法：在 `src/` 里写 `«中文»` 标记，`tools/build_module.py` 调 `tools/eu4_bytes.py`
编成补丁字节：

- 固定君主：`name = "«祁镇»"` + `dynasty = "«朱»"`；`dynasty` 由 `encode_marked` **自动前置 0xBF**，
  游戏内显示「朱祁镇」。
- 固定配偶：`queen = { name = "«锦鸾»" dynasty = "«钱»" }`
  （`src/state/history/countries/MNG - Ming.txt:193-199`），显示「钱锦鸾」。
- **顺序就是书写顺序**：固定人名写成一整串即可，不需要任何技巧。

## 3 随机人名：姓从哪来、为什么总是「名 姓」

引擎生成随机人名时把「名」与「姓」拼成一串再存盘，顺序在引擎里定死。能干预的只有两点：

| 来源 | 作用 | 现状 |
|---|---|---|
| `common/cultures/*.txt` 的 `male_names` / `female_names` | 随机「名」池 | 已换成中文编码名（14 个汉文化，3834 条） |
| `common/cultures/*.txt` 的 `dynasty_names` | 随机「姓」池；每条姓氏前加 `0xBF` = **姓在前** | 已给 14 个汉文化补上（`tools/add_han_dynasty_names.py`，写入 `src/religion/common/cultures/00_cultures.txt`，`data/modules.json:14`） |
| `common/countries/<TAG>.txt` 的 `monarch_names` / `leader_names` | 君主/顾问/将领名池 | 大明已平移天朝 245 条（`tools/import_ming_names.py`，`src/state/common/countries/Ming.txt:35,407`） |

**关键事实**：`leader_names` 里的 `0xBF` 在生成姓名时会被剥掉；真正让「姓」排在前面的是
`dynasty_names` 的 `0xBF`。没有 `dynasty_names` 时姓氏回退到 `leader_names`，于是显示「名 姓」
（`tools/add_han_dynasty_names.py:5-8`）。

**已验证**：配偶已做成「姓 名」（用户 2026-11-28 确认）。
**仍未解**：随机顾问的姓名顺序仍可能「名 姓」——这是引擎拼装顺序，纯脚本 mod 改不了；
风云世纪两千年与天朝日不落同样如此（用户 2026-11-28 结论）。此前用外置 DLL（MonarchNameFix）
可合成，但已按用户要求卸载，本仓不引入二进制。

## 4 历史名臣：固定名，唯一可靠

随机池不可控，名臣就不要走随机池。两种写法，效果都是「姓 名」：

1. `history/advisors/zz_lixue_ming_dachen.txt`：固定条目（当前为注释占位，改用事件投放）。
2. 事件里 `define_advisor = { name = "«【首辅】张居正»" type = ... skill = 3 discount = yes }`
   （`src/court/events/zz_lixue_ming_dachen.txt:42,76,113`；原版先例
   `missions/DOM_Chinese_Missions.txt:2063`）。`name` 是单串，写什么显示什么。

配套：

- 顾问类型在 `src/state/common/advisortypes/zz_lixue_advisortypes.txt`（`lixue_shoufu:12`、
  `lixue_qingguan:27`），可挂任意 modifier；`chance = { factor = 0 }` 只关随机生成，
  不影响 `history` / `define_advisor` 投放。
- 头像在 `src/state/interface/zz_lixue_advisors.gfx`（复用原版 statesman 贴图）。

## 5 失败史：顾问为什么一直「汉化不了」

| 现象 | 根因 | 修法 | 证据 |
|---|---|---|---|
| 写 loc 键给历史人物姓名，显示键名 | `history` 的 `name`/`dynasty` 不走 localisation | 改 `«中文»` 标记 + 构建期编码 | `PROGRESS.md` 2026-11-27 |
| 名字池写了中文仍显示拼音 | 裸 `«名»` 编码后没有引号 | 改成 `"«名»"` 并重跑导入 | `TRACE/2026-11-28.md:4-20` |
| 顾问名池整体不生效 | 诊断残留把 `00_cultures.txt` 换成补充包完整版、`zz_lixue_cultures.txt` 产物缺失 | 恢复源码产物、删测试组 | `TRACE/2026-11-28.md:173-190` |
| 顾问「名 姓」 | 姓氏取自 `leader_names`，其 `0xBF` 被剥 | 补 `dynasty_names`（每条姓氏前 `0xBF`） | `add_han_dynasty_names.py:5-12` |
| 配偶「朱棣媳妇」未汉化 | `history/countries` 缺 `queen` 块 | 补 `name` + `dynasty` | `TRACE/2026-11-28.md:164-168,186-199` |
| 随机顾问顺序仍反 | 引擎拼装顺序，脚本不可改；两参考 mod 同样 | 名臣改固定名；随机顾问接受现状 | 用户 2026-11-28 结论 |

## 6 边界

- 换汉化 mod 或游戏版本可能整链失效（依赖其字库与双字节补丁）。
- 随机顾问/将领的姓名顺序：**不修**，除非用户同意重新引入 DLL；与风云/天朝保持一致。
- 名臣统一走 `define_advisor` / `history` 固定名，且必须 `fire_only_once = yes`。

## 7 复跑

```bash
python tools/import_culture_names.py          # 名字池（带引号）
python tools/add_han_dynasty_names.py         # 汉文化 dynasty_names（0xBF）
python tools/import_ming_names.py             # 大明 monarch_names / leader_names
python tools/build_module.py --module=religion --module=state --module=court
python tools/build_loc.py
python tools/lint.py
```
