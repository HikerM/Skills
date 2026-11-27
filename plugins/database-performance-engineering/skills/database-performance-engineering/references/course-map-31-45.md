# 《MySQL 实战 45 讲》31–45 讲覆盖映射

作者：林晓斌。读取日期：2026-11-27。下表 15 篇均已逐篇读取授权浏览器返回的完整正文；覆盖不代表原图逐图验证、音频收听或实库复现。AI 思维导图不作为证据。仅保留来源索引和原创工程用途，不保存课程原文或原代码。工程规则见 [运维与关联查询](mysql-operations-and-joins.md)。

| 章号 | 原标题 | 来源 URL | 工程用途 | 覆盖 |
| --- | --- | --- | --- | --- |
| 31 | 误删数据后除了跑路，还能怎么办？ | [原文](https://time.geekbang.org/column/article/78658) | 按误删类型、备份与日志链规划隔离恢复及回填验证 | 正文已读 |
| 32 | 为什么还有kill不掉的语句？ | [原文](https://time.geekbang.org/column/article/79026) | 区分取消请求、连接结束、回滚与资源清理 | 正文已读 |
| 33 | 我查这么多数据，会不会把数据库内存打爆？ | [原文](https://time.geekbang.org/column/article/79407) | 分析流式发送、消费端背压、内存与缓存污染 | 正文已读 |
| 34 | 到底可不可以使用join？ | [原文](https://time.geekbang.org/column/article/79700) | 按过滤后输入、索引和真实计划评估关联查询 | 正文已读 |
| 35 | join语句怎么优化？ | [原文](https://time.geekbang.org/column/article/80147) | 比较索引、批量访问、临时结果与现代 Hash Join | 正文已读 |
| 36 | 为什么临时表可以重名？ | [原文](https://time.geekbang.org/column/article/80449) | 管理用户临时表的会话归属、清理与复制边界 | 正文已读 |
| 37 | 什么时候会使用内部临时表？ | [原文](https://time.geekbang.org/column/article/80477) | 诊断去重/聚合物化与版本相关临时空间预算 | 正文已读 |
| 38 | 都说InnoDB好，那还要不要使用Memory引擎？ | [原文](https://time.geekbang.org/column/article/80495) | 评估 MEMORY 的持久性、锁粒度、容量和候选场景 | 正文已读 |
| 39 | 自增主键为什么不是连续的？ | [原文](https://time.geekbang.org/column/article/80531) | 区分标识与连续编号，核对锁模式、持久化和复制 | 正文已读 |
| 40 | insert语句的锁为什么这么多？ | [原文](https://time.geekbang.org/column/article/80801) | 分析 INSERT SELECT、唯一冲突和 upsert 竞争 | 正文已读 |
| 41 | 怎么最快地复制一张表？ | [原文](https://time.geekbang.org/column/article/81925) | 选择逻辑/物理复制方案并验证快照、格式与回退 | 正文已读 |
| 42 | grant之后要跟着flush privileges吗？ | [原文](https://time.geekbang.org/column/article/82231) | 使用正规授权语句并验证权限对连接的生效范围 | 正文已读 |
| 43 | 要不要使用分区表？ | [原文](https://time.geekbang.org/column/article/82560) | 评估分区裁剪、MDL、唯一约束和历史数据维护 | 正文已读 |
| 44 | 答疑文章（三）：说一说这些好问题 | [原文](https://time.geekbang.org/column/article/82865) | 验证外连接、分组去重及执行顺序推理的语义边界 | 正文已读 |
| 45 | 自增id用完怎么办？ | [原文](https://time.geekbang.org/column/article/83183) | 规划业务 ID 容量与迁移，隔离历史内核实验结论 | 正文已读 |

课程还列有开篇词、直播回顾、结束语和结课测试四个附加项；本次仅核对目录，未读取其正文，不计入技术章节覆盖。上表各章的旧版本语法、截图锁范围与实验耗时不直接适用于当前版本，使用前结合版本适配和目标实例证据。
