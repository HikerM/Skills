# 离线请求与 SQL 轨迹格式

本工具用于识别每次请求的 SQL 数量、语句耗时分布和重复执行候选。它只读取本地 JSONL，不连接数据库，不执行 SQL，也不读取凭据。优先用完整、脱敏的一个采集窗口；若有丢失、抽样或重试记录，应在分析结论中单独说明。脚本无法判断采集是否完整。

## 输入约定

文件使用 UTF-8，每行一个 JSON 对象。允许文件开头有 BOM，忽略空白行。无有效记录的文件报数据缺失。`request` 和 `query` 记录可交错、乱序，同一请求的 `request` 记录最多一条。

| 字段 | 适用记录 | 要求 |
|---|---|---|
| `type` | 全部 | 必填，只能为 `request` 或 `query` |
| `request_id` | 全部 | 必填，非空字符串；同一请求共享标识，不同请求不能复用 |
| `operation` | 全部 | 可选，非空字符串；同一请求中已提供的值必须一致 |
| `elapsed_ms` | `request` | 可选，有限非负数，表示实际采集的请求总耗时 |
| `duration_ms` | `query` | 必填，有限非负数，表示该语句实际采集耗时 |
| `fingerprint` | `query` | 必填，非空字符串；调用方已经脱敏并规范化的 SQL 指纹或稳定指纹标识 |
| `rows_examined` | `query` | 可选，非负整数；未知时省略 |
| `rows_returned` | `query` | 可选，非负整数；未知时省略 |

可选字段一旦提供就必须符合类型，不能用 `null`、布尔值、字符串数字、NaN 或 Infinity 代替。行数字段不接受 `1.0`。未列出的字段不参与分析、不会原样输出，但仍须是有效 JSON；不要在输入里添加 SQL 原文、绑定参数、密码或个人信息。

`request_id` 应为无业务含义的追踪标识。`operation` 应为静态路由模板，例如 `POST /attempts/{attempt_id}/submit`，不要使用带用户编号、原始 URL 查询串或参数值的实际路径。指纹相等按传入字符串精确比较；采集端应统一空白、大小写策略、占位符及可变 `IN` 列表表示。脚本不会猜测 SQL 语义或重新脱敏。

## 执行

在技能目录下执行：

```bash
python3 scripts/analyze_query_trace.py assets/query-trace-example.jsonl
python3 scripts/analyze_query_trace.py /path/to/trace.jsonl --output /path/to/report.json
```

成功退出码为 `0`，标准输出只有 JSON。指定 `--output` 时另外保存相同 JSON，仍在标准输出输出报表；目标目录需预先存在，已存在的输出文件会被替换。不能把输出设为输入本身。输入数据错误以固定说明和物理行号写入标准错误，退出码为 `2`，不输出部分报表或原始输入。文件访问或输出写入失败同样退出 `2`。`--help` 是命令帮助，不是数据分析输出。

## 输出与解释

- `summary` 为整体汇总，`requests` 为逐请求统计，`by_operation` 按 `operation` 汇总。未提供 operation 的请求归入摘要为 `null` 的组。
- 请求标识、operation 和 SQL 指纹都只展示 SHA-256 的前 12 位，字段分别为 `request_id_sha256_12`、`operation_sha256_12`、`fingerprint_sha256_12`。脚本用摘要关联记录，不回显这些输入字符串。摘要不是加密或访问控制，输入仍应提前脱敏。若发现摘要前缀冲突，脚本报错而不合并数据。
- 一个 `query` 记录计一次 SQL，不依据返回行数、`IN` 元素数量或写入批量推断 SQL 次数。如果采集端把一次往返中的多个语句合成一条记录，结果只能表示记录数，应先修正采集粒度。
- `sql_sum_ms` 是所有已记录语句耗时的和。串行时它也不等于请求总耗时；并行或重叠时，它可以大于请求总耗时。它不能直接解释 CPU 时间、数据库独占时间或连接池等待时间，也不能用它与请求耗时相减准确拆分瓶颈。
- `request_elapsed_ms` 只来自 `request.elapsed_ms`。没有 request 记录，或该记录未提供耗时，逐请求字段均为 `null`，不会用 SQL 时间代填。只有 request 记录、没有 query 记录时，SQL 计数为零；这不证明系统没有执行 SQL。
- 分位数同时覆盖 `statement_duration_ms`、`request_elapsed_ms` 和 `query_count_per_request`。使用最近秩算法：已知数值升序排列，取第 `ceil(p × n / 100)` 个值。空样本为 `null`；缺失耗时不当作零，另报 `unknown_count`。不同样本量的 p95/p99 不宜直接比较。
- `repeated_fingerprint_candidates` 只列同一请求内出现两次及以上的相同指纹，附执行次数与 SQL 耗时和。它是重复执行候选，不能直接证明 N+1：还需调用链、循环结构、输入规模增长与查询次数增长关系。重试、分批、分页或合法的多阶段业务也可能重复。
- `rows_examined`、`rows_returned` 的汇总保留已知/未知语句数量，`known_sum` 只累计已提供的值。未知值不会补零。没有任何已知值时，和为 `null`。

分位数需要保留数值样本，内存会随查询记录和请求数量增长。对大文件按完整请求和静态操作划分分析窗口，避免把同一请求拆成两份。工具不会从局部分位数计算全局分位数。

## 示例数据的性质与预期

`assets/query-trace-example.jsonl` 是原创合成数据，只用于理解格式和检验统计，不是压测结果，不证明某种 SQL 改写的性能收益。

| 合成请求 | SQL 记录数 | SQL 耗时和 | 请求实测字段 | 应看到的现象 |
|---|---:|---:|---:|---|
| `demo-repeated` | 4 | 11 ms | 30 ms | 一种指纹重复 3 次，仅列为候选 |
| `demo-batch` | 2 | 11 ms | 30 ms | 模拟集合查询的计数减少，耗时故意保持相同 |
| `demo-parallel` | 2 | 13 ms | 10 ms | SQL 耗时和大于请求耗时仍是有效数据 |
| `demo-missing-request` | 1 | 5 ms | 未提供 | 请求耗时为 null，不纳入耗时分位数 |

整体应有 4 个请求、3 条 request 记录、9 条 query 记录、40 ms SQL 耗时和；语句耗时 p50 为 3 ms，p95/p99 为 9 ms；已知请求耗时 3 个、未知 1 个，p50/p95/p99 均为 30 ms。两个静态 operation 分组的 SQL 记录数分别为 6 和 3。分析真实系统时，应把同一采集窗口的调用链、数据库语句统计和业务输入规模一并核对。
