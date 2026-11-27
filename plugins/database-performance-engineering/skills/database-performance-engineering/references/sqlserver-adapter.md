# SQL Server / Azure SQL 基础适配器

核验日期：2026-11-27。状态：Microsoft 官方文档核对完成；未连接实库，未做执行或性能验证。使用通用诊断流程，再按产品、版本和权限选择下述入口；不可套用 InnoDB 的 undo、锁范围或 MVCC 实现。

## 1. 识别实际环境

区分 SQL Server、自建/托管实例、Azure SQL Database 与 Azure SQL Managed Instance；记录产品版本、补丁、Edition、服务层级和数据库兼容级别。Azure 与 SQL Server 的版本号不能直接比较；实例升级也不等于数据库兼容级别已升级。优化器特性、在线索引等能力必须另外核对 Edition/兼容级别与实际选项。[产品识别](https://learn.microsoft.com/en-us/sql/t-sql/functions/serverproperty-transact-sql?view=sql-server-ver17)；[兼容级别](https://learn.microsoft.com/en-us/sql/t-sql/statements/alter-database-transact-sql-compatibility-level?view=sql-server-ver17)。

```sql
SELECT SERVERPROPERTY('ProductVersion') AS product_version,
       SERVERPROPERTY('ProductLevel') AS product_level,
       SERVERPROPERTY('Edition') AS edition,
       SERVERPROPERTY('EngineEdition') AS engine_edition;

SELECT compatibility_level, is_read_committed_snapshot_on,
       snapshot_isolation_state_desc
FROM sys.databases
WHERE database_id = DB_ID();
```

先确认 DMV 的可见范围。SQL Server 2019 及以前通常需要 `VIEW SERVER STATE`；2022+ 的 requests/sessions、锁与内存等性能 DMV 改为 `VIEW SERVER PERFORMANCE STATE`。数据库级、Azure 和具体服务层级另有权限范围，逐视图核对，不能批量套用。结果为空或只有自己不证明没有问题；不要为采集自动授权。[权限](https://learn.microsoft.com/en-us/sql/relational-databases/system-dynamic-management-views/system-dynamic-management-views?view=sql-server-ver17)。

## 2. 定位阻塞与死锁

从受影响数据库的请求找到阻塞者，沿正数 `blocking_session_id` 追到根会话；根阻塞者可能处于 sleeping 且保留事务，不能仅看活动请求。结合 `sys.dm_exec_sessions`、`sys.dm_os_waiting_tasks` 的任务级等待和 `sys.dm_tran_locks` 的资源/模式/状态确认。负数阻塞 ID 有专门含义，不是可直接终止的普通会话。并行任务可能一对多，等待不一定是行锁。[阻塞流程](https://learn.microsoft.com/en-us/troubleshoot/sql/database-engine/performance/understand-resolve-blocking)；[锁资源](https://learn.microsoft.com/en-us/sql/relational-databases/system-dynamic-management-objects/sys-dm-tran-locks-transact-sql?view=sql-server-ver17)。

```sql
SELECT TOP (50) r.session_id, r.blocking_session_id,
       r.wait_type, r.wait_time, r.wait_resource,
       s.open_transaction_count,
       b.status AS blocker_status,
       b.open_transaction_count AS blocker_open_transactions
FROM sys.dm_exec_requests AS r
JOIN sys.dm_exec_sessions AS s ON s.session_id = r.session_id
LEFT JOIN sys.dm_exec_sessions AS b
  ON b.session_id = r.blocking_session_id
WHERE r.database_id = DB_ID()
  AND r.session_id <> @@SPID
  AND (r.blocking_session_id <> 0 OR r.wait_type IS NOT NULL);
```

这是有上限的现场快照，不是完整历史。对选定会话补查等待任务、锁和事务起点；仅按需取具体语句并脱敏，不全量导出 SQL、计划或登录信息。

给每次采样标记时间、数据库和可见范围。不同 DMV 是动态现场，不保证多次读取恰好来自同一瞬间；不要把先后发生的等待边拼成已证实的死锁。对根阻塞者检查未结束的业务事务、客户端取消及连接复用；先修事务生命周期，终止会话属于另行评估的操作。[请求边界](https://learn.microsoft.com/en-us/sql/relational-databases/system-dynamic-management-objects/sys-dm-exec-requests-transact-sql?view=sql-server-ver17)。

死锁优先读取已有 Extended Events 图，关联 victim、process、resource 与应用重试。SQL Server 的 `system_health` 通常已有 `xml_deadlock_report`；必须确认会话、目标、留存及权限实际可用。Azure SQL Database 使用数据库级 `database_xml_deadlock_report`，不能假设存在同样的服务器会话。缺历史应报告证据缺口，不自动创建采集配置。[SQL Server 死锁](https://learn.microsoft.com/en-us/sql/relational-databases/sql-server-deadlocks-guide?view=sql-server-ver17)；[Azure 死锁](https://learn.microsoft.com/azure/azure-sql/database/analyze-prevent-deadlocks)。

## 3. 分析内存、计划和历史

内存占用高不能单独证明泄漏。先对照操作系统压力、进程趋势和配置，再用 `sys.dm_os_memory_clerks` 区分分配类型，用 memory grants 判断查询申请、获批、使用与排队。结合 `RESOURCE_SEMAPHORE`、估计偏差、排序/哈希溢写及并发查根因；压力期间减少采集频率和大排序/聚合。[内存分配](https://learn.microsoft.com/en-us/sql/relational-databases/system-dynamic-management-objects/sys-dm-os-memory-clerks-transact-sql?view=sql-server-ver17)；[查询内存](https://learn.microsoft.com/en-us/sql/relational-databases/system-dynamic-management-objects/sys-dm-exec-query-memory-grants-transact-sql?view=sql-server-ver17)。

```sql
SELECT TOP (50) session_id, request_id, requested_memory_kb,
       granted_memory_kb, used_memory_kb, max_used_memory_kb,
       grant_time, wait_time_ms
FROM sys.dm_exec_query_memory_grants;
```

优先现有计划或估计计划；估计计划不执行查询，仍需相应查询权限与 SHOWPLAN。实际计划需真实执行，可能修改数据或造成负载；不能把“看计划”当作执行授权。比较估计/实际行数、访问路径、逻辑读、CPU、溢写、参数与返回语义。[估计计划](https://learn.microsoft.com/en-us/sql/relational-databases/performance/display-the-estimated-execution-plan?view=sql-server-ver17)；[实际计划](https://learn.microsoft.com/en-us/sql/relational-databases/performance/display-an-actual-execution-plan/)。

SQL Server 2016+ 可先只读检查 `sys.database_query_store_options` 的实际状态和留存，再使用已有 Query Store 数据。2016–2019 通常需 VIEW DATABASE STATE；2022+ 该视图需 VIEW DATABASE PERFORMANCE STATE 或更高权限。不要自动启用、清空、强制计划或修改大小；缺数据不等于无慢查询。[状态与权限](https://learn.microsoft.com/en-us/sql/relational-databases/system-catalog-views/sys-database-query-store-options-transact-sql?view=sql-server-ver17)。

Query Store 统计按时间区间聚合，汇总平均耗时需按执行次数加权；平均、最大值和标准差不能还原真实 P95/P99。保留耗时单位，`avg_duration` 是微秒，不能与请求 DMV 的毫秒列直接比较。当前区间同一计划可能有多行，按计划、执行类型和区间正确聚合。[运行统计](https://learn.microsoft.com/sql/relational-databases/system-catalog-views/sys-query-store-runtime-stats-transact-sql)。

缺失索引提示只是候选：对照已有索引、查询组合、写入成本及空间再决定，不能机械创建全部建议。扫描也不天然差于查找；按实际读取量、回表成本和数据选择性评估。修改兼容级别、统计信息或提示后，需要确认计划变化与收益的因果关系。[索引建议限制](https://learn.microsoft.com/sql/relational-databases/indexes/tune-nonclustered-missing-index-suggestions?view=sql-server-ver17)。

## 4. 保持一致性并验证

READ COMMITTED 在 RCSI 关闭时采用锁定读，在开启时提供语句级版本读；SQL Server/Azure MI 与 Azure SQL Database 的默认选项不同，以实际数据库设置为准。不要把 RCSI 当成事务级 SNAPSHOT，也不要自动切换。`NOLOCK` 允许脏读、漏读或重复读，仍会涉及 Sch-S，不能作为通用提速方案。索引、重编译、并行度或查询提示均需计划和负载证据。[锁与版本](https://learn.microsoft.com/en-us/sql/relational-databases/sql-server-transaction-locking-and-row-versioning-guide?view=sql-server-ver17)；[提示边界](https://learn.microsoft.com/en-us/sql/t-sql/queries/hints-transact-sql-table?view=sql-server-ver17)。

交付阻塞链/计划/资源证据、最小修复和同负载验证；同时检查正确结果、P95/P99、吞吐、死锁重试及内存趋势。以上 SELECT 尚未实库运行，遇到权限或列差异应回到该产品版本文档，不自行扩大权限。
