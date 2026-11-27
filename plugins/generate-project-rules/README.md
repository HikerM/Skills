# 项目架构规范生成器

插件版本：**1.0.0**。工程规则源：**v2.2**。内部插件及 Skill 标识：`generate-project-rules`。

## 能做什么

在明确调用时，根据项目需求、已确定架构和实际代码，生成或更新项目自己的中文架构与开发规则。支持新项目和半成品，按真实能力适配单体、多服务、B/S、C/S、在线和离线形态。

重点说明业务归属与可读主流程、输入输出、路由和中间件、身份及资源权限、数据与状态一致性、失败恢复和验证依据。按职责与变化拆分，避免无关代码堆积；简单逻辑允许集中，不规定所有项目统一的层数和行数。

## 产物与边界

至少形成有效项目指令入口与项目规则正文，可以复用已有 AGENTS.md、架构说明、接口契约和项目地图。半成品区分事实、目标、差距及未验证内容。

本技能按已授权范围核对材料和写文档，不顺带重构业务或迁移数据。交付之后，项目正常开发依靠自身规则继续，不需要持续运行生成器。没有配置安装后自动调用、Hook、后台巡检或自动覆盖项目规则。

## 安装与调用

```bash
codex plugin marketplace add HikerM/Skills
codex plugin add generate-project-rules@hiker-skills
```

在支持插件的 Codex 客户端中安装后，刷新选择界面或打开新会话，手动调用：

```text
$generate-project-rules 请依据当前项目的真实材料生成中文架构与开发规则，并合并有效的 AGENTS.md。本次只处理规则文档。
```

仅使用独立 Skill 时，安装本插件内的完整 `skills/generate-project-rules/` 目录。安装方式、运行环境与客户端差异参见[仓库安装说明](https://github.com/HikerM/Skills/blob/main/docs/INSTALLATION.md)。

## 包内导航

| 文件 | 作用 |
|---|---|
| [plugin.json](plugin.json) | 插件身份、版本与中文展示信息 |
| [SKILL.md](skills/generate-project-rules/SKILL.md) | 手动生成工作流程与 39 个专题导航 |
| [agents/openai.yaml](skills/generate-project-rules/agents/openai.yaml) | Skill 中文显示、默认提示及仅显式调用策略 |
| [项目入口模板](skills/generate-project-rules/assets/AGENTS.project.md) | 适配并合并有效项目入口 |
| [项目规则模板](skills/generate-project-rules/assets/PROJECT_RULES.md) | 按实际需求组织项目正文 |

39 个专题共保留 288 条编号规则；生成时选择适用内容，不要求每个项目复制整套规则库。插件内 Skill 与此前交付的中文包保持一致，仓库中只维护这一个源目录。

## 中文与验证

插件展示名称和 Skill 展示名称均为“项目架构规范生成器”，说明及生成文档默认中文。内部英文标识和机器字段保持原拼写；具体客户端可能仍显示这些信息。

本包不需要额外 API 密钥、MCP 服务或数据库连接。文件结构和样例生成检查不代表目标客户端安装已通过，也不保证项目代码百分之百遵守规则。最新说明见[版本记录](https://github.com/HikerM/Skills/blob/main/CHANGELOG.md)与[验证记录](https://github.com/HikerM/Skills/blob/main/docs/VALIDATION.md)。
