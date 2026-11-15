# 交付前审阅清单（独立审阅用）

> 用途：**push 前** 与 **worktree 合并前**，由**与开发者不同的会话**做只读审阅。
> 开发者自查挡不住判断偏向（把「一种实现不行」推成「做不到」、把「数据层正确」推成「界面层正确」），
> 这类错误两次都发生过（`AI-ERRORS.md` P32、P34），所以需要独立视角。
>
> 审阅者**不写代码、不改文件**，只产出结论。判定权仍归用户。

---

## 一、五步流程

1. **加载规则**（不许跳过）：`~/.workbuddy/AGENTS.md`、`scope-guard/SKILL.md`、
   项目 `AGENTS.md`、`docs/AUTHORITY.md`、`docs/PROGRESS.md`。报三份规则的
   `行数/字节/sha256 前 8 位`，未报指纹视为没读。
2. **跑机械检查**（在仓库根目录，结果原样贴进审阅单）：
   ```bash
   python tools/build_module.py --all
   python tools/build_loc.py --check
   python tools/lint.py
   python tools/build_module.py --check
   python tools/check_canon.py
   python tools/check_scope.py --check --allow <本轮点名的每个文件>
   python tools/check_iface.py --base origin/main --worktree
   ```
3. **读 diff**：`git diff`（未暂存）+ `git diff --cached`（已暂存）+ `git log origin/main..HEAD`
   （看会不会连带推上去别人的提交）。**逐 hunk 读，不抽样。**
4. **按第二节九项出结论**，每条必须带 `文件:行` 证据。
5. **写审阅单**（第三节模板），交用户。只报 FAIL 与有疑问项，PASS 也要列（一行即可）。

---

## 二、九项清单

| # | 检查项 | 判据 | 不通过的样子 |
|---|---|---|---|
| A1 | **范围** | diff 里的每个文件都在用户本轮点名清单里；`check_scope` 全 `[OK]` | 出现「顺手」改动；点名 3 个文件却动了 5 个 |
| A2 | **断言** | 每条「已达成 / 是 bug / 引擎不支持 / 原版就是」都有**三次独立核查 + 意图溯源**痕迹（`AUTHORITY.md` 原话 / 文件头注释 / 引入 commit / `DECISIONS.md`） | 拿单条证据写成陈述句；把「数据层正确」推成「界面层正确」；把「一种实现不行」推成「功能做不到」 |
| A3 | **台账** | `PROGRESS`（现状）/ `DECISIONS`（决定）/ `AUTHORITY`（用户原话）/ `ENGINE-FACTS`（引擎事实）/ `AI-ERRORS`（错）至少动一个，且内容与代码一致 | 代码改了、`PROGRESS` 还是旧数字；用户说过的话没记 `AUTHORITY` |
| A4 | **不重复** | 同一约束是否被写进第二处（两个文档说同一件事，将来必然漂移） | 给已存在条款再加一条同义规则 |
| A5 | **单一真相** | 同一事实是否只在源文件里写一次（loc 键、镜像组、事件 id、年数常量） | 27 教名同时硬编码在脚本与文档，改动只改一处 |
| A6 | **编码** | 源码 UTF-8；`.yml` 带 BOM；产物是 `eu4_loc` 转义码（**验证必须 `python tools/eu4_loc.py decode`**，直接 grep 会看到乱码，不是文件坏） | 用 grep 判产物中文「乱码」；漏 BOM |
| A7 | **产物一致** | `build_module --check` 全部一致；loc 8 源无过期；`check_canon` 全 PASS | 只跑 `--all` 不跑 `--check`；`mod/` 手改过 |
| A8 | **待办透明** | 「发现但未动」有清单，且没混进本次 diff | 发现的问题被顺手改了（违反 A1），或发现后不报 |
| A9 | **符号边界** | `tools/check_iface.py` 通过（断链 0、双定义 0）；它只覆盖「块定义被删仍被引用」与「同名键两处定义」，变量 / flag / loc 键不在其内（边界写在脚本头注释） | 删了 `lixue_oir_qianjin` 而任务里还在引用（引擎不报错、奖励静默归零）；土木支写了 `lixue_oir_*` 前缀 |

**A9 怎么跑**（把 `<base>` 换成本轮起点 commit；退出码非 0 即 FAIL）：

```bash
python tools/check_iface.py --base <base> --worktree
python tools/check_iface.py --base <base> --worktree --json   # 需要机器可读时
```

脚本判 FAIL 的两件事：① 某名字在基准版本有 `名字 = {` 块定义，本轮被删/改名，全库已无该定义
但仍有引用；② 本轮新增的名字在 `src/` 里有两处以上 `名字 = {` 定义（后加载者静默覆盖）。
**它不判**变量（`which = lixue_x`）、flag（`set_country_flag = lixue_x`）与 loc 键——
那三类要看 diff 本身：改名的同时有没有把每一处引用一起改掉。

---

## 三、审阅单模板

```
审阅单 · <日期> · 提交/工作区 <commit 或 dirty> · 审阅者 <会话标识>

机械检查     build_module --all <变更 N 个> / build_loc --check <8 源> /
             lint <N txt + M yml, X 错 Y 警> / build_module --check <一致> /
             check_canon <PASS N / FAIL M> / check_scope <OK N 项，整体……>

A1 范围      PASS/FAIL —— 证据：<文件:行 或 check_scope 输出行>
A2 断言      PASS/FAIL —— 证据 + 缺哪一路核查
A3 台账      PASS/FAIL —— 哪些文件动了、与代码是否一致
A4 不重复    PASS/FAIL —— 若有重复，指出两处位置
A5 单一真相  PASS/FAIL
A6 编码      PASS/FAIL —— decode 抽验结果
A7 产物一致  PASS/FAIL
A8 待办      PASS/FAIL
A9 符号边界  PASS/FAIL —— check_iface 输出：断链 <N> 处 / 双定义 <M> 处（贴符号与 文件:行）

结论        可提交 / 需修改（列必改项，按严重度排序）
疑问（不判）  <列出需要用户裁决的点，不下结论>
```

**硬规则**：任何一条没有 `文件:行` 证据的结论，**一律按 FAIL 记**。
审阅者不许用「我觉得」「应该没问题」表述。

---

## 四、漏检怎么处理

审阅判 PASS 而用户事后发现真问题 → 记进 `docs/AI-ERRORS.md`，标题注明「审阅漏检」，
并写明**是哪一项没查出来**。**同一项累计 2 次 → 改本清单（加判据），而不是再加一个 AI**。
理由：多一个 AI 只是多一个可能漏的来源，加判据才是提高检出率。

---

## 五、可直接粘贴的 prompt

```
你是独立审阅者，只读，不许改任何文件。

仓库：C:\Users\MI\WorkBuddy\2026-11-11-14-09-51\ming-lixue（或 ml-oir worktree）
待审：<本轮提交/工作区改动；用户本轮点名的文件清单：...>

按 docs/REVIEW-CHECKLIST.md 执行：
1) 先读 ~/.workbuddy/AGENTS.md、~/.workbuddy/skills/scope-guard/SKILL.md、项目 AGENTS.md、
   docs/AUTHORITY.md、docs/PROGRESS.md，报三份规则的行数/字节/sha256 前 8 位。
2) 跑清单第一节第 2 步的七条命令，结果原样贴（含 check_iface 的删/改与新增计数）。
3) 逐 hunk 读 git diff + git diff --cached + git log origin/main..HEAD。
4) 按九项清单逐条给 PASS/FAIL，每条必须带「文件:行」证据；无证据按 FAIL 记。
   A9 以 tools/check_iface.py 的输出为准；它判不了的三类（变量 / flag / loc 键）另看 diff。
5) 输出第三节模板的审阅单，不要写建议以外的代码，不要改文件。

不要替开发者解释动机；发现「同一件事写两处」「拿一条证据下结论」「顺手改了没点名的文件」
直接判 FAIL。
```
