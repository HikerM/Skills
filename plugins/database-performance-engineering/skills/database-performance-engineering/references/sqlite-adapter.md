# SQLite 基础诊断适配器

状态：基础诊断流程已按官方文档核对，未连接用户真实 SQLite 数据库验证。此模块不是 MySQL 课程覆盖内容。SQLite 能力受库版本、编译选项、驱动和文件系统共同影响，不能把同一 SQL 文件视为已验证所有版本。核验日期：2026-11-27。

## 1. 确认实际库与只读边界

先确认应用实际加载的 SQLite 版本、数据库文件、打开方式、编译选项和连接设置。授权只读检查时，优先用驱动只读打开或 URI `mode=ro`；不要把仍被写入的数据库标成 `immutable=1`。只查询以下 PRAGMA 的现值，不加赋值。`query_only` 即使开启也不等于连接完全只读，仍可能执行 checkpoint 或 COMMIT。未知 PRAGMA 可被静默忽略，因此没有报错不代表支持，必须核实返回结果与对应版本文档。

```sql
SELECT sqlite_version();
PRAGMA compile_options;
PRAGMA query_only;
PRAGMA main.journal_mode;
PRAGMA busy_timeout;
PRAGMA main.page_size;
PRAGMA main.page_count;
PRAGMA main.freelist_count;
```

官方：[版本函数](https://www.sqlite.org/lang_corefunc.html#sqlite_version)、[URI 打开](https://www.sqlite.org/uri.html)、[PRAGMA](https://www.sqlite.org/pragma.html)；2026-11-27。

## 2. 用计划定位扫描和排序

对实际 SQL 查看 `EXPLAIN QUERY PLAN`，结合表/索引定义、参数绑定和数据分布，识别 SCAN、SEARCH、覆盖索引、嵌套扫描与临时排序树；SCAN 不必然意味着没有使用索引。计划为树形策略信息，不提供普通业务执行的实测延迟。输出会随版本变化，禁止依赖固定描述字符串构造跨版本解析器；不要把某次小表计划当作百万行表现。

```sql
SELECT type, name, tbl_name, sql
FROM sqlite_master
WHERE type IN ('table', 'index')
ORDER BY type, name LIMIT 100;
```

该查询只读取结构。针对业务查询的 EQP 需替换为已确认的 SQL；不要给未知 PRAGMA 加 EXPLAIN 来假定其不会生效，部分 PRAGMA 在准备阶段就执行。

官方：[EXPLAIN QUERY PLAN](https://www.sqlite.org/eqp.html)、[EXPLAIN 边界](https://www.sqlite.org/lang_explain.html)、[结构表](https://www.sqlite.org/schematab.html)；2026-11-27。

## 3. 处理写竞争与忙等待

SQLite 每个数据库同一时刻只有一个写者。WAL 允许读写更好地并行，但不会变成多写者引擎。先测写事务持有时间、事务内网络/文件操作、提交频率、读写连接生命周期和具体 BUSY/LOCKED 扩展码；不要靠扩大连接数解决写串行瓶颈。忙超时只是等待策略，可能仍返回 SQLITE_BUSY，某些争锁路径甚至不调用 busy handler。提出有限退避和事务级重试时同时设计幂等与失败出口，不自动修改 busy_timeout。

官方：[隔离与并发](https://www.sqlite.org/isolation.html)、[忙超时](https://www.sqlite.org/c3ref/busy_timeout.html)、[忙回调边界](https://www.sqlite.org/c3ref/busy_handler.html)；2026-11-27。

## 4. 核对 WAL、长读与文件系统

长读事务可限制 checkpoint 推进，导致 WAL 难以回收。结合读事务/游标是否结束、写入量、磁盘空间和应用 checkpoint 记录诊断；不能仅凭 WAL 文件大就删文件或强制截断。`PRAGMA wal_checkpoint` 是执行维护动作，不属于这里的只读探测。WAL 依赖同机进程共享内存，不能把数据库文件放在跨主机网络文件系统上供多机并发访问；普通网络盘的锁实现也有额外可靠性边界。跨主机请求应由数据所在主机的服务处理，或使用服务端数据库。

官方：[WAL](https://www.sqlite.org/wal.html)、[网络使用边界](https://www.sqlite.org/useovernet.html)；2026-11-27。

## 5. 形成可验证变更

先分离 SQL 扫描、应用对象构建、磁盘 I/O 和写等待；不套用 MySQL/PG 服务端连接池、系统视图或锁模型。针对离线教材等只读场景，优先检查查询次数、索引与结果大小。写性能则用真实事务形状和有限并发验证。读取权限、文件权限或编译能力不足时标明“无法观测”，不记成零或健康。不得自动建索引、ANALYZE、VACUUM、切换 WAL、改 PRAGMA 或削弱持久性；只有既有授权覆盖具体变更时才另行制定执行和回滚方案。

官方：[适用场景](https://www.sqlite.org/whentouse.html)、[VACUUM](https://www.sqlite.org/lang_vacuum.html)；2026-11-27。
