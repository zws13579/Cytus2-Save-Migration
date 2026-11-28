# 逻辑观察与转换计划接口

## 目的与输入

逻辑记录是适配器之间的观察协议，而不是可直接回写的存档模型。先读取 [进度映射技术参考](../knowledge/technical/progress-mapping.md)。源和目标分别提供独立快照：

- `schema_version`: 1；`platform`: 已知渠道标识；`version`: 实际版本或 `unknown`；`coverage`: `observed_subset` 或 `declared_complete`（仅调用方声明）。
- `records`: 数组，每项由本地唯一 `id`、`kind`、`semantic_status` (`observed` / `unverified`) 和 `record` 对象组成。成绩记录包含非负整数 `score`；其他值只作为逻辑观察。不要把账号凭证或设备数据录入本协议。
- `kind`: `chart_score`, `character_progress`, `story_progress` 为候选；`identity`, `settings`, `entitlement`, `currency`, `platform`, `unknown`, `statistic` 保留或排除。不能以名称相似性证明语义，汇总值不直接迁移。

独立映射文件包含 `schema_version`、`source_platform`、`target_platform`、`source_version`、`target_version` 和 `mappings` 数组。每项明确 `source_id`、`target_id`、`relationship` / `semantics` (`confirmed` / `unverified`)、`dependencies` (`satisfied` / `unverified`)、`choice` (`review` / `prefer_source` / `preserve_target`)。它们必须基于实际观察填写，而不是为了使程序通过而设为 confirmed。工具不独立验证这些声明。缺少目标记录的情况保留为未映射，不自行创造目标内容。版本标签不同允许设计候选，但映射必须精确绑定这对版本；实际兼容性另证。

## 运行及结果

```sh
python -m tools.plan_conversion examples/conversion-source.json examples/conversion-target.json examples/conversion-mapping.json
```

示例全为虚构逻辑记录。真实输入及结果放在仓库外。结果中的行索引对应各自输入数组，三个 SHA-256 是规范化 JSON 观察件的绑定指纹，不是原始游戏存档摘要；输入更新后须重做计划。不得公开本地指纹或行级计划。每条源记录和目标记录均被归类：候选整记录转换、保留目标、待审、未映射或排除源。较高目标成绩默认保留；同分但其余字段不同需要另审。角色和剧情候选必须有已核对依赖和显式选择，不自动推导状态机。所有未选中的目标记录均保留。

`plan_complete` 仅表示观察件可分类，不等于目标文件已构建、完整迁移或可导入；`review_required` 表示仍有映射、版本或依赖缺口；`not_tested` 表示输入缺少记录。工具始终返回 `import_ready=false`、`migration_performed=false`、`full_progress_verified=false`。逻辑观察件无法保证 BSON 类型、未知字段及原始编码无损，真实目标接收能力仍需另行验证。遇到工具失效先返回技术参考与受控实验流程，更新观察协议或适配器并增加回归用例。

已有合法 BSON 明文时，可按 [观察桥接规范](bson-observation.md) 构造明确字段路径和类型的描述符，再使用 `tools.observe_bson` 生成子集。保护记录的独立观察仍须另行补充。

## RC.7：整记录候选的结构约束

源和目标逻辑记录的字段名集合必须完全一致，且对应值递归具有相同 JSON 类型。数组长度及对应位置的类型也必须一致。布尔、整数、浮点数区分；对象键的顺序不影响判断。只有原本将选为 `candidate_transfer` 的记录才需要这项检查；保留目标的记录不因此转为待审。

例如（名称虚构），源观察是 `{"score":200,"grade":"A"}`，目标观察是 `{"score":100,"grade":"B","local_metadata":"keep"}`。旧的整记录候选可能遗漏目标独有字段。现在返回 `review_required` / `record_shape_mismatch`，保留目标并要求复核。

Agent 应独立核对两端字段语义、观察范围及类型；若确实是不同逻辑表示，应设计新的观察协议，保留目标独有字段与其验收证据。不得为了通过检查删除目标字段、补造源值、盲目转换类型或将数组位置认定为记录身份。若无法确认对应关系，维持待审。重新计算计划并重新运行独立回读；旧计划不再作为当前依据。

这是一项保守的逻辑层检查。某些真实兼容记录也可能被要求复核，例如动态长度列表。相同 JSON 形状不证明字段语义、BSON 精确类型、未观察内容或游戏接收能力；仍需要原有语义和依赖证据。

## RC.8：显式字段语义映射（逻辑层）

若两端记录的结构不同，但已独立确认部分标量字段的语义相同，可将映射文件的 `schema_version` 改为 2。每条映射新增 `field_pairs`；值为 null 时继续使用整记录规则，否则是明确的路径对列表。例如，虚构的源观察 `{"score":200,"grade":"A","detail":{"accuracy":95}}` 与目标观察 `{"score":100,"rank":"B","metrics":{"precision":80,"local":"keep"}}`，可以在确认关系、语义、依赖且选择源记录后使用：

```json
[
  {"source_path":["score"],"target_path":["score"],"semantics":"confirmed"},
  {"source_path":["grade"],"target_path":["rank"],"semantics":"confirmed"},
  {"source_path":["detail","accuracy"],"target_path":["metrics","precision"],"semantics":"confirmed"}
]
```

路径由对象键组成，不支持数组位置、通配符、新建字段、整子对象替换或类型强制转换。两端叶值必须存在且具有相同的非空标量类型，源与目标路径分别唯一；成绩记录必须包含 `score` 到 `score` 的映射，仍保留较高目标成绩，同分冲突继续待审。映射文件的版本标签、记录级语义、依赖与明确选择仍是前置条件。任何字段证据不足时停止该候选；字段路径无效或重复等返回 `field_mapping_needs_review`。

字段级候选 `field_projection_candidate` 从目标逻辑记录的独立副本出发，仅改变已映射的叶值；以上示例的预期观察保留 `metrics.local`。未映射源字段不转移，未映射目标字段保持原值。这并不保证未观察的原始存档字段，也不证明没有关联字段遗漏。输出不含投影内容，只给出绑定原输入的计划；验收器独立重建预期，再与实际观察比较。

### 如何在新版本重建字段规则

1. 在两端建立独立基线，并用正常游戏动作采样前后变化；将无操作重复保存作为背景对照。
2. 确认同一谱面、难度或进度实体，分别核对字段值域、单位、精度与类型；名称相似不是证据。
3. 对可能耦合的成绩、评价、统计和剧情条件，确认整体依赖。若局部变化会产生不一致，保持待审，不拼接不同游玩结果的指标。只在进度语义明确时作字段映射；身份、权益、货币、未知及平台数据不纳入。
4. 使用虚构的改名、嵌套迁移、额外目标字段、错误类型和重复路径反例测试新规则，再用独立目标观察验收。若单位或结构转换需要新函数，先设计独立语义规则和正负对照，不用隐式强制转换。
5. 若新版本缺少必要观察或目标接收能力，只保留诊断与候选计划，不将逻辑层成功解释为实机支持。

此版本只支持逻辑标量投影，不生成 BSON 或游戏存档。`plan_complete` 仍只是观察范围内的分类结果，不能作为全量迁移证明。
