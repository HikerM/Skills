# Hiker 技能与插件

收录 Hiker 自用和维护的 Skill 与插件，提供可读源码、中文使用说明和版本记录。按具体需要安装资源；加入来源列表不代表安装其中所有插件。

## 当前资源

| 资源 | 形式与版本 | 用途 | 调用方式 |
|---|---|---|---|
| [项目架构规范生成器](plugins/generate-project-rules/README.md) | 插件 `1.0.0`；规则源 `v2.2` | 根据项目需求、架构与代码适配中文开发规则，关注链路、职责、输入输出、路由、中间件和权限 | 手动调用 `$generate-project-rules` |
| [数据库性能工程](plugins/database-performance-engineering/README.md) | 插件 `1.0.0` | 按项目阶段、具体接口与真实负载分析查询、索引、事务和等待；未知产品或版本主动核对官方手册 | `$database-performance-engineering`，也允许在相关任务中按需调用 |
| [业务功能与接口工程](plugins/business-contract-engineering/README.md) | 插件 `1.0.0` | 将业务目标落实为调用契约、查询与关系行为、可观察结果和验收；按项目与任务阶段适配 | `$business-contract-engineering`，也允许在相关任务中按需调用 |
| [前端交互与性能工程](plugins/frontend-experience-engineering/README.md) | 插件 `1.0.0` | 围绕用户动作处理界面稳定性、请求、媒体、编辑与性能回归 | `$frontend-experience-engineering`，可在相关任务中按需调用 |

项目架构规范生成器内含一个完整 Skill、39 个规则专题和两个项目模板。数据库性能工程内含一个完整 Skill、通用诊断流程、10 类数据库参考入口及可选离线轨迹分析工具。业务功能与接口工程内含一个完整 Skill 和六份按需参考，支持设计、开发与开发后审阅。插件版本表示分发包演进，来源资料与文档核对范围分别记录。

## 安装

在支持插件命令的 Codex CLI 中执行：

```bash
codex plugin marketplace add HikerM/Skills
codex plugin add generate-project-rules@hiker-skills
```

第一条添加“**Hiker 技能与插件**”来源，第二条安装“**项目架构规范生成器**”。安装后刷新技能列表或在新会话中选择技能，再按需调用。

如需安装“**数据库性能工程**”，添加来源后执行：

```bash
codex plugin add database-performance-engineering@hiker-skills
```

如需安装“**业务功能与接口工程**”：

```bash
codex plugin add business-contract-engineering@hiker-skills
```

安装前端交互与性能工程可在登记来源后执行以下命令。

```bash
codex plugin add frontend-experience-engineering@hiker-skills
```

已经添加过本来源时，可先执行 `codex plugin marketplace upgrade hiker-skills` 刷新目录，再安装所需插件。按需选择资源，无需全部安装。

命令依据 [OpenAI 插件说明](https://developers.openai.com/plugins/build/plugins) 与 [CLI 命令参考](https://learn.chatgpt.com/docs/developer-commands)，核对日期为 2026-11-27。当前 IDE 扩展不提供同等插件安装入口；可按[安装与使用说明](docs/INSTALLATION.md)采用独立 Skill 路径。旧客户端缺少插件命令时也可使用该路径。

## 使用示例

```text
$generate-project-rules 请根据当前项目的需求、架构、实际代码和已有约定，生成中文架构与开发规则并合并有效的 AGENTS.md。重点核对业务链路、职责拆分、输入输出、路由、中间件与权限。本次只处理规则文档。
```

生成器交付项目自身的规则后结束。普通开发按项目文件继续，不需要持续运行生成器。该 Skill 设置了 `allow_implicit_invocation: false`，明确调用时才使用。

数据库性能工程可在项目设计、开发审查、上线验证、排障和增长阶段使用，例如：

```text
$database-performance-engineering 检查当前项目的下单接口。先识别数据库产品与版本，检查查询次数、必要索引、事务边界和等待；按现有规模处理，结果直接在对话中展示。
```

该 Skill 保留 `allow_implicit_invocation: true`，相关任务中可按需使用，也可以明确调用；安装不会自动运行数据库查询或后台巡检。默认输出结论、依据、行动和验证，不自动生成独立报告。手册提供机制，项目证据决定瓶颈，不把多数据库适配理解为给项目引入多库。

业务功能与接口工程可以独立使用，也可以按需配合其他技能。阶段决定分析重点，当前任务决定设计、只读审阅、实施或验收范围。例如：

```text
$business-contract-engineering 审阅当前模块的查询与关联修改。先核对调用方、既有契约和业务样例，判断接口是否足以支持使用，检查分页、统计、关系和完成语义。本次只读审阅，结果在对话中展示。
```

它不预设接口数量、协议、分页方式或数据库，不要求所有技能每次完整运行。性能方案改变业务语义时回到对应决定；普通开发继续读取项目自身规则，不隐式重新调用架构生成器。

前端交互与性能工程按实际平台和用户动作选择专题，附带可选离线 HAR 初筛工具。

```text
$frontend-experience-engineering 切回列表时整个页面闪动。请查清是组件被替换、布局变化还是请求刷新，保留编辑状态并验证撤权后不会暴露旧数据。
```

中文显示名称、简介、默认提示、正文和模板均已设置；技术标识及机器字段保留正确英文拼写。不同客户端可能仍显示内部名称，实际界面以安装目标为准。

## 目录与文档

| 位置 | 作用 |
|---|---|
| [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json) | 仓库插件来源清单；新增插件时追加条目 |
| [plugins/generate-project-rules](plugins/generate-project-rules/README.md) | 项目架构规范生成器的完整源目录 |
| [plugins/database-performance-engineering](plugins/database-performance-engineering/README.md) | 数据库性能工程的完整源目录 |
| [plugins/business-contract-engineering](plugins/business-contract-engineering/README.md) | 业务功能与接口工程的完整源目录 |
| [plugins/frontend-experience-engineering](plugins/frontend-experience-engineering/README.md) | 前端交互与性能工程的完整源目录 |
| [docs/INSTALLATION.md](docs/INSTALLATION.md) | 插件安装、独立 Skill 安装、中文调用及更新 |
| [docs/MAINTENANCE.md](docs/MAINTENANCE.md) | 后续收录 Skill/插件、单一源目录和版本维护约定 |
| [docs/VALIDATION.md](docs/VALIDATION.md) | 当前验证记录、来源及未验证范围 |
| [CHANGELOG.md](CHANGELOG.md) | 资源库与各资源的版本变更记录 |
| [AGENTS.md](AGENTS.md) | 维护本仓库时适用的工作约定 |

当前采用独立插件目录，每个插件自带所需 Skill。未来仅以独立 Skill 交付的资源可放入 `skills/<技能标识>/`；实际收录时再建目录，不重复复制插件中已经存在的同一 Skill。

本仓库提供 GitHub 分发源；没有据此声称已进入 OpenAI 公共插件目录、已安装到使用者电脑，或保证生成规则后的代码百分之百符合要求。
