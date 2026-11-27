# MySQL 8.0 / 8.4 版本适配

核验日期：2026-11-27。以下是 Oracle MySQL 官方文档支持的适配规则；课程提供原理线索，执行规则以目标实例的产品、完整小版本、引擎、隔离级别和实际配置为准。MariaDB、Percona 和云厂商兼容实现另行核实。先读取 `SELECT VERSION(), @@version_comment;`，不要根据项目依赖文件猜服务端版本。

## 计划、索引与排序

| 主题 | 版本事实与使用规则 | 官方来源 / 核验日期 |
| --- | --- | --- |
| 实际执行计划 | `EXPLAIN ANALYZE` 从 8.0.18 起提供，会真实执行语句。先用普通 `EXPLAIN`；执行分析前确认语句类型、环境、数据量和影响，尤其不能把支持的 DML 当作只读查看。多次循环的节点计时是每循环平均值，不把嵌套节点耗时直接相加。 | [8.0 EXPLAIN](https://dev.mysql.com/doc/refman/8.0/en/explain.html)、[8.4 EXPLAIN](https://dev.mysql.com/doc/refman/8.4/en/explain.html)；2026-11-27 |
| Query Cache | 8.0 已移除查询结果缓存及相关配置；`SQL_NO_CACHE` 不再有实际作用。不要建议调整 `query_cache_size`，也不要把 Buffer Pool 命中解释为 Query Cache 命中。 | [8.0 移除功能](https://dev.mysql.com/doc/refman/8.0/en/mysql-nutshell.html)；2026-11-27 |
| Change Buffer | `innodb_change_buffering` 默认值从 8.0 的 `all` 改为 8.4 的 `none`，机制并未因此被移除。比较普通/唯一二级索引写入成本时读取实际值、工作集与访问模式；不能为预期收益删除业务唯一性约束。 | [8.4 升级差异](https://dev.mysql.com/doc/refman/8.4/en/upgrading-from-previous-series.html)；2026-11-27 |
| 旧排序参数 | `max_length_for_sort_data` 从 8.0.20 起废弃且无效，8.4 中同样无效。不要执行旧课程通过此参数切换排序路径的调优方案；不要与仍有其他用途的 `max_sort_length` 混淆。 | [8.0 系统变量](https://dev.mysql.com/doc/refman/8.0/en/server-system-variables.html)、[8.4 系统变量](https://dev.mysql.com/doc/refman/8.4/en/server-system-variables.html)；2026-11-27 |
| 排序内存分配 | 从 8.0.12 起，filesort 按需增加缓冲区，受 `sort_buffer_size` 上限约束。不能把“每个连接建立时固定分配全部 sort buffer”用于估算；仍应计入并发排序的内存需求。`Using filesort` 本身不证明已写磁盘。 | [8.0 ORDER BY](https://dev.mysql.com/doc/refman/8.0/en/order-by-optimization.html)；2026-11-27 |
| 有序索引偏好 | 8.0.21 起可用 `optimizer_switch.prefer_ordering_index=off` 做 `ORDER BY/GROUP BY ... LIMIT` 对照。比较过滤、扫描、回表和排序成本后决定，不默认全局关闭或永久强制索引。 | [8.0 优化开关](https://dev.mysql.com/doc/refman/8.0/en/switchable-optimizations.html)；2026-11-27 |
| 隐式类型转换 | 字符串索引列与数字比较可能失去按该值快速定位的索引访问；检查绑定参数类型、列类型和字符集/排序规则。优先修正参数与比较双方语义，不机械给索引列套 `CAST()`。不要推论“任何函数都绝不使用索引”。 | [8.4 类型转换](https://dev.mysql.com/doc/refman/8.4/en/type-conversion.html)、[8.4 CAST](https://dev.mysql.com/doc/refman/8.4/en/cast-functions.html)；2026-11-27 |
| JOIN 算法 | 8.0.18 引入 Hash Join；8.0.20 起 BNL 算法不再支持，`block_nested_loop` 此后控制 Hash Join。先读目标版本执行计划，不能按旧 BNL 模型推断所有无索引 JOIN，也不能仅凭开关名称判断算法。 | [8.0 BNL/BKA](https://dev.mysql.com/doc/refman/8.0/en/bnl-bka-optimization.html)、[8.0 优化器提示](https://dev.mysql.com/doc/refman/8.0/en/optimizer-hints.html)；2026-11-27 |

## 事务、锁与维护

| 主题 | 版本事实与使用规则 | 官方来源 / 核验日期 |
| --- | --- | --- |
| 数据锁诊断表 | 8.0.1 起，`performance_schema.data_locks` / `data_lock_waits` 替代已移除的 `INFORMATION_SCHEMA.INNODB_LOCKS` / `INNODB_LOCK_WAITS`；`INNODB_TRX` 仍存在。列名、权限和可见范围不同：5.7 的旧锁表为空不证明没有已持有的锁。 | [8.0 data_locks](https://dev.mysql.com/doc/refman/8.0/en/performance-schema-data-locks-table.html)、[8.0 data_lock_waits](https://dev.mysql.com/doc/refman/8.0/en/performance-schema-data-lock-waits-table.html)；2026-11-27 |
| RR 快照时机 | RR 通常在事务内首次一致性读建立 read view，后续一致性读复用；RC 每次一致性读使用新快照。两者都能看到本事务此前修改。不要写成“BEGIN 必然固定快照”或“事务内所有 SQL 均读同一快照”。 | [8.4 一致性非锁定读](https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html)；2026-11-27 |
| 显式一致性快照 | `START TRANSACTION WITH CONSISTENT SNAPSHOT` 对 InnoDB 启动一致性读；不会修改隔离级别，只在 RR 下按该方式生效，其他隔离级别会忽略此子句并警告。先确认会话隔离级别，再用于一致性导出。 | [8.4 START TRANSACTION](https://dev.mysql.com/doc/refman/8.4/en/commit.html)；2026-11-27 |
| 锁定读与 DML | `FOR UPDATE` / `FOR SHARE` 以及 DML 不应套用普通快照读规则。锁范围受实际访问索引、扫描范围和隔离级别影响；返回/影响一行不等于只锁一行。外层锁定子句不会自动使所有嵌套子查询加同类锁。 | [8.4 锁定读](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html)、[8.4 不同语句加锁](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html)；2026-11-27 |
| 长只读事务 | 保留旧 read view 的长事务即使只执行 SELECT，也可能阻碍 purge 并使 History list length 增长。将事务年龄、快照、写入速率和 purge 能力联合分析，不单凭一个 HLL 数值宣布根因。 | [8.4 Purge](https://dev.mysql.com/doc/refman/8.4/en/innodb-purge-configuration.html)；2026-11-27 |
| 在线 DDL | `INPLACE`、`INSTANT`、`LOCK=NONE` 均不等于完全没有 MDL。长事务可能使 DDL 等待，排队的排他 MDL 还可能阻塞后续访问。检查 `metadata_locks`、算法支持范围、空间和等待边界后制定变更方案。 | [8.4 在线 DDL 并发](https://dev.mysql.com/doc/refman/8.4/en/innodb-online-ddl-performance.html)、[8.4 在线 DDL 限制](https://dev.mysql.com/doc/refman/8.4/en/innodb-online-ddl-limitations.html)；2026-11-27 |
| 自增计数 | 8.0+ InnoDB 自增计数持久化至 redo/数据字典；不保证连续，也不等同于任何宕机都绝不重用已分配值。8.0/8.4 默认 `innodb_autoinc_lock_mode=2`；评估并发写入时同时检查复制格式，不能把模式 2 套到要求确定执行顺序的 SBR。 | [8.0 AUTO_INCREMENT](https://dev.mysql.com/doc/refman/8.0/en/innodb-auto-increment-handling.html)、[8.4 AUTO_INCREMENT](https://dev.mysql.com/doc/refman/8.4/en/innodb-auto-increment-handling.html)；2026-11-27 |
| 分区限制 | 8.4 中，分区 InnoDB 表不支持外键；所有唯一键必须包含分区表达式使用的全部列。先验证查询能否分区裁剪及约束可行性，不能只按表行数决定分区。 | [8.4 分区限制](https://dev.mysql.com/doc/refman/8.4/en/partitioning-limitations.html)、[分区与唯一键](https://dev.mysql.com/doc/refman/8.4/en/partitioning-limitations-partitioning-keys-unique-keys.html)；2026-11-27 |
| 授权刷新 | 正规 `GRANT` / `REVOKE` 后不必追加 `FLUSH PRIVILEGES`。不要直接修改授权表作为常规管理方式；已连接会话何时感知变化取决于权限类别。 | [8.4 权限变化生效](https://dev.mysql.com/doc/refman/8.4/en/privilege-changes.html)；2026-11-27 |

## 临时表与内存

| 主题 | 版本事实与使用规则 | 官方来源 / 核验日期 |
| --- | --- | --- |
| 内部临时表引擎 | MySQL 8.x 默认内存内部临时表使用 TempTable，不能照搬旧课“全部使用 MEMORY”的推论。TempTable 从 8.0.13 支持 BLOB；8.0.16 起磁盘内部临时表只使用 InnoDB。用户显式创建的 `TEMPORARY TABLE`、MEMORY 表与内部临时表分别判断。 | [8.0 内部临时表](https://dev.mysql.com/doc/refman/8.0/en/internal-temporary-tables.html)；2026-11-27 |
| TempTable 大小边界 | 从 8.0.28 起，`tmp_table_size` 限制单个 TempTable 内部临时表；`temptable_max_ram` 控制该引擎总体 RAM 预算。不能对所有 TempTable 机械套用 `min(tmp_table_size,max_heap_table_size)`，该组合属于使用 MEMORY 的内部临时表情形。 | [8.0 内部临时表](https://dev.mysql.com/doc/refman/8.0/en/internal-temporary-tables.html)、[8.4 内部临时表](https://dev.mysql.com/doc/refman/8.4/en/internal-temporary-tables.html)；2026-11-27 |
| 8.4 默认内存预算 | 8.4 未显式配置时，`temptable_max_ram` 按可用总内存 3% 计算，最小 1 GiB、最大 4 GiB；`temptable_use_mmap=OFF`、`temptable_max_mmap=0`。此 RAM 预算不包含每线程本地内存块，不可当作进程临时表相关内存的严格总上限。 | [8.4 内部临时表](https://dev.mysql.com/doc/refman/8.4/en/internal-temporary-tables.html)；2026-11-27 |

## 复制与读写分离

| 主题 | 版本事实与使用规则 | 官方来源 / 核验日期 |
| --- | --- | --- |
| 复制延迟指标 | 8.4 使用 `SHOW REPLICA STATUS` 等实际支持的接口。`Seconds_Behind_Source=0` 不保证追上主库：网络延迟、receiver 状态和并行应用都会影响解释。联合检查 receiver/applier、错误和已执行 GTID；不要将零延迟指标当作强一致读凭证。 | [8.4 SHOW REPLICA STATUS](https://dev.mysql.com/doc/refman/8.4/en/show-replica-status.html)、[复制状态检查](https://dev.mysql.com/doc/refman/8.4/en/replication-administration-status.html)；2026-11-27 |
| 半同步边界 | 半同步 ACK 表明事务事件已在确认副本的 relay log 落盘，不表明该副本已应用、也不代表所有副本收到；超时可退回异步。检查实际工作状态、等待点和确认副本，不能只凭配置开启就承诺零丢失或读到最新值。 | [8.4 半同步复制](https://dev.mysql.com/doc/refman/8.4/en/replication-semisync.html)；2026-11-27 |
| GTID 等待读 | `WAIT_FOR_EXECUTED_GTID_SET` 等待给定事务在当前服务器执行；默认 `timeout=0` 是无限等待。指定有限超时，区分返回 0、返回 1 和错误；超时按业务选择读主库或明确失败。应用还需保证后续读取使用已追上目标 GTID 的副本，并避免沿用更早建立的 RR 旧快照。 | [8.4 GTID 函数](https://dev.mysql.com/doc/refman/8.4/en/gtid-functions.html)、[一致性读快照](https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html)；2026-11-27 |

## 补充版本与语义校核

| 主题 | 使用规则 | 官方来源 / 核验日期 |
| --- | --- | --- |
| 索引前缀单位 | CHAR/VARCHAR/TEXT 的前缀长度按字符解释，BINARY/VARBINARY/BLOB 按字节；底层索引长度上限仍以字节计算，需结合字符集、引擎和行格式。 | [8.4 CREATE INDEX](https://dev.mysql.com/doc/refman/8.4/en/create-index.html)；2026-11-27 |
| 省略联合索引首列 | 不写“省略首列就绝不使用索引”。区分覆盖/全索引扫描与定位；Skip Scan 有特定查询与索引条件，需要用实际计划确认。 | [8.4 范围与 Skip Scan](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)；2026-11-27 |
| redo 容量 | 8.0.30 起使用 innodb_redo_log_capacity 管理容量；8.0 的兼容配置和8.4的参数可用性分别核实。不要沿用旧版改日志文件个数、删除文件或停库的操作模板。 | [8.0 Redo Log](https://dev.mysql.com/doc/refman/8.0/en/innodb-redo-log.html)、[8.4 InnoDB 参数](https://dev.mysql.com/doc/refman/8.4/en/innodb-parameters.html)；2026-11-27 |

## 应用方式

把上表作为选择诊断语句和审查优化方案的入口。遇到未覆盖的小版本差异、云厂商实现、权限错误或不支持的列时，查目标版本官方文档并缩小查询；保留“未取得证据”状态，不把缺失指标记为零，也不猜测生产默认值。该表不代表任何目标数据库已通过运行验证。
