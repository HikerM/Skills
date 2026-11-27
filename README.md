# Hiker 技能与插件

收录 Hiker 自用和维护的 Skill 与插件，提供可读源码、中文使用说明和版本记录。按具体需要安装资源；加入来源列表不代表安装其中所有插件。

## 当前资源

| 资源 | 形式与版本 | 用途 | 调用方式 |
|---|---|---|---|
| [项目架构规范生成器](plugins/generate-project-rules/README.md) | 插件 `1.0.0`；规则源 `v2.2` | 根据项目需求、架构与代码适配中文开发规则，关注链路、职责、输入输出、路由、中间件和权限 | 手动调用 `$generate-project-rules` |

该插件内含一个完整 Skill、39 个规则专题和两个项目模板。插件版本表示分发包演进，规则源版本表示工程条款依据，两者分别记录。

## 安装

在支持插件命令的 Codex CLI 中执行：

```bash
codex plugin marketplace add HikerM/Skills
codex plugin add generate-project-rules@hiker-skills
```

第一条添加“**Hiker 技能与插件**”来源，第二条安装“**项目架构规范生成器**”。安装后刷新技能列表或在新会话中选择技能，再按需调用。

命令依据 [OpenAI 插件说明](https://developers.openai.com/plugins/build/plugins) 与 [CLI 命令参考](https://learn.chatgpt.com/docs/developer-commands)，核对日期为 2026-11-27。当前 IDE 扩展不提供同等插件安装入口；可按[安装与使用说明](docs/INSTALLATION.md)采用独立 Skill 路径。旧客户端缺少插件命令时也可使用该路径。

## 使用示例

```text
$generate-project-rules 请根据当前项目的需求、架构、实际代码和已有约定，生成中文架构与开发规则并合并有效的 AGENTS.md。重点核对业务链路、职责拆分、输入输出、路由、中间件与权限。本次只处理规则文档。
```

生成器交付项目自身的规则后结束。普通开发按项目文件继续，不需要持续运行生成器。该 Skill 设置了 `allow_implicit_invocation: false`，明确调用时才使用。

中文显示名称、简介、默认提示、正文和模板均已设置；技术标识及机器字段保留正确英文拼写。不同客户端可能仍显示内部名称，实际界面以安装目标为准。

## 目录与文档

| 位置 | 作用 |
|---|---|
| [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json) | 仓库插件来源清单；新增插件时追加条目 |
| [plugins/generate-project-rules](plugins/generate-project-rules/README.md) | 当前插件的完整源目录 |
| [docs/INSTALLATION.md](docs/INSTALLATION.md) | 插件安装、独立 Skill 安装、中文调用及更新 |
| [docs/MAINTENANCE.md](docs/MAINTENANCE.md) | 后续收录 Skill/插件、单一源目录和版本维护约定 |
| [docs/VALIDATION.md](docs/VALIDATION.md) | 当前验证记录、来源及未验证范围 |
| [CHANGELOG.md](CHANGELOG.md) | 资源库与各资源的版本变更记录 |
| [AGENTS.md](AGENTS.md) | 维护本仓库时适用的工作约定 |

当前采用独立插件目录，每个插件自带所需 Skill。未来仅以独立 Skill 交付的资源可放入 `skills/<技能标识>/`；实际收录时再建目录，不重复复制插件中已经存在的同一 Skill。

本仓库提供 GitHub 分发源；没有据此声称已进入 OpenAI 公共插件目录、已安装到使用者电脑，或保证生成规则后的代码百分之百符合要求。
