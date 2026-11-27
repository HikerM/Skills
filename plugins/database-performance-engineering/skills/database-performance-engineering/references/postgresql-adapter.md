# PostgreSQL 基础诊断适配器

状态：基础诊断流程已按官方文档核对；以用户的 PostgreSQL 15 为文档基线，未连接真实 PostgreSQL 实例验证。此模块不是 MySQL 课程覆盖内容，不承诺其他版本、兼容产品或扩展行为相同。核验日期：2026-11-27。

## 1. 识别实例与观测权限

先识别实际服务端版本、数据库和角色，再选相应版本文档。不要以客户端版本或“兼容 PostgreSQL”判断能力。检查所需视图、列和扩展；权限不足、字段被隐藏或统计未采集时写明“无法观测”，不能解释为没有问题。普通用户看到其他会话的信息可能不完整；不要自行授予监控角色。

```sql
SELECT version(), current_setting('server_version_num')::integer
       AS server_version_num, current_database(), current_user;
SELECT extname, extversion, nspname AS extension_schema
FROM pg_extension e JOIN pg_namespace n ON n.oid = e.extnamespace
WHERE extname = 'pg_stat_statements';
```

官方：[系统信息](https://www.postgresql.org/docs/15/functions-info.html)、[监控权限](https://www.postgresql.org/docs/15/predefined-roles.html)；2026-11-27。

## 2. 先分清正在执行与等待

用 `pg_stat_activity` 区分活跃执行、等待、事务内空闲；把事务年龄和单条语句年龄分开。用 `pg_blocking_pids` 建立阻塞关系，再用 `pg_locks` 补充锁类型；不要自行用不完整的锁表连接条件猜等待链。以下是一次性只读采样，不能无限高频轮询；采样时刻没有等待不证明历史上没有锁竞争。

```sql
SELECT pid, datname, state, xact_start, query_start,
       wait_event_type, wait_event, pg_blocking_pids(pid) AS blockers
FROM pg_stat_activity
WHERE pid <> pg_backend_pid()
  AND (state = 'active' OR state LIKE 'idle in transaction%'
       OR wait_event_type = 'Lock')
ORDER BY xact_start NULLS LAST LIMIT 30;

SELECT pid, locktype, database, relation, mode, granted
FROM pg_locks WHERE NOT granted LIMIT 30;
```

官方：[活动视图](https://www.postgresql.org/docs/15/monitoring-stats.html)、[阻塞函数](https://www.postgresql.org/docs/15/functions-info.html)、[锁视图](https://www.postgresql.org/docs/15/view-pg-locks.html)；2026-11-27。

## 3. 查看计划，再决定是否实际执行

普通 `EXPLAIN` 展示计划，不执行待分析语句；先审查目标 SQL 和函数。`EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)` 会真实执行并产生负载，DML 会产生写入；不可自动对生产 SQL 运行。事务回滚也不能作为“没有锁、资源或外部函数影响”的保证。计划 cost 不是毫秒；对照估算/实际行数、loops、过滤、排序和共享/临时块访问，不把父子节点耗时或 buffers 直接相加。先保持真实参数和结果语义，再比较索引、统计信息与 SQL 改写。

官方：[EXPLAIN](https://www.postgresql.org/docs/15/sql-explain.html)、[计划解释](https://www.postgresql.org/docs/15/using-explain.html)；2026-11-27。

## 4. 统计、维护与长事务

单独的 `ANALYZE` 采集优化器统计；`VACUUM` 清理可回收版本并维护可见性等信息；`VACUUM ANALYZE` 结合二者；`EXPLAIN ANALYZE` 属于实际执行观测。不要混用。核查 autovacuum/autoanalyze、死元组估计、长事务和旧快照；长事务可能阻碍版本清理。普通 VACUUM 通常不把全部空闲空间归还操作系统，VACUUM FULL 会重写并持强锁。不得为“优化”自动执行维护或关闭 autovacuum。

官方：[ANALYZE](https://www.postgresql.org/docs/15/sql-analyze.html)、[VACUUM 维护](https://www.postgresql.org/docs/15/routine-vacuuming.html)；2026-11-27。

## 5. 聚合热点与事务语义

`pg_stat_statements` 需预加载、查询标识能力以及当前库可用的扩展视图；查到扩展记录不保证采集正常。核对权限、列、采样/重置时间后比较 calls、total/mean execution time、rows 和块访问。不可自动 CREATE EXTENSION、改启动配置、重启或重置统计。

官方：[pg_stat_statements](https://www.postgresql.org/docs/15/pgstatstatements.html)；2026-11-27。

PostgreSQL 默认 RC，普通查询按语句取快照；RR 使用事务第一个非事务控制语句建立的快照，能看到自身修改，并可能要求整事务重试。PG 的 RR 不允许幻读，但仍可能发生序列化异常；不要套用 MySQL next-key/gap lock 解释。索引、隔离级别和重试方案须同时保持业务正确性。提交结论时列出版本、可观测范围、证据、待验证假设和回滚办法，记录采样起止时间，并保留脱敏后的业务参数类型以便复现。

官方：[隔离级别](https://www.postgresql.org/docs/15/transaction-iso.html)；2026-11-27。
