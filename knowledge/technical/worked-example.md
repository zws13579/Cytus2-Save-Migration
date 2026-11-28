# 贯穿示例：从新版字段观察到转换验收

此例完全合成，不是某次实机迁移的记录，也不描述任何真实设备或版本组合。它说明 Agent 怎样把技术参考转化为可以逐步证伪的工作，而不是如何复制某个旧存档。所有操作限于合成数据或已有授权的只读观察件。

## 第一步：先定位失效层

假设玩家提供两端不同版本的合法导出件，旧读取器已无法解释其中一个。先在不改变输入的情况下复现工具自身测试；检查归档、文件边界以及版本信息。若运行环境故障，先处理环境；若分帧不再相容，参考 [容器与完整性](container-integrity.md) 比较候选布局。正常结构、公钥验签、合法明文、语义解释及目标接收是不同的检查点。不具备明文入口时可继续结构检查，但不可凭密文长度推断字段。

## 第二步：用独立变化识别语义

假定合法明文已存在。下面用逻辑值表示一个虚构版本的三次观察，表格不是游戏字段表：

| 候选字段 | 初始 | 无操作重复保存 | 一次正常设置变化后 | 解释 |
|---|---:|---:|---:|---|
| `setting_sample` | 30 | 30 | 40 | 动作相关候选 |
| `save_counter_sample` | 1 | 2 | 3 | 可能是保存背景变化 |
| `unrelated_sample` | 7 | 7 | 7 | 本次未变 |

若新版本把设置改名或改变 BSON 类型，应在该版本重新执行同类实验，而非按字段名移植旧逻辑。实际工作中以 [三样本实验](../methodology/experiment-reconstruction.md) 取得独立观察，再复做一次相反方向的正常设置变化，并检查界面是否一致。三样本分类只是相关性，不是因果或映射授权。

## 第三步：建立逻辑映射

使用仓库的三个合成 JSON：`examples/conversion-source.json`、`examples/conversion-target.json`、`examples/conversion-mapping.json`。它们描述不同虚构版本中的一个已核对谱面和目标独有记录。源记录分数 200，目标记录分数 100；仅为演示，真实玩家可能相反。标识 `s` 和 `t` 不同并不妨碍已确认的映射；同名却未确认的记录也不能强行合并。

运行：

```sh
python -m tools.plan_conversion examples/conversion-source.json examples/conversion-target.json examples/conversion-mapping.json
```

预期 `plan_complete`，一条 `candidate_transfer`、一条 `preserve_target`，`import_ready=false`。这里的 confirmed 等字段是示例给定条件，不是工具发现的事实。真实适配器须从独立的内容目录和正常界面记录建立映射依据。目标已有更高成绩则保留整条目标记录；缺目标标识或依赖时停留在审查。

## 第四步：回读与反例

将逻辑转换计划保存至仓库之外的私人临时路径，如 `PLAN.json`。示例的 `examples/conversion-after.json` 是手写合成预期观察件，并非从目标应用导出。运行：

```sh
python -m tools.verify_conversion examples/conversion-source.json examples/conversion-target.json examples/conversion-mapping.json PLAN.json examples/conversion-after.json
```

预期 `observations_match_plan`，其中候选匹配一条、目标基线匹配一条。复制该示例到临时位置，改变 `extra` 记录的 `opaque` 值并复查，应为 `observed_difference`；删除这条观察则应为 `review_required`，不能推断游戏已删除记录。修改源观察后继续使用旧计划，应被拒绝。以上负对照只处理虚构 JSON，不操作游戏文件。

## 第五步：给出当前结论及下一门槛

本示例完成了逻辑层的计划与验收演练，未获得真实二进制转换、实际导入或目标设备运行证据。真实任务若存在当前版本的已授权且独立验证的接收方式，再另行验证目标接收契约；若不存在，记录缺失能力并保留源、目标基线和映射计划。不能将样例的 `observations_match_plan` 当作导入成功。真实迁移还应分别检验启动、重启、正常保存、可选云上传、云内容和跨设备恢复。

参考 [逻辑观察契约](../../adapters/normalized-observations.md) 和 [回读契约](../../adapters/result-verification.md)。新版本适配工作应交付具体的失败层、原始类型和语义假设、反例、修订范围以及独立证据；私人原始材料不进入公共仓库。
