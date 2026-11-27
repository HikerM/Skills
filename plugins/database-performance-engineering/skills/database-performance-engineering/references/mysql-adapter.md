# MySQL / InnoDB 诊断入口

适用：Oracle MySQL 的文档核对基线为 8.0/8.4；本次未连接用户数据库执行这些 SQL。先读 version-compatibility.md。MariaDB、TiDB、Percona 与托管发行版须分别确认能力。该入口不等同于所有存储引擎均支持同一事务语义。

## 1. 确认版本和当前会话

以下语句为有界只读探测，不修改配置；先从已授权连接确认目标。SHOW VARIABLES 只列现值，缺项需要解释版本/权限/命名差异，不要补默认值。

~~~sql
SELECT VERSION() AS server_version, @@version_comment AS distribution;
SHOW SESSION VARIABLES
WHERE Variable_name IN ('autocommit', 'transaction_isolation', 'tx_isolation');

SHOW GLOBAL VARIABLES
WHERE Variable_name IN (
 'performance_schema', 'innodb_change_buffering',
 'innodb_buffer_pool_size', 'innodb_redo_log_capacity',
 'innodb_flush_log_at_trx_commit', 'sync_binlog', 'binlog_format',
 'max_connections', 'internal_tmp_mem_storage_engine',
 'tmp_table_size', 'temptable_max_ram'
);
~~~

从现有 schema/迁移或目标表定义确认引擎、字符集、索引和约束；按已知 schema/table 精确查询，不扫描所有业务表和数据。不在输出中披露连接凭据。

依据：[系统变量](https://dev.mysql.com/doc/refman/8.4/en/server-system-variables.html)、[InnoDB 参数](https://dev.mysql.com/doc/refman/8.4/en/innodb-parameters.html)。核验日期：2026-11-27。

## 2. 先看等待和事务，再判断 SQL 计划

~~~sql
SELECT trx_id, trx_state, trx_started, trx_wait_started,
       trx_mysql_thread_id, trx_rows_locked, trx_rows_modified
FROM information_schema.innodb_trx
ORDER BY trx_started
LIMIT 30;

SELECT ENGINE, REQUESTING_ENGINE_TRANSACTION_ID,
       REQUESTING_THREAD_ID, BLOCKING_ENGINE_TRANSACTION_ID,
       BLOCKING_THREAD_ID
FROM performance_schema.data_lock_waits
LIMIT 50;

SELECT OBJECT_TYPE, OBJECT_SCHEMA, OBJECT_NAME,
       LOCK_TYPE, LOCK_DURATION, LOCK_STATUS, OWNER_THREAD_ID
FROM performance_schema.metadata_locks
WHERE LOCK_STATUS = 'PENDING'
LIMIT 50;
~~~

这些采样分别检查事务、数据锁等待边和等待中的 MDL。Performance Schema 的 THREAD_ID 不是连接 ID：使用已确认列的 performance_schema.threads 映射到 PROCESSLIST_ID，不能直接作为 KILL 的参数。按等待边补查相关 data_locks、持有 MDL 的线程和完整事务；只查 pending 不足以发现根阻塞者。

INNODB_TRX 和跨会话观察需要对应权限；MDL 监控可能未启用或未覆盖。查询空表不证明没有历史问题，现场不同表不保证同一时刻。不要自动启用 instruments、重置统计、终止连接或扩大权限。

依据：[事务表](https://dev.mysql.com/doc/refman/8.4/en/information-schema-innodb-trx-table.html)、[等待表](https://dev.mysql.com/doc/refman/8.4/en/performance-schema-data-lock-waits-table.html)、[元数据锁](https://dev.mysql.com/doc/refman/8.4/en/performance-schema-metadata-locks-table.html)。

## 3. 使用现有聚合确定热点

~~~sql
SELECT SCHEMA_NAME, DIGEST, COUNT_STAR,
       ROUND(SUM_TIMER_WAIT / 1000000000000, 3) AS total_seconds,
       ROUND(AVG_TIMER_WAIT / 1000000000, 3) AS mean_ms,
       SUM_ROWS_EXAMINED, SUM_ROWS_SENT, SUM_ROWS_AFFECTED,
       SUM_CREATED_TMP_DISK_TABLES
FROM performance_schema.events_statements_summary_by_digest
WHERE SCHEMA_NAME = DATABASE()
  AND DIGEST IS NOT NULL
ORDER BY SUM_TIMER_WAIT DESC
LIMIT 20;
~~~

如果当前未选择数据库，先从用户/连接配置确定目标，不能把无结果解释为无慢 SQL。确认列、启用状态、采集起止与重置时间；以上是累计统计，不是任意窗口的请求分位数。SUM_ROWS_* 的增长需按 COUNT_STAR/窗口解释。P_S 时间单位为皮秒，不能把以上换算结果与原始计数混用。NULL digest 聚合行需在容量/丢失问题中另查，不能假装完整覆盖。

只输出摘要指纹；确需具体 SQL 时按目标 digest 取必要数据并脱敏。这个查询需要对汇总表排序，繁忙环境中先评估表规模与现有监控，LIMIT 不代表完全无采集成本。

依据：[语句摘要](https://dev.mysql.com/doc/refman/8.4/en/performance-schema-statement-summary-tables.html)、[时间单位](https://dev.mysql.com/doc/refman/8.4/en/performance-schema-timing.html)。

## 4. 选择专题并形成改变

- 索引、查询工作量、长事务、日志与刷脏：mysql-foundations.md。
- 排序/类型转换、锁范围、持久性与复制：mysql-query-locks-replication.md。
- 大结果集、JOIN、临时表、运行维护与容量：mysql-operations-and-joins.md。
- 应用 SQL 数量、ORM 和批量事务：application-review.md。

先使用普通 EXPLAIN 或已有计划；MySQL 8.0.18+ 的 EXPLAIN ANALYZE 会真实执行。锁定查询、函数和支持的 DML 仍可能产生影响，不把语法前缀当成安全保证。改变统计、索引、日志或复制设置前明确目标版本支持和变更窗口；执行中遵守用户已给的授权与项目约束。

当系统表不支持或无法访问时，记录失败原因，回到当前版本官方文档或已有慢日志/应用 trace。不要自动切换到旧 INNODB_LOCKS 语句，不把权限错误解释为数据库无锁。
