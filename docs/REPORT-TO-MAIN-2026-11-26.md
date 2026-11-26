# 交给主程序：2026-11-26 东北线发现的不符现状项

> 本文只列「查到的事实 + 建议谁改」，不自行改共享文件、不改 main 工作树、不改 git 索引。
> 出处一律为本轮实跑命令，落在 `docs/TRACE/2026-11-26.md`。

## 1. 仓库根目录已从 WorkBuddy 转到桌面，多处现行文档/skill 仍写旧路径

**事实**：仓库实际在 `C:/Users/MI/Desktop/eu4mod本地/ming-lixue`（`.git` 在此，7 个 worktree 的 gitdir 都指这里）；
游戏 `.mod` 也指向这里的 `mod`：`path="C:/Users/MI/Desktop/eu4mod本地/ming-lixue/mod"`。
旧路径 `C:/Users/MI/WorkBuddy/2026-11-11-14-09-51/ming-lixue` **已不存在**。

**不符处**：
- `C:/Users/MI/.workbuddy/skills/ming-lixue/SKILL.md:12` 仍写「绝对路径：`C:\Users\MI\WorkBuddy\2026-11-11-14-09-51\ming-lixue`」，
  `:16` 仍写「游戏实际加载的 `.mod` 指向的就是上面那个路径」——这两句现在都是错的。
- 仓库内现行文档（非历史留痕）4 份共 7 处引用旧路径：
  - `docs/AI-PROMPTS.md:21`（`cd` 命令）、`:147`（分支说明）
  - `docs/M1-CONTRACT.md:85`、`:86`
  - `docs/PARALLEL-WORK.md:399`（`cd` 命令）
  - `docs/diagnosis-2026-11-14.md:12`、`:164`（此处自称「旧目录」，可能是有意保留，请主程序确认后再定）
- `docs/TRACE/` 下 4 份历史留痕（11-16/11-20/11-21/11-23）也有旧路径。**建议不动**——留痕是历史事实，改了反而失真。

**复跑命令**：
```bash
ls -ld "C:/Users/MI/WorkBuddy/2026-11-11-14-09-51/ming-lixue" 2>&1
grep -i '^path' "C:/Users/MI/Documents/Paradox Interactive/Europa Universalis IV/mod/ming_lixue.mod"
grep -rn "WorkBuddy/2026-11-11-14-09-51/ming-lixue" docs/AI-PROMPTS.md docs/M1-CONTRACT.md docs/PARALLEL-WORK.md docs/diagnosis-2026-11-14.md
```

**建议**：主程序统一改 skill 的 `:12`/`:16` 和仓库内 4 份现行文档的路径；`diagnosis-2026-11-14.md` 先确认是否为有意保留的历史对照。

## 2. `.gitignore` 漏登记 8 个 `mod/` 产物，导致 `check_scope.py` 常驻拒绝

**事实**：`ml-e` 工作树里 8 个未跟踪文件，时间戳均为 2026-11-24，不是本轮改动：
```
mod/common/government_reforms/zz_lixue_dusi.txt
mod/common/opinion_modifiers/zz_lixue_oir.txt
mod/decisions/zz_lixue_yuan_decision.txt
mod/events/forge_branch_1_choices.txt  … forge_branch_5_choices.txt（5 个）
```
它们都在 `data/modules.json`（:54/:82/:84/:88–92）登记为构建产物，但 `.gitignore` 里**没有**对应行
（对照：正常的产物如 `mod/missions/zz_lixue_missions_forge.txt` 在 `:96` 已登记）。
`git ls-files --others --exclude-standard` 因此把它们算进 diff，`check_scope.py` 判「未授权 / 留痕未覆盖」，闸门整体拒绝通过。

**复跑命令**：
```bash
cd "C:/Users/MI/Desktop/eu4mod本地/ml-e"
git ls-files --others --exclude-standard
grep -Fqx "mod/common/government_reforms/zz_lixue_dusi.txt" .gitignore && echo 已登记 || echo 未在 .gitignore
python tools/check_scope.py --check --allow src/missions/missions/zz_lixue_missions_forge.txt --allow docs/TRACE/2026-11-26.md
```

**建议**：主程序在 `.gitignore`（共享文件，本线未动）补这 8 行；补完 `check_scope.py` 才能恢复可用。
注意其它工作树可能也各有同类漏登记，建议全 worktree 扫一遍。

## 3. 本轮朝日鲜明好感方向修复尚未合并到 main

**事实**：东北线此前已多次合并进 main（最近 `91d8948 merge(northeast)`），所以「东北线改动合并到 main」这条整体成立。
但本轮修复只在 `ml-e`：`ml-e` HEAD `dcb5e1b` 是 main HEAD `6901e6f` 的祖先，main 上多出若干提交；
main 的 `src/missions/missions/zz_lixue_missions_forge.txt:2583/2616` 仍是旧写法 `has_opinion = { who = KOR value = 200 }`。
`ml-oir` 工作树也有一份同款旧写法。

**复跑命令**：
```bash
git -C "C:/Users/MI/Desktop/eu4mod本地/ming-lixue" show HEAD:src/missions/missions/zz_lixue_missions_forge.txt | grep -n "has_opinion = { who = KOR value = 200 }"
git -C "C:/Users/MI/Desktop/eu4mod本地/ml-e" rev-parse --short HEAD
git -C "C:/Users/MI/Desktop/eu4mod本地/ming-lixue" rev-parse --short HEAD
```

**建议**：主程序收口时把 `ml-e` 本轮这两行（`:2230`/`:2263`，写法 `KOR = { has_opinion = { who = ROOT value = 200 } }`）
合并到 main 与 `ml-oir`；否则游戏加载的 main 产物里方向仍是反的。本线未改 main、未提交、未推送。

## 4. 一条待确认（不是结论）

`docs/diagnosis-2026-11-14.md:12` 把旧 WorkBuddy 路径称为「旧目录」，看起来是有意保留的历史对照；
本轮未能确定它是否应随第 1 项一起改。请主程序判断，我不改。
