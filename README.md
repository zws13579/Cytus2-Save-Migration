# Cytus II Universal Save Migration · Agent-first

**v1.0.0-rc.16 — Agent 迁移指南整合版（发布候选）**。面向希望保留个人游玩进度的玩家；不是一键迁移器，也不是官方工具。公开包尚未提供实际写档/导入适配器；兼容矩阵中的候选方向须独立验证。

[English](README_EN.md) · [Agent 入口](AGENTS.md) · [兼容性](compatibility.json) · [流程](workflows/migrate.md)

## 普通玩家怎么用

核心入口：[万向迁移指南与候选工具](workflows/agent-guide.md)。工具可替换，Agent 应主动寻找更合适的当前版本工具或自行验证本地适配器；不要求等待仓库开发完整执行器。无漏洞 iOS 标准备份恢复为候选路线。

**推荐准备项：支持 Root 和 ADB 的安卓模拟器。** 涉及 Android 端的非官方迁移时，优先考虑将模拟器作为隔离研究和中转环境，减少对真实手机的权限改动。若真实手机没有 Root，优先评估同渠道官方云存档桥接：在模拟器恢复源端云档，完成本地迁移后，可通过目标渠道云同步回传 Android 真机（须确认支持）。避免空档或旧档覆盖云端，不假定跨渠道云互通。若已有合适环境或可直接官方迁移，无需额外安装；模拟器全链路尚未实测。

将本仓库地址交给可以访问你本地文件的 Agent（如 Codex、Claude Code），让它读取 `AGENTS.md`。建议直接发送：

> 请阅读此仓库 AGENTS.md，协助我迁移自己的 Cytus II 游玩进度。先确定源平台、目标平台、版本和备份条件，再选择已验证或官方支持的路径。先只读检查；任何覆盖前让我确认。无法完成的阶段明确列出，不猜测，不修改购买权益或货币。最后分开报告本地、云上传及跨设备恢复的验收结果。

Agent 可从 [快速入口与任务续接](workflows/quick-start.md) 开始，用 `python -m tools.next_step SESSION.json` 读取私人部分会话（初始可为空对象 `{}`），只询问当前缺失的一项信息。换 Agent 时沿用已确认的证据，不重复询问。

有源设备就不要先卸载。准备电脑、本地备份空间、能正常启动的源和目标游戏；是否还需要 Root 或特殊文件访问能力，由 Agent 根据实际环境判断。密码、私钥、个人存档及完整设备备份只留在自己设备。

如进入非官方路线，按 [独立执行检查表](workflows/agent-guide.md) 第 4 节完成目标初始化、签名能力核验、完整 BSON、主备档和云桥回传。内置状态机只是可选辅助，不限制已验证的本地适配路线。

## 自己运行只读工具（可选）

Python 3.10+，标准库，无需 pip：

```sh
python tools/plan.py android_taptap ios_appstore --target-version unknown
python tools/audit_save.py /path/to/your-local-copy.zip
python -m unittest discover -s tests -v
```

路径参数换成自己的本地副本。不要把真实文件复制进仓库目录。诊断结果不等于可导入结论。

## 项目方向

统一进度模型 + 平台适配器 + 分阶段验收；所有反向迁移和新版本先收集证据。当前发布文档、路由器、结构检查器、会话状态机、副本及成绩样本检查器、合成测试和公开证据规范。私人实验记录不随仓库分发。社区可提交经过人工确认的最小公开摘要，完整验收报告留在本地。

非 Rayark 官方项目，不提供游戏、DLC、购买恢复替代机制或货币修改。许可证由维护者在首次公开前确认。本候选版仅面向知识库与诊断工具的发布审查，并非万向迁移器正式版。见 [发布验收边界](docs/release-status.md)。

## Agent 进阶入口

按 [逐阶段运行手册](workflows/session.md) 执行，每次检查后更新本地会话 JSON。`python -m tools.session examples/session.json` 展示初始状态；实际会话必须放在仓库外。状态机不会执行导入，不会独立确认实机结果。平台适配契约见 [contracts.json](adapters/contracts.json)。

## v0.3 本地工具

[实操手册](workflows/local-tools.md)：独立备份自动生成和核验、已有明文 BSON 的字段级只读对照、已有公钥的 RSA 签名核验、社区验收报告一致性检查。工具不含私钥、解密功能和实际跨平台导入器。使用官方途径以外的迁移仍需要额外经验证的能力。

## v0.4 读取适配与冲突预审

新增 [统一文件读取、备份回读及跨渠道谱面映射](workflows/adapter-handoff.md)。支持原始存档/ZIP 直接检查和有条件验签、源/目标高分冲突预审。实际平台写入适配器仍未提供。

## v0.5 版本演进方法论

工具失效或出现未验证迁移方向时，Agent 应读 [方法论](knowledge/methodology/README.md)，按分层路线推导、版本漂移诊断、受控对照和证据晋级独立开展再验证。现成脚本只是历史实现，不是永久前提；本版没有新增实际导入器。

## v0.6 Controlled experiment / 三样本对照

See [experiment reconstruction](knowledge/methodology/experiment-reconstruction.md). `python -m tools.compare_experiment BASELINE REPEAT ACTION` compares already available local plaintext BSON copies without writing a save. / 已有授权明文时可用此工具隔离背景变化与动作相关候选字段；不能据此证明因果或实际导入能力。

公开贡献遵循 [发布与隐私规范](docs/publication-policy.md)。工具输出默认留在本地；任何公开报告均需另行审查。

## 公开贡献与发布
完整验收报告留在本地；`python -m tools.public_summary LOCAL_REPORT` 生成不含备注和环境组合的公开摘要，仍需人工确认。维护者可用 `python -m tools.build_public_bundle OUTSIDE_REPO.zip` 生成可重复的白名单审核包。见 [隐私规范](docs/publication-policy.md)。

## 新版本诊断入口
复制 [分诊示例](examples/revalidation-case.json) 到私人工作区，运行 `python -m tools.triage CASE.json`。详见 [证据分诊方法](knowledge/methodology/diagnostic-triage.md)。未知版本可逐层调查，不必先收集所有材料；官方途径不需要明文或公钥。

## 外层格式变化
新版本的外层格式不再只能依靠固定的旧布局检查。Agent 可按 [布局假设方法](knowledge/methodology/layout-hypotheses.md) 比较候选结构与正常、负对照样本。该工具不修改存档或执行导入。

## 跨版本技术知识
[独立技术参考](knowledge/technical/README.md) 汇总容器、BSON、数据语义、平台边界与云端证据。Agent 可通过 [机器可读索引](knowledge/technical/index.json) 按问题加载模块，并依照 [转换计划契约](adapters/conversion-plan.md) 设计适配器。当前仍为只读研究预览。

## Normalized conversion planning
See [normalized observations](adapters/normalized-observations.md). `python -m tools.plan_conversion SOURCE TARGET MAPPING` produces a private, non-executable record-level plan with explicit target preservation and conflict handling. / 逻辑观察转换计划不生成游戏存档，不证明实际导入。


## Conversion result verification / 转换结果回读

Read `adapters/result-verification.md`; use `python -m tools.verify_conversion SOURCE TARGET MAPPING PLAN AFTER` only with independently acquired observations. A matching observation is not import or device acceptance.

## Independent agent evaluation / 独立 Agent 验收

See [evaluation protocol](evaluation/README.md). The synthetic scenario regression tests are not an independent model evaluation; actual fresh-agent trials are pending. / 合成场景测试不等于独立模型验收。

[技术推导贯穿示例](knowledge/technical/worked-example.md)：用合成数据学习从观察到映射与回读，不需要私人研究历史。

RC.5 增加 [BSON 观察桥接](adapters/bson-observation.md)：根据已验证字段路径和类型生成逻辑观察子集，可交给转换规划器；不负责解密或导入。

## 批量进度观察（RC.6）

已有可读 BSON 且确认集合语义时，可按 [BSON 观察适配器](adapters/bson-observation.md) 使用 v2 描述符批量读取字典或数组，避免为每条记录重复编写路径；v1 规则继续支持。输出仍是私人逻辑观察子集，不是实际导入档。

## 逻辑结构兼容性
RC.7 对整记录转换候选增加递归形状检查；目标记录内部的额外字段、不同类型或数组形状变化都会触发审查，而不是直接判定可转换。参见 [观察协议](adapters/normalized-observations.md)。

RC.8 支持显式字段语义映射（含改名及嵌套路径），保留未映射目标观察字段。见 [逻辑观察协议](adapters/normalized-observations.md)。它仍不生成游戏存档。

从零推导迁移路线时，参考 [独立路线重建](knowledge/technical/route-reconstruction.md)。该参考不会消除实际目标接收能力的缺口。

RC.10: The reviewer ledger now requires a separate stage/status verdict. Independent model trials remain not run; the review kit is distributed separately from individual task bundles. / RC.10 新增独立的阶段与状态评审门槛，尚未执行独立 Agent 测试；评审套件与单题包分开发放。

[平台密钥来源与签名能力](knowledge/technical/key-lifecycle.md) 明确历史安装包 AES 配置的研究入口、AndroidKeyStore 与 iOS Keychain 的区别、目标签名身份验证及签名消息契约。仅提供知识与只读验签，不包含实际密码学执行器。
