# 方法论：当现成工具失效时

本目录比具体工具的版本更重要。它记录通用的推导方式、实验设计与证据边界，不是固定地址、固定密钥或一份永远有效的导入配方。

Agent 遇到新版本、反向方向或工具失败时，进入 `revalidation`（只读再验证）模式，而不是把未知直接判为不支持。保留原会话检查点；完成调查后输出适配器变更计划、证据与尚缺能力，再回到常规工作流。只有当前版本、当前设备及当前操作满足验收门槛时才进行实际导入。

| 顺序 | 文档 | 用途 |
|---|---|---|
| 1 | [推导总路线](derive-route.md) | 将任意方向拆成可独立验证的能力 |
| 2 | [版本变化定位](version-drift.md) | 区分环境、容器、格式、语义与云端变化 |
| 3 | [受控对照实验](controlled-experiments.md) | 用玩家正常操作生成证据，不靠猜字段 |
| 4 | [通用推理与反例](historical-lessons.md) | 复用研究判断，避免走回旧盲点 |
| 5 | [适配器再开发与晋级](adapter-revalidation.md) | 形成变更、合成测试、真实验收及贡献记录 |

机器可读索引：[revalidation-playbook.json](revalidation-playbook.json)。报告模板：[revalidation-report-template.md](revalidation-report-template.md)。模板不是实机验收报告，不能据此更新兼容性矩阵。公开证据边界见 [evidence](../../evidence/README.md)。

每个版本都要重新核对三件事：**数据是什么、目标怎样正常接受数据、什么证据足以证明成功**。本仓库没有手动写入适配器，方法论不等价于完整的导入实现。

补充：[三样本实验重建](experiment-reconstruction.md)，将历史反例转换为可运行的只读对照；工具 `tools.compare_experiment`。

新增 [证据分诊](diagnostic-triage.md)：先确定目标及首个缺失证据，再执行对应只读实验；不要重复调查已经验收的层。

补充：[外层布局假设](layout-hypotheses.md)，用明确候选与正负对照调查旧读取器失效；不推定候选唯一或密码学有效。

技术原理、字段语义与平台差异见 [独立技术参考](../technical/README.md)；用 [转换计划契约](../../adapters/conversion-plan.md) 将映射与目标接收条件分开。
