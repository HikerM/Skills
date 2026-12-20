# 安装与使用

2026-12-20 补充前端交互与性能工程的安装入口。既有客户端支持与命令验证沿用各自记录日期。

| 中文名称 | 插件标识与版本 | 调用策略 |
|---|---|---|
| 项目架构规范生成器 | `generate-project-rules` 1.0.0；规则源 v2.2 | 仅明确调用；生成项目规则文档 |
| 数据库性能工程 | `database-performance-engineering` 1.0.0 | 允许相关任务按需调用，也支持明确调用；默认对话展示 |
| 业务功能与接口工程 | `business-contract-engineering` 1.0.0 | 允许相关任务按需调用，也支持明确调用；按当前任务设计、审阅、实施或验收 |
| 前端交互与性能工程 | `frontend-experience-engineering` 1.0.0 | 可明确调用或按任务使用，离线分析可选 |

## 1. 选择安装方式

| 使用方式 | 适合情况 |
|---|---|
| 安装完整插件 | 使用支持插件的 Codex CLI 或桌面端，后续希望从本仓库管理更多插件 |
| 安装内含的独立 Skill | 使用支持本地 Skill 的 IDE 或其他客户端，或当前客户端没有插件命令 |

两种方式使用同一份 Skill 源码。为避免同名条目重复，通常选一种；迁移方式前先保留已有定制并核对原安装位置。

## 2. 从 GitHub 安装插件

在实际运行 Codex 的环境中执行：

```bash
codex plugin marketplace add HikerM/Skills
codex plugin add generate-project-rules@hiker-skills
```

第一步登记仓库来源，第二步安装该插件。也可在支持的插件界面选择“Hiker 技能与插件”来源，再安装“项目架构规范生成器”。来源清单将该插件标为 AVAILABLE，不要求把未来所有资源一并安装。

安装“数据库性能工程”时，登记同一来源后执行：

```bash
codex plugin add database-performance-engineering@hiker-skills
```

安装“业务功能与接口工程”时：

```bash
codex plugin add business-contract-engineering@hiker-skills
```

前端交互与性能工程沿用同一来源，离线 HAR 工具仅在主动运行时使用 Python 3 标准库。

```bash
codex plugin add frontend-experience-engineering@hiker-skills
```

如果之前已经登记来源，先按第 7 节刷新目录。各插件独立安装，按当前需要选择。

各插件均没有 MCP 连接、账号认证或安装钩子。来源清单的 authentication 元数据不会为它们新增登录流程。数据库性能工程的离线轨迹分析脚本是可选工具，仅运行该脚本时需要 Python 3 标准库环境，不要求安装数据库驱动或额外服务。

安装后检查插件和技能是否可见，刷新选择界面或在新会话中调用。Windows 原生与 WSL 是不同执行环境，应在实际使用 Codex 的环境操作；不要将另一个环境中的安装当成本环境已完成。

如果本机不识别相关命令，先查看 codex plugin --help 并核对当前客户端版本，或采用下方独立 Skill 方式。不以更改审批、沙箱或全局用户规则解决安装问题。

## 3. 让 Codex 代为安装插件

项目架构规范生成器：

```text
请从 https://github.com/HikerM/Skills 安装“项目架构规范生成器”插件。
先核对你当前客户端和运行环境，按仓库 docs/INSTALLATION.md 处理。
保留中文显示、中文提示，以及 Skill 的仅显式调用设置。
如有同名资源，先比较并保留已有定制，不静默覆盖。
本次只安装，不调用生成器，不修改业务项目规则或源码。
完成后用中文报告实际安装结果；没有观察到界面时，不声称界面验证通过。
```

数据库性能工程：

```text
请从 https://github.com/HikerM/Skills 安装“数据库性能工程”。
先读取仓库 docs/INSTALLATION.md，核对当前 Codex 版本与实际运行环境。
支持插件安装时，安装 database-performance-engineering@hiker-skills；
否则从 plugins/database-performance-engineering/skills/database-performance-engineering
取得完整 Skill，安装到当前环境的用户级技能目录。
保留中文显示名“数据库性能工程”和 allow_implicit_invocation: true。
只选一种安装方式；若已存在同名技能，先比较并保留本地定制。
安装后核对文件完整性、技能发现结果和中文展示元数据；
用一次只读调用确认基本行为，不连接数据库、不修改业务项目。
用中文说明实际完成情况，不把文件复制成功当作界面已经验证。
```

业务功能与接口工程：

```text
请从 https://github.com/HikerM/Skills 安装“业务功能与接口工程”。
先读取 docs/INSTALLATION.md，核对当前 Codex 版本和实际运行环境。
支持插件安装时，安装 business-contract-engineering@hiker-skills；
否则取得 plugins/business-contract-engineering/skills/business-contract-engineering 的完整内容，
安装到当前环境的用户级技能目录。
保留中文显示名、六份 references、agents/openai.yaml 和 allow_implicit_invocation: true。
只选择一种安装方式；已有同名技能时先比较并保留本地定制。
安装后核对文件完整性和发现结果，用一个只读设计任务检查基本行为；
本次不修改业务项目、不运行真实业务写入，也不自动安装或调用其他技能。
用中文报告实际安装与验证情况，未观察到界面时不宣称界面已验证。
```

前端交互与性能工程可这样请求安装。

```text
请从 HikerM/Skills 安装前端交互与性能工程，按客户端支持选择插件或完整技能目录。保留中文显示和按需调用，不读取我的浏览器数据。
```

## 4. 独立安装 Skill

从仓库选择所需的完整目录：

| 技能 | 仓库内源目录 |
|---|---|
| 项目架构规范生成器 | `plugins/generate-project-rules/skills/generate-project-rules/` |
| 数据库性能工程 | `plugins/database-performance-engineering/skills/database-performance-engineering/` |
| 业务功能与接口工程 | `plugins/business-contract-engineering/skills/business-contract-engineering/` |
| 前端交互与性能工程 | `plugins/frontend-experience-engineering/skills/frontend-experience-engineering/` |

复制完整目录，而非只复制 SKILL.md；保留 agents、references、assets 及实际存在的 scripts。以数据库性能工程为例，当前官方用户级位置为运行用户的 `~/.agents/skills/database-performance-engineering/`；Windows 原生通常对应 `%USERPROFILE%\.agents\skills\database-performance-engineering\`，由实际客户端确认主目录。WSL 安装在实际运行 Codex 的 Linux 用户环境。仅供一个项目使用时，可放到该项目的 `.agents/skills/database-performance-engineering/`。

新安装默认使用当前官方目录。旧客户端若使用其他发现路径，先核对其实际版本与发现结果，不同时向多个目录复制同名技能。

可直接交给本地 Codex：

```text
请从 HikerM/Skills 仓库读取 plugins/generate-project-rules/skills/generate-project-rules 的完整内容，安装为当前运行环境的用户级 Skill。保留中文展示元数据和 policy.allow_implicit_invocation: false。本次仅安装，完成后核对发现结果并用中文说明。
```

独立 Skill 的安装不等于安装插件来源清单。以后更新时，仍使用同一源目录，不另外复制维护一份仓库源码。

## 5. 手动调用

在支持的技能选择界面选择“项目架构规范生成器”，或在 Codex CLI/IDE 中显式使用：

```text
$generate-project-rules 请根据当前项目的需求、架构、实际代码和已有约定，生成中文架构与开发规则，并合并有效的 AGENTS.md。重点处理业务链路、职责、输入输出、路由、中间件和权限。本次只处理规则文档。
```

半成品项目可补充“区分当前事实、目标、差距与未验证事项”；只读审阅时明确说“只读审阅，不写文件”。

数据库性能工程示例：

```text
$database-performance-engineering 根据当前项目需求与下单接口分析数据库性能。先识别产品、版本和兼容模式，检查查询次数、访问路径、事务与锁等待；陌生机制主动查对应官方手册。默认直接在对话中显示结论和验证，不额外生成报告。
```

业务功能与接口工程示例：

```text
$business-contract-engineering 根据当前项目需求与已有实现，检查这个功能的调用方式、查询条件、分页统计、关联变化和完成语义。按本次任务范围推进，区分设计、实现、实际验证与未验证，直接在对话中给出结果。
```

可补充“只设计方案”“只读审阅”或“检查并修复当前功能”明确本次目标；这些模式不由项目阶段自动决定。已有上下文和授权足够时直接继续。

技能的 display_name、描述、默认提示和正文均为中文；数据库性能工程的插件展示名及 Skill 展示名均为“数据库性能工程”。内部标识、`$database-performance-engineering`、SKILL.md 等机器识别名称保持原拼写；部分客户端或诊断信息仍可能显示它们。中文配置已提供，但具体界面显示需在目标客户端观察确认。

前端交互与性能工程示例

```text
$frontend-experience-engineering 只读审阅本次聊天改动，核对连接续期时是否失焦，插入历史时能否保持阅读位置。
```

## 6. 生成之后

生成器至少形成有效项目指令入口与项目规则正文，可复用已有文档。日常开发根据项目自身文件继续，不依赖原插件安装路径或持续调用生成器。

本次只生成文档的范围不应变成项目以后禁止修改业务代码的永久规定。安装或更新插件也不会自动修订业务项目已保存的规则；需要重新适配时再明确调用。

数据库性能工程按任务持续可用：设计阶段给方案取舍，开发阶段给代码或 SQL 审查与必要修改，排障阶段给证据、因果判断和验证。它不在安装时生成规则文档、自动连接数据库或启动后台任务。陌生产品/版本需要核对官方手册时，由当前 Codex 使用可用浏览能力；离线环境可使用已有资料，并明确尚未核实的部分。

业务功能与接口工程在架构、开发及开发后均可接入。它依据当前项目形成明确的功能约定，默认复用已有资料；不在安装时生成业务文档、连接数据库或启动后台任务。它与其他技能可独立使用，项目所需规则和契约应保存在项目可取得的位置，不依赖个人技能安装目录。

## 7. 更新来源

```bash
codex plugin marketplace upgrade hiker-skills
```

刷新来源后核对插件实际版本，并按当前客户端的更新入口处理。来源刷新、插件更新、当前会话读取新内容是不同步骤；不要只凭命令成功认定全部已更新。独立安装的 Skill 需单独比较其安装副本，保留本地定制。

## 8. 依据与支持边界

- [插件打包与来源清单](https://developers.openai.com/plugins/build/plugins)
- [CLI 插件命令](https://learn.chatgpt.com/docs/developer-commands)
- [插件客户端支持](https://learn.chatgpt.com/docs/plugins)
- [Skill 发现目录与调用策略](https://learn.chatgpt.com/docs/build-skills)

2026-11-27 的官方说明未将 IDE 扩展列为插件安装表面，因此 IDE 使用独立 Skill 路径。仓库已核对配置、内容与命令帮助，尚未在使用者电脑上确认下载、安装、中文界面或触发行为；具体检查见[验证记录](VALIDATION.md)。
