# TiDB 诊断适配器

核验日期：2026-11-27。官方文档基线为当天 `stable` 页面明确显示的 TiDB Self-Managed v8.5；云产品差异以页面注记为准。已核验文档，未连接实库。`stable` 会变化，执行前须对照目标版本/补丁，不能将此文件视为全部版本的实测认证。

## 1. 识别实际部署

先读 [项目与接口范围](project-fit.md)。记录服务端完整版本、构建、发行版、事务模式、隔离和应用连接入口。以下是只读版本探针：

```sql
SELECT TIDB_VERSION();
```

它只说明当前连接的 TiDB 服务端；自管部署再从已有清单或获准的 `information_schema.CLUSTER_INFO` 确认各 TiDB/TiKV/PD 及实际存在的 TiFlash 组件版本、拓扑。云服务先确认产品形态和提供的观测入口，Serverless/Starter/Essential 不应强套自管节点和主机脚本；CLUSTER_INFO 在部分云形态不可用。[版本函数](https://docs.pingcap.com/tidb/stable/tidb-functions/)、[拓扑视图](https://docs.pingcap.com/tidb/stable/information-schema-cluster-info/)

MySQL 协议兼容不等于 InnoDB；不用 MySQL Buffer Pool、锁表或 Performance Schema 查询推断 TiDB 内部状态。

## 2. 复用观测并注明覆盖范围

先核对目标版本的表/列、当前权限和实际采集配置，不自动开启监控或授予权限：

| 入口 | 必须记录的边界 |
| --- | --- |
| `information_schema.STATEMENTS_SUMMARY` / HISTORY | 自 v4.0.0-rc.1 提供；单 TiDB 节点。检查 `tidb_enable_stmt_summary`、刷新窗口、历史保留、淘汰/重启。时长字段为 ns。CLUSTER 变体须保留 INSTANCE，不能重复加总。 |
| `SLOW_QUERY` / `CLUSTER_SLOW_QUERY` | 源于慢日志，分别为当前节点/集群。检查开关、阈值/规则、文件保留、账号可见范围和查询时间窗；日志时长为秒，不能与 summary 单位混用。 |
| `TIDB_TRX` / `CLUSTER_TIDB_TRX` | 当前节点/集群的运行事务。无 PROCESS 只能看当前用户事务；不包含 TiDB 内部事务。 |
| `DATA_LOCK_WAITS` | 当前 TiKV 锁等待；要求 PROCESS。查询会向各 TiKV 取信息，即使有 WHERE 也可能全节点采集，各节点不是同一时刻快照。 |

云 Starter/Essential 的 summary、慢查询等表存在不可用限制，应使用该产品实际提供的入口。未启用、无权限、空样本、淘汰和不支持均须区分，不据此判定“没有慢 SQL/锁等待”。来源：[summary](https://docs.pingcap.com/tidb/stable/statement-summary-tables/)、[慢日志](https://docs.pingcap.com/tidb/stable/identify-slow-queries/)、[云可用性](https://docs.pingcap.com/tidbcloud/information-schema/)、[事务视图](https://docs.pingcap.com/tidb/stable/information-schema-tidb-trx/)、[锁等待视图](https://docs.pingcap.com/tidb/stable/information-schema-data-lock-waits/)。

仅在该表可用、权限/采样开销已确认时按目标事务取证；`?` 由驱动绑定实际事务 ID，LIMIT 不保证消除内部采集成本：

```sql
SELECT ID, START_TIME, STATE, SESSION_ID, CURRENT_SQL_DIGEST
FROM information_schema.TIDB_TRX
WHERE ID = ? LIMIT 1;
```

锁视图从 v5.1 引入，具体覆盖随版本核验。`LockWaiting` 状态自身不能证明被其他事务阻塞，应结合持锁者、等待链和时间。乐观事务的等待记录可能缺少 SQL_DIGEST；digest 文本依赖 summary，缺失不能补零或猜测 SQL。[锁冲突诊断](https://docs.pingcap.com/tidb/stable/troubleshoot-lock-conflicts/)

## 3. 区分解释计划与执行

普通 `EXPLAIN` 不执行目标 SQL；`EXPLAIN ANALYZE` 会执行，DML 也会正常修改数据。先复用现有计划；只有既有授权及环境允许时才执行，写语句不可伪装为只读取证。对照参数、统计和缓存条件读取 `estRows`/`actRows`；后者是算子输出行数，不能一律当作扫描行数。算子 time 包含子算子且并行工作可能重叠，不能逐项相加得请求耗时。[执行语义](https://docs.pingcap.com/tidb/stable/sql-statement-explain-analyze/)

`root` 表示在 TiDB 执行，`cop[tikv]` 在 TiKV；使用 TiFlash 时按实际计划另查 MPP。检查范围、回表、过滤下推、cop tasks、扫描键数、RPC、backoff、锁与提交等待；结合热点参数和资源数据解释，不能仅凭 root 或 RPC 数多判慢。`stats:pseudo`/估计偏差只是统计问题线索，不自动执行 ANALYZE。[计划字段](https://docs.pingcap.com/tidb/stable/explain-overview/)、[运行统计](https://docs.pingcap.com/tidb/stable/sql-statement-explain-analyze/)

## 4. 最小改动与验证

优先修复接口查询放大、访问路径、批量边界、长事务与重试幂等。分布式部署不意味着需要扩容；不因表行数直接改分区、引入 TiFlash、改事务模式或放宽一致性。保持接口输入输出、原子性与完成时机，以相同负载比较延迟分布、吞吐、错误、扫描/返回量和相关资源；未实测收益明确标注。

接口总耗时还应区分连接池等待、应用计算、数据库执行和结果传输。汇总时保留节点、时间窗、SQL/计划指纹和参数分布，不把单次慢查询当作整体容量结论。缺少数据库访问时，继续完成代码审查及定点取证方案，不要求项目先搭建完整监控平台。
