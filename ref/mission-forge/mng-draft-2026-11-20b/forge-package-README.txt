EU4 任务工坊编译包

1. 将 eu4_forge_forge_mng_missions.mod 与 eu4_forge_forge_mng_missions 文件夹解压到 Documents/Paradox Interactive/Europa Universalis IV/mod/。在启动器添加此本地 Mod 并启用。
2. 如需覆盖已有 Mod，复制本包 missions 文件到该 Mod 的同名文件位置，并复制 localisation/replace 文件；原 Mod 提供其他事件、修正、脚本效果、DLC 和图标。
3. 中文正文已使用 EU4 Special Escape 专用转码，替换 l_english 英文本地化，YML 带 UTF-8 BOM。不要用普通 UTF-8 中文覆盖。需要匹配游戏版本的双字节补丁和中文字体。
4. 独立隐藏任务通过分拆任务组实现，额外显示条件与原 potential 同时满足。条件变化后由任务奖励、事件或决议执行 swap_non_generic_missions = yes。它不会每天自动刷新。
5. 隐藏任务可能使依赖它的后续任务无法完成，请检查前置链和分支条件。
6. 如使用第 6–10 列，完整 ZIP 默认附带基于 1.37.5 的加宽任务界面（interface/countrymissionsview.gui 和 .gfx）。只安装任务 TXT 不会扩展游戏界面；与其他界面 Mod 共用时应合并这两个文件。十列界面建议至少 1280 像素宽；实际适配需游戏内检查。
7. 本包附可重新编辑的工程 JSON。脚本结构和中文编码已校验，特定游戏效果、原 Mod 依赖及存档行为仍需游戏内测试，建议使用新测试存档。
