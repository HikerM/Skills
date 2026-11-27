# 数据库性能工程

插件版本：**1.0.0**。插件与 Skill 的内部标识：`database-performance-engineering`。插件展示名称与 Skill 展示名称均为“**数据库性能工程**”。

## 能做什么

围绕项目需求、当前阶段、具体接口和真实负载，检查慢 SQL、N+1、重复往返、索引与执行计划、事务与锁等待、连接池、资源消耗及性能回归。已有资料足够就推进工作，只补问会影响结论的关键缺口。

通用核心是：明确业务目标与正确性，观察工作量和等待，形成可证伪的判断，核对产品机制与现场证据，实施最小修改，再做可比验证。数据库模块保存已核对的参考知识；遇到没有记录的产品、版本差异或未知机制时，在当前调用中主动查对应版本的官方手册，补齐本次任务所需方法。

支持多种数据库用于适配项目已有数据源。优化深度由需求和证据决定，不因表行数或产品名称直接引入分库、缓存、队列或更大规模架构；小项目也应处理明显的循环查库、无边界查询和长事务。

## 不同阶段的产出

| 阶段 | 默认展示的内容 |
| --- | --- |
| 需求与设计 | 关键约束、方案取舍、数据访问设计、必要索引与事务边界 |
| 开发与审查 | 具体代码或 SQL 问题、影响及最小修改；按当前任务授权落实修复 |
| 测试与上线前 | 本次变更必要的正确性、性能与回退验证 |
| 线上排障 | 已确认事实、原因判断、关键证据缺口、处置与验证结果 |
| 增长与迁移 | 实际瓶颈、容量证据、渐进方案或目标产品/版本的兼容差异 |

默认直接在对话中给出结论、依据、行动和验证，不自动生成独立报告文件。实际开发任务可以修改对应代码、SQL 或迁移文件；只有用户要求交付文档、归档，或项目已有要求时才另行生成文档。没有实际测量时，不填写虚构的提升比例或容量保证。

## 已整理的数据库入口

| 产品 | 参考入口 |
| --- | --- |
| MySQL / InnoDB | [MySQL 诊断](skills/database-performance-engineering/references/mysql-adapter.md)与[版本差异](skills/database-performance-engineering/references/version-compatibility.md) |
| PostgreSQL | [PostgreSQL 诊断](skills/database-performance-engineering/references/postgresql-adapter.md) |
| SQL Server / Azure SQL | [SQL Server 诊断](skills/database-performance-engineering/references/sqlserver-adapter.md) |
| SQLite | [SQLite 诊断](skills/database-performance-engineering/references/sqlite-adapter.md) |
| Oracle Database | [Oracle 诊断](skills/database-performance-engineering/references/oracle-adapter.md) |
| 达梦 DM8 | [达梦诊断](skills/database-performance-engineering/references/dameng-adapter.md) |
| 人大金仓 KingbaseES | [金仓诊断](skills/database-performance-engineering/references/kingbase-adapter.md) |
| openGauss | [openGauss 诊断](skills/database-performance-engineering/references/opengauss-adapter.md) |
| OceanBase | [OceanBase 诊断](skills/database-performance-engineering/references/oceanbase-adapter.md) |
| TiDB | [TiDB 诊断](skills/database-performance-engineering/references/tidb-adapter.md) |

这是已整理的参考范围。其他产品继续按[调用时查证流程](skills/database-performance-engineering/references/adapter-contract.md)处理。产品、完整版本、发行版、兼容模式及部署范围需要分别识别；兼容某种 SQL 或协议不能证明内部机制和诊断接口相同。

MySQL 内容包括课程原理的原创工作流提炼和官方校核，其他产品使用各自官方资料。参考模块注明核验日期和版本边界；文档核对不等于实库验证，也不代表所有版本已经通过运行测试。完整范围见[引擎路由与能力识别](skills/database-performance-engineering/references/engine-routing.md)。

## 安装与调用

在支持插件命令的 Codex CLI 中执行：

```bash
codex plugin marketplace add HikerM/Skills
codex plugin add database-performance-engineering@hiker-skills
```

如果已添加该来源，按[仓库安装说明](https://github.com/HikerM/Skills/blob/main/docs/INSTALLATION.md)刷新来源后选择本插件。安装后刷新技能选择界面或打开新会话，核对实际发现结果。

独立 Skill 安装使用仓库中的完整目录：

```text
plugins/database-performance-engineering/skills/database-performance-engineering/
```

复制整个目录，保留 `references/`、`scripts/`、`assets/` 和 `agents/`。用户级目录、Windows/WSL 区别及客户端限制统一见[仓库安装说明](https://github.com/HikerM/Skills/blob/main/docs/INSTALLATION.md)。仓库只维护插件内这一份技能源，插件安装与独立安装使用相同内容。

技能设置 `policy.allow_implicit_invocation: true`，允许客户端在相关数据库任务中按需选用。需要明确指定时，选择中文名称或使用：

```text
$database-performance-engineering 请根据当前项目阶段和这个接口的实际实现检查数据库性能，优先定位查询数量、索引和事务问题，直接在对话中展示结论。
```

仅讨论时可补充“只做分析，不修改项目”；要求实施时说明具体待处理的接口或问题。隐式调用设置不是后台巡检或每次对话都执行全库审计，也不扩大任务已有授权。

## 包内资源与依赖

| 入口 | 用途 |
| --- | --- |
| [SKILL.md](skills/database-performance-engineering/SKILL.md) | 通用工作流、数据库路由、操作与输出边界 |
| [agents/openai.yaml](skills/database-performance-engineering/agents/openai.yaml) | 中文展示信息、默认提示和调用策略 |
| [项目范围](skills/database-performance-engineering/references/project-fit.md) | 按需求、接口、阶段和证据控制优化深度 |
| [应用层审查](skills/database-performance-engineering/references/application-review.md) | 查询数量、批量边界、事务和业务语义 |
| [轨迹格式与运行说明](skills/database-performance-engineering/references/query-trace-format.md) | 离线 JSONL 分析的输入格式与解释边界 |
| [离线分析脚本](skills/database-performance-engineering/scripts/analyze_query_trace.py) | 汇总已提供轨迹中的 SQL 数量、耗时与重复指纹候选 |

离线脚本是可选工具，需要 Python 3 环境且只使用标准库。它读取本地 JSONL，不连接数据库、不执行 SQL、不读取数据库凭据。随包样例为合成数据，不是压测结果；重复指纹只是候选线索，不能直接证明 N+1。脚本默认输出到标准输出，只有显式传入输出路径才写报告文件。

安装本包无需配置额外 API 密钥、MCP 服务或安装 Hook。实际查询数据库需要任务已有的连接与权限；官方资料查证需要当前客户端可用的浏览或检索能力。资料不可取得时保留知识缺口，并继续处理已有代码、日志和查询材料。

## 中文与验证边界

插件展示信息、技能正文、简介和默认提示使用中文。内部标识和机器字段保留正确拼写，部分客户端或诊断输出可能仍显示英文技术标识；以目标客户端实际界面为准。

源码、引用、元数据与离线样例检查不能代替用户电脑上的安装和界面验证。此分发包不声称已经安装到使用者电脑，也不声称已连接业务数据库取得性能结果。实际检查记录见[验证记录](https://github.com/HikerM/Skills/blob/main/docs/VALIDATION.md)，版本变化见[版本记录](https://github.com/HikerM/Skills/blob/main/CHANGELOG.md)。
