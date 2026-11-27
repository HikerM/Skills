# openGauss 基础适配

核验：2026-11-27。基线为 openGauss 6.0.0 企业版文档，必要处对照同版 lite；不宣称该版本最新，未连接实库或验证商用衍生发行版。先按 [项目与接口范围](project-fit.md) 处理实际接口，不因引擎具备集群、列存能力就扩张架构。

## 1. 识别发行物与数据库模式

区分 openGauss 社区发行、商业衍生产品及华为 GaussDB 的具体产品；名称、PG 驱动或 SQL 兼容不构成同一实现的证据。记录完整版本/补丁、企业版或 lite、部署和节点角色、兼容插件、目标表定义及观测权限。

```sql
SELECT version();
SHOW sql_compatibility;
```

来源：[版本检查](https://docs.opengauss.org/zh/docs/6.0.0/docs/DatabaseOMGuide/例行维护.html)、[兼容参数](https://docs.opengauss.org/zh/docs/6.0.0/docs/DatabaseReference/平台和客户端兼容性.html)。

基线页面列 A/B/C/PG/D 兼容方向，`sql_compatibility` 由建库选项确定，只读核实；不要把模式当性能调节开关。A/B/PG 均不证明 Oracle/MySQL/PostgreSQL 的实现和默认值可直接沿用；另核验兼容插件版本、类型转换、空串/NULL 和事务语义。优化器能力、隔离行为与特性开关按目标发行版重核，不套 PG15 默认值。

## 2. 会话、锁与等待

先建立请求到 SQL 的关联，区分连接池等待、数据库执行、结果传输及每请求查询次数。基线只读初查示例：

```sql
SELECT pid, sessionid, datname, usename, state, waiting,
       xact_start, query_start
FROM pg_stat_activity
WHERE state <> 'idle'
ORDER BY xact_start NULLS LAST
LIMIT 20;
```

此处 `pid` 是后台线程 ID，`sessionid` 是会话 ID；`waiting` 表示锁等待，不能替换成 PG 的 `wait_event_type`。普通用户对其他账户的状态可能不可见，`track_activities` 关闭时也影响观测。先限定目标库/用户再采样，空值不能补零。来源：[PG_STAT_ACTIVITY](https://docs.opengauss.org/zh/docs/6.0.0/docs/DatabaseReference/PG_STAT_ACTIVITY.html)。

进一步用 `pg_thread_wait_status` 的 `wait_status`、`wait_event`、`block_sessionid` 分析线程等待；用 `pg_locks` 的 `sessionid`、`pid`、锁对象、`mode`、`granted` 核对持锁/等锁现场。不要未经核实搬用 `pg_blocking_pids` 或忽略线程池与并行线程的关联。来源：[线程等待](https://docs.opengauss.org/zh/docs/6.0.0/docs/DatabaseReference/PG_THREAD_WAIT_STATUS.html)、[PG_LOCKS](https://docs.opengauss.org/zh/docs/6.0.0/docs/DatabaseReference/PG_LOCKS.html)。

## 3. 历史语句与 WLM 能力

`statement_history` 在本基线要求 sysadmin，并须在 postgres 库查看；记录受采集级别、慢 SQL 阈值及保留范围约束。企业版文档的 `enable_stmt_track` 默认为 on，lite 为 off，因此必须读取实际配置。部分存储过程内部 SQL 字段不支持，不能把无意义值当测量。优先使用已有记录并限制时间/行数，不自动开启全量跟踪。来源：[企业版 STATEMENT_HISTORY](https://docs.opengauss.org/zh/docs/6.0.0/docs/DatabaseReference/STATEMENT_HISTORY.html)、[lite 对照](https://docs.opengauss.org/zh/docs/6.0.0-lite/docs/DatabaseReference/STATEMENT_HISTORY.html)。

WLM 可从 `gs_wlm_session_statistics` 检查正在执行作业的资源证据，本基线要求 sysadmin。先核验 `enable_resource_track`、`resource_track_level`、代价门槛及归档开关；提高采样频率有成本，未被采集不等于没有资源消耗。来源：[WLM 视图](https://docs.opengauss.org/zh/docs/6.0.0/docs/DatabaseReference/GS_WLM_SESSION_STATISTICS.html)、[负载管理参数](https://docs.opengauss.org/zh/docs/6.0.0/docs/DatabaseReference/负载管理.html)。

## 4. 计划、存储与最小改动

普通 `EXPLAIN` 检查估算与访问路径，`EXPLAIN ANALYZE` 会真实执行 SQL；不能把回滚包装当作零副作用观测。基线单机不支持部分分布式计划选项，须按实际能力选项。来源：[EXPLAIN](https://docs.opengauss.org/zh/docs/6.0.0/docs/SQLReference/EXPLAIN.html)。

从实际表定义确认行存/列存及 Ustore/Astore 等存储属性，再分析索引、更新、统计与维护；不得因“大数据”就建议转列存。来源：[表属性](https://docs.opengauss.org/zh/docs/6.0.0/docs/SQLReference/CREATE-TABLE.html)、[存储模型](https://docs.opengauss.org/zh/docs/6.0.0/docs/DeveloperGuide/规划存储模型.html)。

围绕一条真实接口检查扫描和返回量是否随输入线性扩大、关联是否重复读取、排序是否与分页条件匹配。参数倾斜时分别保存快慢样本，不用单次计划代表全部请求。若怀疑统计信息失准，先取得数据变更与已有统计记录；若怀疑资源争用，按同一时间窗口对齐 CPU、I/O、等待和请求量，不能仅因某项数值高就修改配置。

事务分支先核实自动提交、事务边界、隔离设置和应用重试范围。检查连接复用是否带入未结束事务、异常后是否可靠清理；发生冲突或死锁时关联持锁顺序和访问路径。任何改写都保持唯一性、幂等、顺序与返回完成时机，不能把全事务重试随意缩成单条语句重试，也不能把提交等待直接归因于 SQL 执行。

优先修复 N+1、参数类型、访问路径与长事务。采集开关、授权、扩展安装、ANALYZE/VACUUM、索引和资源池修改不作为默认诊断步骤；结合已有授权和真实风险实施。验证同一接口的结果、原子性、租户过滤、SQL 工作量与耗时。无实库访问时交付审查结论和最小补证项，不声称性能提升已验证。
