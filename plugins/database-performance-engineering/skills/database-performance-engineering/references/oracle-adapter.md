# Oracle Database：基础性能诊断适配器

核验日期：2026-11-27。文档基线：Oracle Database 19c 官方文档；尚未连接真实实例验证。其他版本、云服务和发行版必须重新核对，不声称全版本适用。先执行 `project-fit.md`：定位项目中的具体接口、SQL、负载和正确性要求；使用 Oracle 不构成引入 RAC、分区或多库的理由。

## 1. 识别产品与观察范围

取得完整版本、Edition、部署方式与连接目标；19c 可用以下只读入口。`BANNER_FULL`、`VERSION_FULL` 自 18c 引入，旧版本不能照抄。所有 `:参数` 均表示由实际客户端绑定的值，不能拼接用户输入。

```sql
SELECT banner_full FROM v$version;
SELECT instance_name, version_full, edition, parallel FROM v$instance;
SELECT SYS_CONTEXT('USERENV', 'CON_NAME') AS con_name,
       SYS_CONTEXT('USERENV', 'CON_ID') AS con_id
FROM dual;
```

区分非 CDB、CDB 根容器、具体 PDB；记录服务名、实例和采样时间。`V$` 是实例范围；RAC 的 `GV$` 增加 `INST_ID`，仍受权限和容器可见性限制，不能把一个 PDB 或实例的结果当成全库。查看不到不等于不存在，不为扩大可见性自动授予角色。

官方依据：[V$VERSION](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/V-VERSION.html)、[V$INSTANCE](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/V-INSTANCE.html)、[SYS_CONTEXT](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/SYS_CONTEXT.html)、[19c Database Reference，GV$ Views](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/database-reference.pdf)。

## 2. 先确认诊断工具的授权边界

按实际版本、Edition、云部署及组织已有授权确认可用功能。19c 文档将 AWR、ASH、ADDM 的相关入口列入 Diagnostics Pack；实时 SQL/PLSQL Monitoring 属于 Tuning Pack，后者还要求 Diagnostics Pack。不要默认运行 AWR/ASH 报表、查询 `V$ACTIVE_SESSION_HISTORY` 或使用 SQL Monitor。`CONTROL_MANAGEMENT_PACK_ACCESS` 表示功能开关，不能证明拥有许可证；云套餐包含情况也不能外推到本地部署。

授权未知时，优先使用已获查询权限的当前 `V$SESSION`、`V$SQL`、`V$SQL_PLAN` 与 `DISPLAY_CURSOR` 等基础入口，并标出无法取得的历史证据。SQL 查询权限与商业许可是两件事。

官方依据：[19c Licensing Information](https://docs.oracle.com/en/database/oracle/oracle-database/19/dblic/Licensing-Information.html)、[Monitoring Database Operations](https://docs.oracle.com/en/database/oracle/oracle-database/19/tgsql/monitoring-database-operations.html)。

## 3. 从目标请求定位等待与阻塞

先利用请求追踪、连接信息定位会话，按已知会话采样，避免持续全库轮询和导出所有 SQL 文本。

```sql
SELECT sid, serial#, con_id, status, sql_id, sql_child_number,
       state, event, wait_class, blocking_session_status,
       blocking_instance, blocking_session
FROM v$session
WHERE sid = :sid AND serial# = :serial_number;
```

只有 `BLOCKING_SESSION_STATUS='VALID'` 时才按阻塞实例与会话继续追踪。RAC 查询改用 `GV$SESSION`，输出并限定 `INST_ID`；会话复用还须核对 `SERIAL#`。等待事件结合 `STATE` 解读，非等待状态可能显示上次等待。根阻塞者可能空闲但事务未结束，不能只筛 ACTIVE 会话。当前 SQL、最后 SQL 与造成阻塞的语句也不必相同。没有当前等待不能排除已经结束的故障。默认不杀会话、不提交他人事务。

官方依据：[V$SESSION 的状态、SQL_CHILD_NUMBER、阻塞列及 CON_ID](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/V-SESSION.html)。

## 4. 缓存计划与实际统计分开判断

在正确实例、容器中，显式指定已定位的 SQL_ID 和 child number，读取现存游标计划；不要默认 child 0，也不要依赖“本会话上一条 SQL”。

```sql
SELECT *
FROM TABLE(DBMS_XPLAN.DISPLAY_CURSOR(:sql_id, :child_number, 'TYPICAL'));
```

这读取已加载游标的计划，不会重新执行目标 SQL，也不保证已有实际行数和耗时。仅在运行统计已经收集时使用 `ALLSTATS LAST`；它是该游标最后一次执行的统计，未必对应正在分析的请求。缓存淘汰、权限不足、实例或容器错误都可能导致取不到计划。不要为补数据自动重放 SQL、添加 `gather_plan_statistics`、修改 `STATISTICS_LEVEL` 或刷新统计信息。

`EXPLAIN PLAN` 展示解释时的估计计划，可能因绑定类型和环境差异偏离实际执行；它还会向计划表写入记录，不能标成纯 SELECT。成本值不是实测耗时。权限、估计与实际统计的边界见 [DBMS_XPLAN](https://docs.oracle.com/en/database/oracle/oracle-database/19/arpls/DBMS_XPLAN.html) 和 [解释与显示执行计划](https://docs.oracle.com/en/database/oracle/oracle-database/19/tgsql/generating-and-displaying-execution-plans.html)。

## 5. 以接口行为验证修改

优先检查请求查询次数、绑定参数类型、访问路径、估算偏差、排序及事务持续时间，再决定最小修改。不要把 MySQL 的锁行为、隔离级别或索引建议直接移植。对比同类数据与并发下的接口延迟、数据库耗时、返回结果及事务结果；本模块未验证的具体版本特性、DDL 行为和执行收益必须保留为待核实项。

先把接口耗时拆为获取连接、网络往返、数据库执行和应用处理。没有会话或计划权限时，仍可审核 ORM 生成语句、循环查询、参数类型与事务范围；把需要补采的证据写成针对具体请求的清单，而非要求开放整库权限。单次采样只能描述当时状态，应与故障时间、连接目标及业务输入对应。

每个改动说明依据、预期改善、结果一致性和回退条件。例如减少批量写入的单批大小之前，先确认接口是否要求整批原子提交；改分页必须保留稳定排序和边界条件。索引方案应结合目标查询与写入成本，不仅凭计划中出现全表扫描下结论。报告分别注明官方机制、现场观察和待验证假设；无压测或生产对比时，不填写提升百分比或保证最大承载量。
