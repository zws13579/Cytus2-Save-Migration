# 平台适配契约（设计稿）

`contracts.json` 是四个平台的机器可读能力声明，而非执行配置。当前所有平台的手动导入能力为 false。

未来适配实现应分离 inspect（只读识别）、describe_progress（描述可迁移游玩记录）、validate_mapping（验证谱面和版本语义）、plan_import（只生成计划）及 validate_result（分阶段验收）。每项均提供支持版本、输入来源、异常分类及合成测试。实际导入必须由适用且经验证的途径另行完成，不由通用状态机自行操作。没有可靠的源/目标版本或映射时不生成导入计划；保持目标身份及未知字段，不修改购买权益或游戏货币。

当前只读工具：`tools/audit_save.py` 检查外层结构；`tools/verify_copy.py` 核对独立副本；`tools/compare_progress.py` 核对人工观察成绩子集。它们不是平台导入器，也不解析加密存档。统一数据模型见 `knowledge/data-model.md`。官方同步与手动导入的状态必须分别记录。

## v0.4 实现范围

共享读取适配器已实现：`tools.export_adapter` 接收既有导出件；尚无自动设备端导出或平台导入器。谱面映射冲突预审由 `tools.reconcile_scores` 完成，仍依赖明确的人工映射。详见 `workflows/adapter-handoff.md`。

## 转换设计
[转换计划接口](conversion-plan.md) 明确各阶段的逻辑数据、候选处理状态及验收门槛；仅为设计规范，不新增写入或导入能力。
