# 前端交互与性能工程

`frontend-experience-engineering` 面向业务系统、内容工具和编辑器。它从一次用户操作出发，帮助确定哪些内容应该保留、哪些事实需要更新、用户如何知道结果，以及性能问题发生在哪里。适用于设计、开发、排障和验收。按任务选择证据与改动范围，支持只读审阅。

## 调用

可以明确调用，也允许在相关任务中按需使用。安装入口为同名插件，独立使用时取 [完整技能目录](skills/frontend-experience-engineering/)，保留其中的引用、展示配置和可选工具。

```text
$frontend-experience-engineering 设计订单编辑页，用户切去查资料再回来时不要丢输入，同时要处理审批权限变化。只给方案。
```

```text
$frontend-experience-engineering 项目卡片的图片保存后偶尔看不到。请沿保存、列表回读、代理和解码查清原因，在现有实现里修复并验证。
```

```text
$frontend-experience-engineering 帮我只读审阅大画布拖线改动。分开判断落点、撤销、保存是否正确，以及松手是否真的更快。
```

## 怎么使用

从 [SKILL.md](skills/frontend-experience-engineering/SKILL.md) 进入。根据现象选生命周期、交互、写入、列表、媒体、编辑器或验证材料。普通使用无需安装其他技能、添加依赖或启动后台服务。可选的 [离线 HAR 工具说明](skills/frontend-experience-engineering/references/evidence.md) 介绍输入与证据边界。

遇到业务成功语义不明确或数据库等待时，可按需要配合业务功能与接口工程、数据库性能工程。当前项目的技术与业务约定优先，默认在对话中交付。技能不附带账号、服务地址、业务源文件或会话原文。
