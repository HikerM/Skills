# 安装与使用

核对日期：2026-11-27。当前插件：项目架构规范生成器，插件版本 1.0.0，规则源 v2.2。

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

本插件只含技能和文档，没有 MCP 连接、账号认证、安装钩子或业务运行依赖。来源清单的 authentication 元数据不会为本插件新增登录流程。

安装后检查插件和技能是否可见，刷新选择界面或在新会话中调用。Windows 原生与 WSL 是不同执行环境，应在实际使用 Codex 的环境操作；不要将另一个环境中的安装当成本环境已完成。

如果本机不识别相关命令，先查看 codex plugin --help 并核对当前客户端版本，或采用下方独立 Skill 方式。不以更改审批、沙箱或全局用户规则解决安装问题。

## 3. 让 Codex 代为安装插件

```text
请从 https://github.com/HikerM/Skills 安装“项目架构规范生成器”插件。
先核对你当前客户端和运行环境，按仓库 docs/INSTALLATION.md 处理。
保留中文显示、中文提示，以及 Skill 的仅显式调用设置。
如有同名资源，先比较并保留已有定制，不静默覆盖。
本次只安装，不调用生成器，不修改业务项目规则或源码。
完成后用中文报告实际安装结果；没有观察到界面时，不声称界面验证通过。
```

## 4. 独立安装 Skill

从仓库取得以下完整目录：

```text
plugins/generate-project-rules/skills/generate-project-rules/
```

复制完整目录，而非只复制 SKILL.md。当前官方用户级位置为运行用户的 `~/.agents/skills/generate-project-rules/`；Windows 原生通常对应 `%USERPROFILE%\.agents\skills\generate-project-rules\`，由实际客户端确认主目录。仅供一个项目使用时，可放到该项目的 `.agents/skills/generate-project-rules/`。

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

技能的 display_name、描述、默认提示、正文和模板均为中文。内部标识 generate-project-rules 以及 SKILL.md、AGENTS.md 等机器识别名称保持原拼写；部分客户端或诊断信息可能仍显示它们。

## 6. 生成之后

生成器至少形成有效项目指令入口与项目规则正文，可复用已有文档。日常开发根据项目自身文件继续，不依赖原插件安装路径或持续调用生成器。

本次只生成文档的范围不应变成项目以后禁止修改业务代码的永久规定。安装或更新插件也不会自动修订业务项目已保存的规则；需要重新适配时再明确调用。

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
