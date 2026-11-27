# 达梦 DM8：基础性能诊断适配器

核验日期：2026-11-27。基线：达梦公开 DM8 产品手册与运维文档；官网为持续更新文档，不代表每个 DM8 构建都相同。以下 SQL 已按官方字段核对，未在真实实例执行。先读 `project-fit.md`，围绕现有项目、接口和真实负载诊断，不因国产数据库或表行数直接引入分布式架构。

## 1. 识别具体构建、拓扑与兼容设置

至少记录产品、完整 build、服务器与客户端/驱动版本、连接目标、普通实例/DSC/MPP/读写分离拓扑及所在节点。`DM8` 或“兼容 Oracle”不足以确定实现。以下入口只读取版本与配置；旧构建缺列时查对应安装包手册，不猜替代列。

```sql
SELECT banner FROM v$version;
SELECT instance_name, svr_version, build_version, mode$, dsc_role
FROM v$instance;
SELECT para_name, para_value, sess_value, file_value
FROM v$dm_ini
WHERE para_name IN ('COMPATIBLE_MODE', 'CASE_COMPATIBLE_MODE',
                    'ENABLE_MONITOR', 'MONITOR_SQL_EXEC',
                    'ENABLE_MONITOR_DMSQL');
```

系统值、会话值与文件值可能不同；不能把配置文件值当作当前有效值。另核对建库时大小写敏感、字符集与标识符规则。`COMPATIBLE_MODE=2` 是 Oracle 兼容设置，但调整可能改变存储或操作结果，禁止为“兼容”自动修改。实例视图不能独自证明整个集群拓扑；`GV$` 的存在、覆盖节点及字段也必须按具体构建与部署核对，不能套用 Oracle 的 `INST_ID`。

官方依据：[动态管理和性能视图](https://eco.dameng.com/document/dm/zh-cn/pm/dynamic-management.html)、[附录 2：V$INSTANCE/V$DM_INI](https://eco.dameng.com/document/dm/zh-cn/pm/dm8-admin-manual-appendix2.html)、[从 Oracle 移植到 DM](https://eco.dameng.com/document/dm/zh-cn/start/oracle_dm)。

## 2. 先查实际字段，再追事务等待

先用当前账户可见的数据字典或客户端元数据确认视图与列；例如针对性查询 `ALL_TAB_COLUMNS` 的 `TABLE_NAME`、`COLUMN_NAME`。查不到可能是名称解析或权限问题，不能直接认定版本不支持。下面的绑定占位符由实际驱动适配；会话、事务 ID 来自当前目标请求，不全库采集文本。

```sql
SELECT sess_id, sess_seq, state, trx_id
FROM v$sessions
WHERE sess_id = :sess_id;

SELECT id, wait_for_id, wait_time
FROM v$trxwait
WHERE id = :trx_id;
```

`TRX_ID=0` 表示事务未开始或已结束，不用它查找阻塞者。取得非零事务后，沿 `ID → WAIT_FOR_ID` 追踪，再按被等待事务的 TRX_ID 查会话；记录节点、时间与会话序列。`WAIT_TIME` 在该视图中的单位是毫秒。阻塞者可能 IDLE，不能只看 ACTIVE；PENDING 还可能是并发事务限流。`V$LOCK` 可进一步检查 TRX_ID、LTYPE、LMODE、BLOCKED、TABLE_ID；其中 BLOCKED=1 表示该锁正在等待获取，不能反读成“它已经持锁并阻塞别人”。

`V$SESSIONS.SQL_TEXT` 可能是当前或最近语句且只保存前 1000 字符，不能单凭它认定阻塞根因。无记录可能是等待已结束、采样未覆盖或节点错误；不默认杀会话。

官方依据：[附录 2：V$SESSIONS/V$TRXWAIT/V$LOCK](https://eco.dameng.com/document/dm/zh-cn/pm/dm8-admin-manual-appendix2.html)、[SQL 类故障](https://eco.dameng.com/document/dm/zh-cn/ops/troubleshooting-sql.html)、[字典字段查询示例](https://eco.dameng.com/document/dm/zh-cn/sql-dev/dmpl-sql-set.html)。

## 3. 区分估计计划、实际执行与监控状态

DM 的 `EXPLAIN <SQL语句>` 生成计划，不实际执行目标语句；要求目标 DML 的相应权限。先看已有计划、真实参数类型与接口追踪，再核对扫描量、连接、排序和索引选择。估计计划不能证明请求已按此路径执行，也不能当实测耗时。

DIsql 的 `SET AUTOTRACE TRACE`、`TRACEONLY` 会执行提交给它的语句；TRACEONLY 省略查询结果输出，不省略执行。相关监控信息依赖 ENABLE_MONITOR、MONITOR_SQL_EXEC、ENABLE_MONITOR_DMSQL 等条件。不得为取得实际计划自动重放写 SQL、开启全局监控、清理计划缓存或刷新统计。优先读取已启用的现存证据；缓存和历史视图的列、保留范围、开关与额外开销按实际 build 文档确认，缺失不能解释成“SQL 没执行过”。

官方依据：[EXPLAIN 语法](https://eco.dameng.com/document/dm/zh-cn/pm/check-phrases.html)、[DIsql AUTOTRACE 的执行与监控条件](https://eco.dameng.com/document/dm/zh-cn/pm/environment-variable-settings)。

DM 自身也提供 AWR/`DBMS_WORKLOAD_REPOSITORY`，不能因它不是 Oracle 就断言没有 AWR。按达梦目标 build 与部署核对其接口；当前官方文档说明默认关闭，初始化会创建包和相应表空间。因此优先使用已存在且有权限的记录，不直接套 Oracle 脚本，也不为排查自动初始化或开启快照。官方依据：[达梦 DBMS_WORKLOAD_REPOSITORY](https://eco.dameng.com/document/dm/zh-cn/pm/dbms_workload-package)。

## 4. 应用适配与验证

Oracle 兼容不代表系统视图、优化器、锁或运行统计相同；不得直接执行 Oracle 诊断脚本。检查 PHP/其他驱动的参数绑定、整数与字符串转换、日期/时间类型、自动提交、批处理和连接复用。迁移时结合实际模式验证空字符串/NULL、大小写及带引号标识符、分页语法与稳定排序，再比较结果和性能。保留接口返回、同步完成与事务原子性要求；批次大小、连接池和索引数量均由证据决定。尚未核实的构建差异、专用集群诊断和参数收益标为未知，并回到对应官方手册；不填造经验阈值。

将连接等待、往返次数、数据库执行和应用处理分别计时；小项目先查循环查询、重复读取、缺失索引或长事务。大表也要同时看行宽、数据分布、过滤范围与访问频率，不能仅凭总行数决定分区或分库。缺少实库时输出可审核的 SQL/代码修改与最小验证步骤，明确尚未测量收益。上线对比应保持输入、结果和负载可比，记录出错与回退条件。

官方依据：[Oracle 到 DM 的兼容差异与迁移检查](https://eco.dameng.com/document/dm/zh-cn/start/oracle_dm)、[DM8 官方产品手册入口](https://eco.dameng.com/document/dm/zh-cn/pm/index.html)。
