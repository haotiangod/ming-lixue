# 宗教模块导览（src/religion）

> 只做索引与指向，不写机制细节。机制细节在代码内注释 + `ref/notes/ENGINE-FACTS.md`。
> 本文件是「模块 README」的范本：以后每个 src 子模块（court / map / …）都照此格式加一个。

## 这个模块做什么

理学重做明朝宗教：三派（理学/心学/经学）、六经「学说」（借印度教主神承载）、
华夷五档、虔诚（自定义变量）、异教融合（虚空合流）、灾难「理在何方」。

## 文件 → 职责

| 文件 | 职责 |
|---|---|
| `common/religions/00_religion.txt` | 三派宗教块定义；`uses_harmony = yes`（勿删，融合依赖它）、`personal_deity = yes` |
| `common/personal_deities/zz_lixue_jing.txt` | 六经「学说」= 印度教主神；设计意图写在本文件头部大段注释 |
| `common/event_modifiers/zz_lixue_guoshi.txt` | 华夷四档（意识形态）永久修正 |
| `common/event_modifiers/zz_lixue_jing.txt` | 五经遵从：六种注本永久修正 |
| `common/event_modifiers/zz_lixue_jing_upgrades.txt` | 六经「学说」升级档（任务奖励层） |
| `common/event_modifiers/zz_lixue_paths.txt` | 「理在何方」四条出路的永久修正 |
| `common/static_modifiers/zzz_lixue_static_modifiers.txt` | 原版和谐度奖励/惩罚**完全不用**（见头部注释） |
| `common/scripted_effects/zz_lixue_effects.txt` | 纯函数内核（数值层）；虔诚/华夷/融合的漂移逻辑 |
| `common/on_actions/zz_lixue_on_actions.txt` | 挂 `on_yearly_pulse_2` 空槽，避开原版 on_yearly_pulse |
| `common/disasters/zz_lixue_disasters.txt` | 灾难「理在何方」 |
| `common/religious_conversions/zz_lixue_conversions.txt` | 心学/经学的传教中心 |
| `events/zz_lixue_yearly.txt` | 年度结算 + 华夷五档 + 融合（lixue.3 → lixue.50~55）+ 理学状态总览 lixue.63 |
| `events/zz_lixue_qiancheng.txt` | 虔诚变量 `lixue_qiancheng` 的月度涨落（按意识形态档位） |
| `decisions/zz_lixue_schools_decisions.txt` | 宗教决议：理学状态 / 重尊经学 / 加强向外探索 / 用夏变夷 / 夷夏归一 / 理学诸端 |
| `interface/countryreligionview.gui` | 宗教面板：已隐去和谐度背景图+数值条，只留融合按钮/列表（见 D-0026） |
| `interface/zz_lixue_religion.gfx` + `gfx/interface/lixue_deities_strip.tga` | 六经「学说」图标条带 |

## 改东西前看哪

- **改数值/机制** → 先读 `common/scripted_effects/zz_lixue_effects.txt` 头部「两层分层」说明。
- **改虔诚/华夷/融合** → `ref/notes/ENGINE-FACTS.md` 里相关引擎事实（尤其 `uses_harmony` 与 `add_harmonized_religion` 的依赖）。
- **改面板显示** → 本目录 `interface/countryreligionview.gui`，注意 muslim 窗口的 `current_piety_*` 是伊斯兰原版，勿动。
- **历史决定** → `docs/DECISIONS.md`（D-0026 是最近一次关于和谐度/虔诚的拍板）。
