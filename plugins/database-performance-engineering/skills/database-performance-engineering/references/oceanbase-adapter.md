# OceanBase 诊断适配器

核验日期：2026-11-27。基础工作流以 OceanBase 分布式版 V4.3.5 LTS 官方文档为基线；版本探针另核对 V4.3.3，审计租户边界另核对 V4.1.0。已完成文档核验，未连接实库；不承诺全部 BP、Hotfix、集中式版或云产品行为相同。

## 1. 先识别业务租户与产品

先按 [项目与接口范围](project-fit.md) 明确受影响操作。记录完整产品/发行版、服务端构建和补丁、部署形态、租户名/ID、MySQL 或 Oracle 模式、应用实际连接入口及 ODP 路由。驱动、协议握手字符串和一个节点的版本不能代表整个部署。结合部署清单补全版本，不能假定所有节点、所有租户一致。

以下仅为对应模式的只读探针，不批量跨租户执行：

```sql
-- MySQL 模式
SELECT VERSION();
SHOW VARIABLES LIKE 'ob_compatibility_mode';
SHOW VARIABLES LIKE 'ob_enable_sql_audit';

-- Oracle 模式，单独执行
SELECT BANNER FROM V$VERSION;
```

来源：[版本识别（V4.3.3）](https://en.oceanbase.com/docs/common-oceanbase-database-10000000001714459)、[租户模式（覆盖 V4.3.x）](https://www.oceanbase.com/knowledge-base/oceanbase-database-1000000003265120)。MySQL 兼容不能作为套用 InnoDB 锁、Buffer Pool 或 Performance Schema 脚本的依据；部分兼容视图只保留表结构。Oracle 模式也不是 Oracle 原厂实例。[系统视图基线](https://www.oceanbase.com/docs/common-oceanbase-database-cn-1000000002013005)

## 2. 先复用已有审计，再限定采样

核对账号可查询的视图、租户和节点范围。`V$OB_SQL_AUDIT` 针对当前节点，`GV$OB_SQL_AUDIT` 覆盖各节点；普通租户不能据此看到其他租户，sys 租户的可见范围也不能冒充应用范围。MySQL 模式使用 `oceanbase.GV$OB_SQL_AUDIT`，Oracle 模式使用 `SYS.GV$OB_SQL_AUDIT`，分页、函数和权限需分别核验。[范围说明](https://en.oceanbase.com/docs/common-oceanbase-database-10000000000872021)、[两种模式的取证入口](https://www.oceanbase.com/docs/common-oceanbase-database-cn-1000000002979681)

审计受集群参数 `enable_sql_audit` 与租户变量 `ob_enable_sql_audit` 共同控制；只检查既有配置，不自动开启、关闭或增大缓存。按目标版本确认 `ob_sql_audit_percentage`、内存与淘汰情况；权限不足、未采集或记录已淘汰都应标为“不可观测”。跨节点扫描和排序也有开销，限制窗口、SQL_ID、返回量及查询频率。[租户开关及权限](https://en.oceanbase.com/docs/common-oceanbase-database-10000000001972238)、[集群配置检查](https://www.oceanbase.com/docs/common-oceanbase-database-cn-1000000002012856)、[审计内存与淘汰（集中式 V4.3.5，额度不得外推）](https://www.oceanbase.com/docs/common-oceanbase-database-standalone-1000000003577868)

MySQL 模式的定点模板；`?` 由驱动绑定实际租户 ID、SQL_ID 和起止微秒时间戳，先确认字段存在，20 仅是样本上限：

```sql
SELECT TENANT_ID, SVR_IP, SQL_ID, PLAN_TYPE,
       REQUEST_TIME, ELAPSED_TIME
FROM oceanbase.GV$OB_SQL_AUDIT
WHERE TENANT_ID = ? AND SQL_ID = ?
  AND REQUEST_TIME >= ? AND REQUEST_TIME < ?
ORDER BY REQUEST_TIME DESC
LIMIT 20;
```

以应用 trace/请求窗口关联 SQL 与节点，再按需补执行、排队、等待、返回行数；核对单位和内部 RPC 标识，防止同一请求重复累计。不能将 `EXECUTE_TIME` 直接当纯 CPU 时间。[SQL 诊断指南](https://www.oceanbase.com/docs/common-oceanbase-database-cn-1000000002013325)

## 3. 分开解释三类计划证据

`EXPLAIN` 给出本次优化得到的计划；计划缓存视图展示缓存中的计划及统计，不能保证与当前参数重新解释相同。先由 `GV$OB_PLAN_CACHE_PLAN_STAT` 定位，再按租户、节点/IP/端口、PLAN_ID 定点读取 `GV$OB_PLAN_CACHE_PLAN_EXPLAIN`。其中 ROWS、COST 是估计值，不是算子实测耗时；缓存累计统计也不是本次接口耗时。实际执行证据来自已采集的审计、trace 或目标版本支持的监控。记录其采样条件，不为获得计划自动重放写 SQL。[缓存视图及估计字段](https://www.oceanbase.com/docs/common-oceanbase-database-cn-1000000002015078)、[计划管理](https://oceanbase.github.io/docs/user_manual/quick_starts/en-US/chapter_07_diagnosis_and_tuning/management_execution_plan)

## 4. 从接口工作量解释分布式代价

先检查 N+1、结果范围、索引/分区裁剪、参数类型和热点值，再对照 SQL 路由、分区 Leader、跨节点 RPC、排队、锁与提交等待。相同 SQL_ID 的不同参数可能负载悬殊；Local/Remote/Distributed 计划标签不能单独证明事务瓶颈。先修复访问路径、重复往返和长事务；只有证据或业务要求支持时才讨论分区、路由策略和资源调整。[分布式事务](https://www.oceanbase.com/docs/common-oceanbase-database-cn-1000000002013324)

验证保持原子性、租户隔离和接口成功语义，对比相同参数分布与负载下的请求耗时、错误率及数据库工作量。已有分布式引擎不构成扩容或改变分区的理由；没有实测就只报告假设和下一步最小验证。

报告把接口、SQL_ID、租户、节点和时间窗对应起来，注明资料来自应用、审计还是计划缓存。没有算子实时统计时，可继续审查 SQL 和索引候选，但必须保留“计划选择原因尚待验证”，不能把样例返回或官方案例当作当前项目的性能证据。
