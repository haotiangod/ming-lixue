# 本机已装 mod 清单与相关性

> 来源：`%USERPROFILE%\Documents\Paradox Interactive\Europa Universalis IV\mod\*.mod`
> （macOS/Linux：`~/Documents/Paradox Interactive/Europa Universalis IV/mod/`）
> 实际文件在 `<Steam 库>\steamapps\workshop\content\236850\<id>\`，路径可用 `EU4_WORKSHOP_DIR` 覆盖。
>
> **许可状态：全部「未声明」。** 创意工坊 mod 默认版权归作者，没有 LICENSE 文件不等于可以复制。规则见 `ref/README.md` §4。
>
> 「相关」= 值得读它的写法。不等于可以抄代码。

## 1 与本项目相关（优先读）

| id | 名称 | 为什么相关 | 能学什么 | 笔记 |
|---|---|---|---|---|
| 1728520255 | 天朝日不落 | 唯一在儒教上做过机制改造的 | `aspects_name` 49 条信条、harmony 语义改造、宗教面板 | `notes/tianchao.md` |
| 3832149216 | 大明·经纬万邦 | 同样针对大明，任务树 + custom_gui + 中文 | 任务整份替换 + `NOT = { tag = MNG }` 让位；`custom_gui` 挂载已在本机跑通 | `notes/jingwei.md` |
| 2334831204 | 萬方景明 | 用空文件关掉整套中国任务 | 最省的任务替换写法（0 行文件） | `notes/wanfang.md` |
| 2935149060 | 风云世纪两千年 v18 | 大规模重写中国任务 | 长任务链怎么组织、series 怎么拆 | `notes/fengyun.md` |
| 3354873804 | 帝国风云 | 大型 overhaul，含政体与机制 | 多系统怎么互不打架 | 待写 |
| 2971169626 | 大明任务树&理念拓展 | 只扩大明，轻量 | 小体量任务 mod 的结构 | 待写 |
| 2910564244 | 中国扩展：盛世明华梦 | 中国区内容扩展 | 事件密度与本地化 | 待写 |
| 3814048400 | EU4 UTF8 支持补丁 | 可能绕开三字节编码 | 若可用，本地化流程能大幅简化 | `notes/localisation.md` |
| 1999055990 / 2976470733 / 3813976975 | 中文语言 mod（三个版本） | 我们现在依赖它的位图字体编码 | 三字节编码规则、`replace/` 覆盖层 | `notes/localisation.md` |
| 3478931726 | pulse by yourself | on_actions 调试工具 | 验证脉冲是否触发 | 待写 |

## 2 其他（暂不相关）

| 类别 | mod |
|---|---|
| 界面 / UI | Doge's Estate Interface（3106298084）、Event UI Expansion（3414246813）、Bigger UI（788906833）、中式事件框（3285346728） |
| 地图 / 图形 | Graphical Map Improvements（253263609）、Map Optimization（3311440885）、Colored Mapmodes（3390117335）、省份扩展（3271647178 / 3271917085）、版图包（3530070245 / 3530071116） |
| 字体 | 简中地图字体（3468672461）、loli font（3296376515） |
| 自动化 / 工具 | Automated Operation（2743798482）、Advanced Automation XY（2898287623）、Back to main menu（3813939575） |
| 二次元 / 美化 / 音乐 | Touhou 系列、Anime Universalis、女仆系列、国家娘美化、旗帜、ACGR Music 等 |
| 其他 overhaul | Doge Shattered Europa（2152606065）、原版BUG修复（3810771970） |

## 3 冲突面（开新播放集前先看）

| 冲突点 | 涉及 mod | 处理 |
|---|---|---|
| `missions/Chinese_Missions.txt`、`DOM_Chinese_Missions.txt` | 经纬万邦、萬方景明、风云世纪、天朝日不落 | 同一 slot 只能一套；我们加载在它们之后才生效 |
| `common/religions/00_religion.txt` | 任何改儒教的 mod | 整份覆盖，最后的赢 |
| 中文编码 | 三个中文 mod 互斥 | 只装一个；我们生成的文本按它的编码规则写 |
