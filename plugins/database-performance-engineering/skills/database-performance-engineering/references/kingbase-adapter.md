# KingbaseES 基础适配

核验：2026-11-27。文档基线为人大金仓 KingbaseES V008R006C007B0012（官方路径 v8.6.7.12），另以 V8 FAQ 核对兼容模式读取。未连接实库，未验证所有补丁、V9 或部署形态。先按 [项目与接口范围](project-fit.md) 工作；本模块不意味着新增数据库、分片或大规模架构。

## 1. 确认产品、补丁与语义

记录 KingbaseES 完整版本、构建、主备角色、实际连接节点、兼容模式、字符集、大小写规则和应用驱动。服务器版本不能由 JDBC/PDO 驱动推断。下列只读入口用于已授权环境；`build_version()` 还要确认 `kingbase_version` 组件存在，缺失时使用部署记录，不自动安装。

```sql
SELECT version();
SHOW database_mode;
```

来源：[版本与构建查询](https://help.kingbase.com.cn/v8.6.7.12/admin/general/maintenance/maintenance-4.html)、[V8 SQL FAQ](https://help.kingbase.com.cn/v8/faq/faq-new/sql.html)。

本基线安装文档列出 ORACLE、PG 模式；其他版本的模式以目标手册和实例为准。Oracle 兼容语法不能证明 Oracle 的锁、优化器或诊断包语义；PG 模式也不证明与 PostgreSQL 15 相同。审查真实参数类型、空串/NULL、隐式转换、标识符与分页，不凭兼容名称改变业务结果。来源：[基线安装选项](https://help.kingbase.com.cn/v8.6.7.12/install-updata/install-linux/install-linux-3.html)。

## 2. 从接口取得最小现场

先关联请求 trace、SQL 次数、绑定参数、事务起止和返回量，再观察目标节点会话。以下是最多返回 20 行的初查示例；后续按本次数据库、用户和时间窗口缩小范围，不循环全库采样。

```sql
SELECT pid, datname, usename, state, xact_start, query_start,
       wait_event_type, wait_event
FROM sys_stat_activity
WHERE state <> 'idle'
ORDER BY xact_start NULLS LAST
LIMIT 20;
```

`sys_stat_activity` 的等待字段是当前状态，不能当累计等待时长；`track_activities`、可见权限和采样时点会影响证据。空值、无记录或 `disabled` 不等于无瓶颈。必要时有限次采样，并区分客户端等待、锁和 I/O。来源：[监控会话及等待](https://help.kingbase.com.cn/v8.6.7.12/admin/general/administrator-guide/6-monitoring-the-database.html)。

锁分支使用该产品的 `sys_locks` 与 `sys_stat_activity.pid`，并核对 `sys_blocking_pids(pid)` 的可用性；官方推荐用此函数识别阻塞者。锁对象所属数据库必须匹配，不能仅因相同 relation OID 就判定同一业务表。保留阻塞者事务年龄、受阻请求和持锁原因，不能只处理被阻塞 SQL。来源：[sys_locks 与阻塞识别](https://help.kingbase.com.cn/v8.6.7.12/admin/reference/ref-database-parameter/static-data-dictionary/views-overview.html)。

## 3. 历史统计与执行计划

使用已有慢日志或 `sys_stat_statements` 前，确认组件、采集开关、实际列和可见权限。基线资料区分 V8R5 的 `total_time` 与较新字段 `total_exec_time`；不能把 PostgreSQL 查询换个前缀后执行。累计 calls/耗时按可比较窗口做差分，识别重置，且不以累计平均值代替接口 P95。非超级用户可能看不到他人的 SQL 文本或 queryid。来源：[语句统计及版本差异](https://help.kingbase.com.cn/v8.6.7.12/perfor/performance-optimization/performance-optimization-6.html)。

普通 `EXPLAIN` 先检查访问路径、估算行数、关联和排序；`EXPLAIN ANALYZE` 会执行语句，只在原有授权覆盖的可控场景使用，回滚也不消除负载和全部副作用。统计偏差须结合真实分布、类型转换和表变更判断。来源：[执行计划](https://help.kingbase.com.cn/v8.6.7.12/perfor/sql-optimization/sql-optimization-7.html)、[优化器统计](https://help.kingbase.com.cn/v8.6.7.12/admin/general/specification/data-access.html)。

迁移后才出现的慢接口，应对照迁移前后的表定义、约束、参数绑定和代表性数据，而非直接复制原库索引。保留快慢两组参数及各自计划，区分估算偏差与业务返回量增加。索引候选必须说明服务哪个筛选、关联或排序，并评估写入与空间成本；命中索引不能单独作为验收。若数据库执行短而接口仍慢，回到连接池、网络往返、序列化和循环调用，不继续盲调数据库。

## 4. 修改与验证边界

优先减少重复查询、无效扫描和长事务，保持原子性、幂等与租户过滤。`ANALYZE` 更新优化器统计，`VACUUM`、索引变更、终止会话和配置调整均非被动取证；不为了让查询有结果就安装扩展、开启采集、重启或授予权限。缺权限时索取现有计划/日志与有限导出，标明证据缺口。维护依据见上述优化器统计文档。

怀疑清理、统计或空间问题时，先取目标表的维护记录、增长和长事务证据，再决定是否需要维护窗口。保持提交、回滚和异常清理成对完整；批量优化不能默默把全单原子提交改成部分成功。

最终比较同一接口和参数分布下的正确性、查询工作量、耗时与等待；报告已确认的版本/模式、文档和实测差异。没有实库证据时只声明完成文档核验与审查，不承诺延迟、并发或容量。
