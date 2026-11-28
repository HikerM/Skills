# 业务功能与接口工程

插件版本：**1.0.0**。插件与 Skill 内部标识：`business-contract-engineering`。中文展示名称：**业务功能与接口工程**。

## 能做什么

依据当前项目需求、有效规则、调用方、契约和实际实现，把业务目标落实成明确的调用方式、数据与关系行为、可观察结果和验收依据。用于功能设计、查询和接口设计、关联或状态变更、联调、实施修复及功能审阅，尤其关注接口成功但用户目标没有完成的情况。

具体业务政策、技术方案和验证深度由项目确定。技能固定发现问题、比较方案和核对证据的方法，不固定行业、框架、协议、接口数量、分页方式、数据规模或性能阈值。示例只帮助识别歧义，不成为其他项目的默认规则。

## 阶段与任务

| 当前任务 | 主要结果 |
| --- | --- |
| 需求、架构或接口设计 | 当前功能目标、规则与样例、调用契约、数据行为、方案与缺口 |
| 开发或检查修复 | 在已有授权内完成相关修改，并按实际风险验证 |
| 开发中或完成后的只读审阅 | 具体错配、遗漏、影响与证据，给出最小修正方案 |
| 功能验收 | 对照当前目标核对实现和必要运行结果，保留未验证范围 |

项目阶段与任务模式分别判断。设计和只读审阅不以实际改变业务数据为前置条件；实现任务也不会因为使用技能而退化成只写方案。工作深度按业务影响、可逆性、范围和不确定性确定，金额、权限或时间含义的一处修改也可能需要深入核对。

默认在对话中展示结论、决定、实际修改、证据与缺口。复用已有需求、契约、代码和测试；只有用户要求或项目已有要求时才另行生成独立文档。

## 重点方法

- 查询明确结果粒度、匹配和条件组合、同一关联记录与聚合范围、排序分页、计数口径、输出用途和资源边界。有限集合不分页需要有实际边界依据。
- 写入明确缺失、空值、关系增加/解除/替换、删除与恢复、历史解释、并发、合法多次操作、重试和外部副作用。
- 从真实调用方动作决定复用、扩展或新增能力；记录旧调用方、严格消费者及无法取得的依赖，保留必要兼容。
- 对照业务依据建立有区分力的样例；代码、Mock、接口成功和数据库查询结果各自只证明对应范围。
- 区分受理、执行、实际完成、部分完成和结果未知；状态与恢复机制按项目实际能力选择。

## 与另外两套怎样配合

| 能力 | 主责及协作方式 |
| --- | --- |
| 项目架构规范生成器 | 仅明确要求生成/适配规则时使用；日常开发继续依据项目文件 |
| 业务功能与接口工程 | 牵头当前功能目标、调用契约、关系行为与使用结果 |
| 数据库性能工程 | 按具体问题核对模型、约束、访问工作量、事务锁与性能证据 |

三者可独立使用，不要求全部安装或每次完整运行。交接复用现有事实并继承任务范围；性能方案改变结果范围、计数、原子性、完成时机或合法重复行为时，只返回相应业务决定。缺少规则、其他技能或环境时继续能够可靠完成的工作，明确剩余缺口。项目规则和契约保存在项目自身可取得的位置，不依赖个人技能目录。

## 安装与调用

在支持插件命令的 Codex CLI 中执行：

```bash
codex plugin marketplace add HikerM/Skills
codex plugin add business-contract-engineering@hiker-skills
```

已登记来源时，先按[安装说明](https://github.com/HikerM/Skills/blob/main/docs/INSTALLATION.md)刷新来源，再选择本插件。旧客户端或其他支持本地 Skill 的环境，可以独立安装完整目录：

```text
plugins/business-contract-engineering/skills/business-contract-engineering/
```

保留 SKILL.md、agents/openai.yaml 及全部 references。插件和独立安装使用同一份源内容，通常只选择一种。用户级目录、Windows/WSL 环境区别、已有定制保护及目标客户端核对统一见[安装与使用](https://github.com/HikerM/Skills/blob/main/docs/INSTALLATION.md)。

明确调用示例：

```text
$business-contract-engineering 审阅当前模块的查询与关联修改。先核对实际调用方、业务约定和现有实现，检查筛选、分页、统计、关系与完成条件。本次只读审阅，直接在对话中给出问题、依据和修正建议。
```

也可指定“设计该功能”或“检查并修复当前功能”。配置允许相关任务按需选用；是否实际发现、加载和显示中文须在目标客户端核对，配置存在不等于执行已经验证。安装不会自动修改业务项目、连接数据库或启动后台任务。

## 包内入口

| 文件 | 用途 |
| --- | --- |
| [SKILL.md](skills/business-contract-engineering/SKILL.md) | 核心流程、按任务选择验证、中文交付与参考导航 |
| [agents/openai.yaml](skills/business-contract-engineering/agents/openai.yaml) | 中文显示、默认提示和调用策略 |
| [功能发现](skills/business-contract-engineering/references/functional-discovery.md) | 目标、依据冲突、规则与样例 |
| [查询约定](skills/business-contract-engineering/references/query-contracts.md) | 匹配、关联聚合、分页统计、输出及边界 |
| [写入与关系](skills/business-contract-engineering/references/commands-and-relationships.md) | 不变量、关系、状态、并发、重试与副作用 |
| [调用与契约](skills/business-contract-engineering/references/consumer-contracts.md) | 调用方映射、主定义、版本与兼容 |
| [验收与证据](skills/business-contract-engineering/references/acceptance-evidence.md) | 按任务与风险核验，限定结论与停止条件 |
| [适配与协作](skills/business-contract-engineering/references/adaptation-and-collaboration.md) | 陌生环境、缺少能力、后端与数据库交接 |

本包没有额外脚本、MCP 服务、密钥或安装钩子依赖。实际实施使用当前任务可用工具与权限；未知技术按需核对对应官方资料，离线时保留未核实项。

## 来源与验证范围

内容为用户确认方案和独立审核修订后的原创工作流，方法参考在相应文件中说明；未导入其他框架的固定流程、命令或目录模板。现有两个插件的源文件与规则主体保持原样。

结构、引用、独立审查及新上下文场景推演记录见[验证记录](https://github.com/HikerM/Skills/blob/main/docs/VALIDATION.md)，版本变化见[变更记录](https://github.com/HikerM/Skills/blob/main/CHANGELOG.md)。文本推演不等于真实业务、实库性能或用户电脑安装验证。本包不保证自动推断未提供的业务政策、穷举所有组合或让所有项目不再出现缺陷。
