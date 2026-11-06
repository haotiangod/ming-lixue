# 项目规范

> 给未来的自己看。半年后回来接手，照这份走就不用重新猜。

## 1 目录结构

```
mod/                        # mod 本体，游戏直接读这里（path 指向它）
  descriptor.mod            # 唯一的描述文件；install.sh 用它 + 一行 path 生成启动器读的 .mod
  common/
    event_modifiers/        # 永久修正，一档一个
    scripted_effects/       # 所有状态切换都走这里，不许在决议里直接加修正
    on_actions/             # 只挂原版预留的空槽
    static_modifiers/       # 覆盖原版同名修正
    religions/              # 暂未创建（宗教重写时才有）
  decisions/                # 玩家可见的按钮
  events/                   # 事件，含隐藏的年度结算
  gfx/interface/            # 图标图集
  localisation/             # 普通层
    replace/                # 覆盖层，优先级最高，用来盖汉化 mod
tools/                      # 可重复执行的脚本，全部要能重跑（含 mirror_ref.py）
docs/                       # 规格与史料
  decisions/                # 决策记录，一条一个文件（D-0001 起）
ref/                        # 参考资料：原版索引与摘录、其他 mod 笔记、史料书目
_local/                     # 本地镜像，不进 git（tools/mirror_ref.py 生成）
experiments/                # 试过但没采用的路，先看 log.md
```

## 2 命名

| 类别 | 规则 | 例子 |
|---|---|---|
| 文件 | `zz_lixue_<主题>.txt` | `zz_lixue_guoshi.txt` |
| 变量 | `lixue_<名>` | `lixue_yongxia` |
| 国家 flag | `lixue_<域>_<档>` | `lixue_guoshi_m1` |
| 永久修正 | `lixue_<层>_<档>` | `lixue_guoshi_p2`、`lixue_b3` |
| 本地化键 | 与修正/决议同名 + `_title` / `_desc` | `lixue_move_hard_title` |
| 事件 | `lixue.<序号>` | `lixue.1` |
| 脚本效果 | `lixue_<动作>` | `lixue_set_guoshi_m1` |

**前缀统一 `lixue_`**，不许出现 `ming_`、`neo_`、`conf_` 之类的变体。

文件名一律 `zz_` 开头：Paradox 按文件名字典序合并，`zz_` 保证我们排在其他 mod 之后。

## 3 编码（最容易翻车的地方）

### 本地化文件

- 必须 **UTF-8 带 BOM**，否则整份失效。
- 中文**不是 UTF-8**。汉化 mod 用自制位图字体，文本是「`0x10` + Unicode 低字节 + 高字节」三字节编码。写中文必须按这个规则生成，不能用编辑器直接打字。
- 生成方式见 `tools/` 里的脚本，或用下面的函数：

```python
def enc(text):
    out = bytearray()
    for ch in text:
        cp = ord(ch)
        if cp < 0x80:
            out.append(cp)
        else:
            out += bytes((0x10, cp & 0xFF, (cp >> 8) & 0xFF))
    return bytes(out)
```

### 覆盖层

普通 `localisation/` 盖不住汉化 mod 的键。要覆盖别人的文本，必须放 `localisation/replace/`，文件名继续 `zzzz_` 开头。

## 4 脚本规范

1. **状态切换只走 scripted_effects**。决议、事件里不许直接 `add_country_modifier`，否则互斥修正会残留。
2. **on_actions 只用原版预留空槽**（`on_yearly_pulse_2` 到 `_5`），不覆盖 `on_yearly_pulse`（原版在那里挂了 `flavor_mos.3`）。
3. **尽量不覆盖原版文件**。必须覆盖时（如 `00_religion.txt`），在 `docs/eu4-interfaces.md` 记一行：覆盖了哪个、为什么、原版多少行。
4. 变量一律 `clamp_variable` 限制在范围内。
5. 事件一律 `fire_only_once = yes`，除非明确是周期性事件。
6. 新的年度结算挂到已有的 `on_yearly_pulse_2` 链上，不新开槽。
7. **必须整份覆盖的原版文件，一律用生成脚本维护，不手改。** 目前两类：
   - `missions/*`：同 slot 上不能有两套任务，只能整份替换
   - `common/religions/*`：EU4 没有「只改一个宗教」的机制

   脚本从游戏目录读原版、只替换我们要替换的部分、其余原样写出。原版更新后重跑一次即可。
   每条覆盖都要登记进 `docs/overrides.md`，写清原版行数、生成脚本、改了什么。
   **判断标准：`git diff` 原版与生成文件，差异应该只有我们想改的那几行。** 差异超出预期就说明脚本有 bug。


## 5 测试流程（每次改完走一遍）

```bash
python tools/lint.py      # 静态检查：花括号、BOM、重复键、缺 title/desc
bash tools/install.sh     # 挂到游戏 mod 目录（只写 .mod，不动游戏目录）
```

然后进游戏，按下面清单验：

| 看哪里 | 验什么 |
|---|---|
| 决议列表 | 新增决议是否可见、标题是否被截断（超过 30 字符就会截） |
| 宗教面板 | 图标与名称是否正确 |
| 国家修正列表 | 互斥修正是否只存在一份 |
| `Documents/Paradox Interactive/Europa Universalis IV/logs/error.log` | 有没有新的报错 |

**静态检查通过 ≠ 能跑。** 每轮都必须在游戏里看一眼。

## 6 提交

- 前缀：`feat:` 新功能 / `fix:` 修 bug / `docs:` 文档 / `chore:` 杂务
- 说明里写三件事：改了什么、为什么改、怎么验证的
- **没在游戏里跑过的，必须在 commit message 或文档里说明「未实跑」**
- 推送需要 `GIT_SSL_BACKEND=openssl GIT_SSL_NO_VERIFY=1`（本机 schannel 报吊销检查失败）

## 7 文档分工

| 文档 | 管什么 | 什么时候改 |
|---|---|---|
| `AUTHORITY.md` | 用户原话台账，唯一依据源 | 用户说出新的设计决定时 |
| `PROGRESS.md` | 当前进展、卡点、下一步 | **每轮结束都改** |
| `BACKLOG.md` | 后期内容与史料底稿 | 查到新史料时 |
| `PRINCIPLES.md` | 总纲：四性、时间窗、引擎限制 | 用户给新原则时 |
| `decisions/` | 决策记录（一条一个文件） | 每定一件事写一条 |
| `../ref/` | 参考资料索引与摘录 | 新增一条引用时 |
| `../CONTRIBUTING.md` | 协作、交接、AI 规则 | 流程有变时 |
| `INDEX.md` | 文档地图、现状快照、第一步 | 有模块变「已跑通」或第一步推进时改 |
| `product.md` | 产品定义：野心、边界、判据、设计三原则 | 方向有变时改 |
| `roadmap.md` | 待办、优先级、模块状态 | 每完成一个模块就改 |
| `blueprint.md` | 总纲：重做标准、四层机制、终局、1444 约束 | 设计有变时改 |
| `spec-*.md` | 各系统的细节规格 | 对应系统开工前后改 |
| `history.md` | 史料依据 | 每引入一条史实就加 |
| `eu4-numbers.md` | 原版数值与公式 | 用到新数值时加 |
| `eu4-interfaces.md` | 接口清单与覆盖记录 | 覆盖原版文件时加 |
| `pitfalls.md` | 踩过的坑 | 每踩一次就写 |
| `experiments/log.md` | 试过但没采用的路 | 每放弃一条路就记 |

**代码改了，对应 spec 必须同步。** 文档落后于代码等于没写。

## 8 禁止

1. 不改游戏安装目录的任何文件（mod 一律走 `Documents/.../mod/`）。
2. 不改其他 mod 的文件。
3. 不删除别人的文档，废弃就标注。
4. 不在没有规格的情况下直接写代码——先写 spec 再动手。
5. 不把「猜测」写成「结论」。没核实的一律标「未验证」。
