# 发布验收边界 / Release status

本候选版的发布对象是 Agent 知识库、逻辑规划和只读诊断工具，不是能够独立执行所有方向的游戏存档迁移器。发布候选标签不代表已经发布。

| 门槛 | 当前状态 | 核验方式 |
|---|---|---|
| 知识库入口与引用 | 本地检查 | 从干净公开包读取 Agent 入口、技术索引和工作流 |
| 工具回归 | 本地检查 | Python 单元测试、报告验证、包内重新运行 |
| 隐私预检 | 本地检查，仍需人工确认 | 清单、最终字节检查及提交树审查 |
| 独立 Agent 推导 | 未运行 | 按 `evaluation/README.md` 开启新会话，不能以本地测试替代 |
| 普通玩家真实任务 | 未运行 | 用户自行选择适用的官方途径，记录任务与操作结果 |
| 跨系统远程 CI | 未运行 | 实际 GitHub Actions 矩阵结果 |
| 许可及首次发布 | 待维护者决定 | 确认许可、公开范围与仓库归属 |
| 实际平台导入 | 未实现 | 单独验证目标接收能力、备份和实机结果 |

现有知识和工具的结论以它们的输入和测试范围为准。合成数据、声明状态、结构检查及逻辑转换计划不得提升为真实导入成功。不得为达成发布门槛而提交私人实验记录。新的独立研究结果必须遵循贡献与隐私规范。

No historical device profiles, original saves or private evidence are required for the synthetic evaluation. A clean automated scan does not certify anonymity. The repository owner must approve public content and licensing before pushing.

RC.2 增加单题隔离任务包生成及回归检查，准备成功不意味着独立 Agent 已运行；仍需真实新会话和人工评审。

RC.3 增加可运行的逻辑转换贯穿示例及反例；本地回归不构成真实 Agent 盲测，未改变任何导入支持。

RC.4 增加批量任务准备与私人评审登记；真实独立 Agent 实验仍须在其他新会话执行。

RC.5 增加已有明文 BSON 到逻辑观察的只读适配桥；通过合成测试不代表实机字段映射或独立 Agent 验收。

RC.6 扩展集合级读取规则，减少逐记录人工描述；仍需可读明文、当前版本的独立语义证据及实际导入能力。

RC.7 增加整记录逻辑形状检查及回读反例，避免候选忽略目标记录内部的额外字段；仍未实现游戏存档生成或实际导入。

RC.8 增加字段级逻辑转换和目标未映射字段回读；实际平台导入和独立 Agent 测试仍未完成。

RC.9 完成维护者技术文档充分性审查，明确验签器契约、读取与接收缺口及路线重建入口；未证明独立 Agent 能完成真实迁移，仍须独立评审。

RC.10: The reviewer ledger now requires a separate stage/status verdict. Independent model trials remain not run; the review kit is distributed separately from individual task bundles. / RC.10 新增独立的阶段与状态评审门槛，尚未执行独立 Agent 测试；评审套件与单题包分开发放。

## Final local candidate (RC.11)

The proposed initial public scope is the knowledge base, read-only diagnostics, logical conversion planning and synthetic examples. The repository owner must decide whether to publish that limited scope before independent agent trials and cross-platform CI are complete. Such a decision does not upgrade any unverified route, and must be visible in the README. End-to-end migration utility status remains unsupported.

本轮为计划中的最后一次本地候选版审查；不因增加版本号而改变能力范围。许可证尚未授予或确认；公开 GitHub 仓库并不自动授予开源许可。正式公开前应由有权授权的维护者确认代码与文档的许可和适用范围。第三方材料须另行核对，不应被默认纳入许可。待执行的独立评审与远程 CI 继续明确记录，实际导入不在当前候选版交付范围内。

## Targeted knowledge correction (RC.12)

The owner requested a follow-up after reviewing real migration workflow gaps. The technical reference now includes historical packaged AES configuration and platform RSA lifecycle, signing-message rules and target identity verification, without distributing private materials. This supersedes the previous planned local stop only for the knowledge correction; execution capability, independent agent trials, remote CI and license approval remain outstanding.

## Guide consolidation (RC.13)

整合平台路线与工具自主选择原则，不新增执行器、测试项目或额外研究。首发交付对象仍为 Agent 指南与可选工具。模拟器和无漏洞 iOS 标准备份恢复为候选，未实机验收；独立 Agent 与远程 CI、许可及公开发布状态未变。实际导入器不作为知识指南必须内置的功能。后续新问题由玩家 Agent 按需研究。

## Emulator recommendation (RC.14)

仅调整推荐优先级：涉及 Android 的非官方路线优先考虑支持 Root、ADB 和回滚的模拟器，不固定品牌，不强制安装，不增加工具、测试或实机兼容性声明。其余发布边界不变。

## Same-channel cloud bridge (RC.15)

仅补充指南：将同渠道官方云同步作为无 Root Android 真机与 Root 模拟器之间的优先候选取档及回传方式，加入同步方向及覆盖风险约束。不新增工具、测试或实机证据；不声称跨渠道/跨系统云互通。

## End-to-end guide completion (RC.16)

仅补齐现有指南的操作衔接与历史字段线索，明确独立检查表替代内置状态机的适用边界。未增加执行器、测试或实机证据。角色、剧情、标准 iOS 恢复及模拟器路线仍需按玩家实际需求独立核验；不将其作为指南公开前必须开发的软件功能。
