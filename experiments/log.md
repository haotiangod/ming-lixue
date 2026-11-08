# 尝试登记表

| # | 日期 | 想做什么 | 结论 | 影响设计？ | 详见 |
|---|---|---|---|---|---|
| 1 | 11-05 | 把理学挂到 isolationism（幕府隔离主义）上做拉条 | **否**。隔离等级的数值是全局共享的，日本会一起吃理学修正，档位名也共享 | 是 → 改用自建 flag+修正 | `docs/AI-ERRORS.md` #5 |
| 2 | 11-05 | 用 government_mechanics（−100..100 条）做华夷轴 | **否**。条只能挂在政体改革上，且面板在政体页，不在宗教页 | 是 → 轴改离散五档 | `docs/archive/design.md` §1.1 备注 |
| 3 | 11-05 | 砍掉 `uses_harmony`，换成别的宗教机制 | **否**。文化转化的前置是「省份宗教=国教或已和谐」，砍了和谐后归一路线无法同化任何省份 | 是 → 保留 harmony 但降级 | `docs/AI-ERRORS.md` #4 |
| 4 | 11-05 | 用 `check_variable`（无 `has_variable`）做「变量是否已初始化」判断 | **暂用**。`check_variable` 只测 ≥，对未初始化变量的行为不明确；目前靠 `NOT = { check_variable = 0 }` 兜住（B 轴被 clamp 在 0–100，不会为负）。若以后 B 允许负值，必须换成 `has_variable` | 否（已知隐患） | `mod/events/zz_lixue_yearly.txt` |
| 5 | 11-05 | 学说用 church aspects（新教信条）实现 | **未采用**。wiki 明确：自定义宗教用 church power 必须给 `countryreligionview.gui` 加专属窗口，否则点按钮即崩 | 是 → 学说改用决议+永久修正 | `ref/notes/eu4-interfaces.md` §3 |
| 6 | 11-05 | `install.sh` 直接用 `pwd` 拼 `.mod` 的 `path` | **踩了**。Git Bash 的 `pwd` 给 `/c/Users/...`，启动器是 Windows 程序只认 `C:/Users/...`。写成 MSYS 路径时 mod **不会报错，只是静默不出现**。已改 `cygpath -m` 转换 | 是 → 部署脚本重写 | `tools/install.sh` |

## 待验证（还没试，登记在这免得忘）

| # | 想验证什么 | 风险 |
|---|---|---|
| A | `custom_button` 挂进 `countryreligionview.gui` 是否可行（决定能否把国是条塞进宗教面板） | 高，网上无先例 |
| B | 自定义 religion 的 `<religion>_specific_window` 是按 religion id 还是按机制匹配 | 中 |
| C | `missionaries = -1` 在 country modifier 里是否真的隐藏传教按钮 | 低（原版 subject_type_upgrades 有先例） |

## 第 7 条（11-06）清空原版中国任务树

| 项 | 内容 |
|---|---|
| 做法 | 整份复制 `Chinese_Missions.txt` / `DOM_Chinese_Missions.txt`，只给 `ming_missions_*` 的 potential 加 `NOT = { tag = MNG }` |
| 结果 | **待验证**。静态检查 0 错，diff 只有 15 行新增（DOM）/ 2 行（无 DLC）。尚未进游戏看任务面板 |
| 踩坑 | 无。生成脚本 `tools/make_missions_blank.py` 一次通过 |
| 顺带 | lint 原先把原版任务树引用的修正报成「未定义」，刷了 90 条假警告。已让 lint 读游戏目录的 `event_modifiers` 和 `static_modifiers` 作为白名单 |

## 第 8 条（11-06）宗教文件整份覆盖

| 项 | 内容 |
|---|---|
| 做法 | `tools/make_religion.py` 从原版读 2600 行，只替换 `confucianism` 块（1553–1566） |
| 当前改动 | 只加一条 `tolerance_own = 1`，纯技术验证，数值是占位 |
| 结果 | **待验证**。diff 只有 1 行新增 |
| 为什么不能只改一个宗教 | EU4 的 `common/religions/` 是文件级替换，没有字段级合并 |
