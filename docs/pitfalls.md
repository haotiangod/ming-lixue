# 踩坑与失败尝试

> 这份文件是给未来的自己/接手者看的。记的是「试过什么、为什么不行」，不是结论。
> 项目里已经踩过的坑按时间排序。
>
> **AI 自己犯的错（E01–E10，含证据与自查清单）另见 `AI-ERRORS.md`。** 本节只记技术踩坑。

## 1 B 轴定义反了（v0.1 → v0.2）

v0.1 把「用夏变夷」理解成「我们吸收了多少外来东西」，于是 B 高 = 我们被同化。
错。孟子原话「用夏变夷」主语是夏、宾语是夷，改的是夷。B 应该是**他们接受我朝法律礼制到什么程度**。
**教训**：名词先查原典再用，别按字面猜。

## 2 buff 尺度离谱（v0.2 → v0.3）

v0.2 给 A+2 写 `tolerance_heathen +2`，看着挺多。实际容忍基准是异教 **−3**，上限 +3，+2 只到 −1，连「省份算不算统一度」的门槛（0）都没跨过。
**教训**：改任何修正前，先查它的值域和门槛（见 `eu4-numbers.md`）。

## 3 断言「和谐的档位效果硬编码」是错的（v0.2）

当时只看了 `defines.lua` 的 4 个常量，就下结论说效果改不了。
实际 `high_harmony` / `low_harmony` 在 `common/static_modifiers/00_static_modifiers.txt:1797-1813`，整份可覆盖。
**教训**：说「改不了」之前，先在 `static_modifiers` / `event_modifiers` / `scripted_effects` 里各搜一遍。

## 4 想砍掉和谐 → 归一路线直接死（v0.3）

原计划把理学换成 isolationism，砍掉 `uses_harmony`。
但文化转化的前置是「省份宗教 = 国教，**或已和谐**」。砍了和谐，禁传教的归一路线永远无法转化任何异教省份的文化，「禁传教 + 缓慢同化」这个组合归零。
**教训**：删一个机制前，先 grep 它是不是别的机制的前置条件。

## 5 isolationism 的档位是全局共享的

原本想直接把理学的 A 轴挂到 `uses_isolationism`，复用幕府那五档。
wiki 明确写「isolationism level can only be changed globally and is defined for every country using this mechanic」——挂上去日本会一起吃你的修正，档位名也共享。
**现在做法**：借交互模式（离散五档、事件推动、每档一个国策包），实现用自建 flag + 国家修正。

## 6 on_startup / on_yearly_pulse 已被原版占用

- `on_startup`（`common/on_actions/00_on_actions.txt:4`）有原版内容（`emperor` 作用域等），**不能覆盖**。
- `on_yearly_pulse`（同文件 2048 行）挂了 `flavor_mos.3`，覆盖会丢掉它。
- 原版留了空槽 `on_yearly_pulse_2` ~ `_5`（2053-2060 行），mod 应该用这里。

**现在做法**：初始状态不用启动事件，改由「第一次点决议时 else 分支兜底」；年度结算挂 `on_yearly_pulse_2`。
⚠ 待验证：引擎是否真的会触发 `_2`（目前只在原版文件里看到空定义，没找到文档说明）。

## 7 本地化文件必须 UTF-8 带 BOM

`.yml` 没有 BOM，EU4 会整份忽略，表现为「所有文字变成键名」。
**现在做法**：`tools/lint.py` 会检查 BOM。用编辑器另存时也要注意别丢。

## 8 决议的本地化键是 `_title` / `_desc`

不是 `<id>` 本身。`<id>` 是修正/事件的键名，决议要 `_title` 和 `_desc`。

## 9 一神教不能当整体处理

原以为「一神教省份」是一个变量。实际景教（东方教会）容祖、天主教禁祭祖，对儒家祭祀的兼容性完全相反。
**现在做法**：`absorption.md` 里按宗教组分开给规则（coptic 组 B +50%，catholic 组 B −50%，jewish 不可吸收）。

## 待验证清单（写代码前必须实测，不要假设）

1. `on_yearly_pulse_2` 是否真的每年触发（本仓库 v0.1 代码依赖它）。
2. `missionaries = -1` 在**国家修正**里是否生效（原版只在 `subject_type_upgrades` 的 modifier 块里用过）。
3. `missionaries` 归零后，省份面板的传教按钮是否消失。
4. `custom_gui` 元素挂进 `interface/countryreligionview.gui` 是否可行（如果以后要做宗教面板 UI）。
5. 非 shinto 宗教带 `uses_isolationism` 时面板是否显示（如果以后改用隔离主义）。
