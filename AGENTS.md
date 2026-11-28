# Agent operating instructions / Agent 工作规范

目标：帮助玩家迁移本人已有的 Cytus II 游玩进度，保留原始档、目标身份和购买权益的边界。先读本文件和快速入口；根据当前任务按需加载流程、兼容矩阵及验收文档，不需要一次读取所有材料。



## Quick start / 快速入口

开始或续接玩家任务时，先读 `workflows/quick-start.md`，在仓库外的私人部分会话上运行 `python -m tools.next_step SESSION.json`。尚无事实时从 `{}` 开始；复用已确认的信息，只处理下一项必要问题，按 `read_next` 加载参考。异常处理与具体覆盖确认仍为必需。工具只提供只读指导，不代表独立验收或导入能力。

## 指南定位与工具自主选择

先读 `workflows/agent-guide.md`（平台路线、Root 模拟器、标准 iOS 恢复、候选工具）。本仓库以知识传承为目标，不要求使用所有辅助脚本。Agent 应根据实际环境主动寻找更合适的工具，优先复用已安装、免费或用户认可预算内且不依赖漏洞的方案。没有内置适配器不代表任务不可行；可在私人工作区独立验证已有工具或自行实现最小适配器。只解决当前玩家目标所需的缺口，不要求为其他候选方向追加研究。

涉及 Android 的非官方迁移时，将支持 Root、ADB 和可回滚快照的安卓模拟器列为优先推荐准备项。根据主机兼容性、游戏渠道可运行性、Root/ADB 能力和预算自主选型；已有合适环境则复用，官方迁移可用则不引入模拟器。不要将模拟器作为 iOS 专属任务的强制依赖，也不假定其能读取真实手机或代替目标签名身份。

无 Root 安卓真机优先考虑同渠道官方云存档桥接：从源真机正常上传并恢复到 Root 模拟器，核对进度后再处理；如目标 Android 渠道支持云存档，可在模拟器完成本地验收后经该渠道官方云服务回传目标真机。先确认同步方向、保护两端已有进度，避免空档或旧档覆盖云端；不假定跨渠道或跨系统云互通。详细流程见 `workflows/agent-guide.md`，不可将候选路线当作实机结论。

## 运行约束

- 默认使用中文；玩家使用其他语言则跟随。一次只给当前阶段必需的手机操作，避免让玩家自行理解加密细节。
- 先记录源/目标发行渠道、游戏版本（未知则写 unknown）、系统版本、是否同一台设备、当前云状态、可用文件访问能力、是否存在源档和目标基线。禁止索取 Apple ID 密码、设备解锁码、密钥或整机备份到聊天或 GitHub。
- 先检查游戏自带云同步/官方恢复途径是否适用。不得假定 Android 与 iOS 的云服务互通。
- 用 `python tools/plan.py SOURCE TARGET` 查询矩阵（可加 `--source-version`/`--target-version`）。`unverified` 不代表不可能。公开矩阵不收录私人案例路线或版本组合；后续公开证据须独立审查。版本不一致或未知须检查，不得自动写入。
- 在用户控制的本地工作区进行只读诊断；源档、目标基线分别复制到新路径。不得写入原件或将备份放进公开仓库。只读取必要文件，不扫描整个系统、Keychain 或账号数据。
- `tools/audit_save.py` 只做字节结构、哈希、ZIP CRC 和备份一致性检查，不验签、不解密、不生成导入档。不可把结构合理当作文件合法或迁移成功。
- 本版本不包含平台导入适配器、密钥恢复或签名工具。不存在已授权且验证的导入能力时，输出 `blocked` 及具体条件；不要伪造签名或把历史成功案例当作通用操作指令。允许进入再验证模式，寻找合适第三方工具或自行设计并验证本地适配器；实际导入仍须独立满足门槛。`no_public_import_adapter` 只表示内置能力缺失，不禁止在独立验证的本地路线中继续。
- 任何覆盖、恢复、云冲突选择前，展示来源、目标、备份和可能后果，获得用户对该操作的明确确认；一次只进行一个变更。不得修改购买权益、游戏货币或解锁状态。保持目标身份及平台专属数据，不整档盲拷跨平台。
- 每阶段记录证据：观察/测量值、来源、通过或未验证的项目。仅在实机可见成绩、退出重启、正常游戏保存均验证后宣布本地迁移通过。云端上传、内容摘要、跨设备恢复分别验收。
- 若出现弹窗、空档、错误身份或冲突，停止写入；保留现场、回到最后确认步骤。不要卸载游戏或删除云档作为默认排错手段。
- 最后输出 `schemas/acceptance.schema.json` 对应报告；公开贡献前按 `CONTRIBUTING.md` 脱敏。

## 路由

| 任务 | 入口 |
|---|---|
| 普通玩家启动 | `README.md` |
| 选择路径 | `compatibility.json`, `tools/plan.py` |
| 官方同步或手动迁移阶段 | `workflows/migrate.md`, `workflows/platform-notes.md` |
| 数据边界与适配规范 | `knowledge/data-model.md`, `adapters/README.md` |
| 验收与排错 | `knowledge/acceptance.md`, `workflows/troubleshooting.md` |
| 公开证据边界与未验证项 | `evidence/README.md`, `docs/research-gaps.md` |

## v0.3 会话入口

读 `workflows/session.md`，将 `examples/session.json` 复制到仓库外的玩家工作区，逐项确认并运行 `python -m tools.session SESSION.json`。按照 next_action 提供下一步，不将 `declared_checks_complete` 当作独立成功。平台契约 `adapters/contracts.json` 全部手动导入为 false。使用 `python -m tools.verify_copy ORIGINAL COPY` 核对独立副本，`python -m tools.compare_progress BEFORE AFTER` 比较已确认同一谱面的人工观察样本，不将样本结果当作全量进度证明。

## v0.3 本地工具入口

读 `workflows/local-tools.md`。有两份已经导出的原始文件时，用 `python -m tools.prepare_backups SOURCE TARGET NEW_PRIVATE_DIRECTORY` 创建不覆盖的独立副本；仅向仓库外私人工作区写入。可选 `tools.verify_signature` 使用玩家已有可信公钥，`tools.review_bson` 使用已有明文导出件，只读检查、不输出秘密；缺少输入时跳过，不要求玩家为可选检查导出凭证。结项和社区贡献先运行 `python -m tools.validate_report REPORT`，并人工核对。工具输出不得替代实机证据或恢复验证。

## v0.4 读取与冲突预审

按 `workflows/adapter-handoff.md` 执行。`tools.export_adapter` 统一读取真实文件或 ZIP，支持可选独立可信公钥验签；`tools.verify_workspace` 回读已有备份；`tools.reconcile_scores` 仅依据玩家明确核对的谱面映射分类冲突。所有输出都不是可导入文件，不改变手动导入的 blocked 门槛。

## 版本演进与方法论（v0.5）

遇到新版本、未知方向、工具失效或语义差异，读 `knowledge/methodology/README.md` 及 `revalidation-playbook.json`，进入只读再验证模式。先定位失效层，再做最小受控对照，必要时自行修订读取适配器及测试；输出 `revalidation-report-template.md` 对应的证据和缺口。不要将未验证等同不可行，也不要将离线通过等同可导入。会话仍保留原有写入门槛。

## v0.6 受控实验入口

读 `knowledge/methodology/experiment-reconstruction.md`。已有授权明文时，用 `python -m tools.compare_experiment BASELINE REPEAT ACTION` 区分正常保存背景变化与动作相关候选字段。独立采样、正常界面核验和版本记录仍是必要证据。缺少独立样本时不要伪造。

## 公开贡献隐私

先读 `docs/publication-policy.md`。私人工作区与公开提交树分离；任何公开内容先经过数据最小化和用户确认，勿上传原始记录或可关联的环境组合。自动预检不能代替人工审查。

## 公开摘要与发布包
完整验收报告仅供本地使用。公开贡献先用 `python -m tools.public_summary LOCAL_REPORT` 生成最小摘要；默认不含渠道组合、版本、设备关系或备注。仅在贡献者明确同意时可加 `--include-route`。所有摘要需人工复核，不能作为独立实机证据。维护者使用 `python -m tools.build_public_bundle OUTSIDE_REPO.zip` 构建白名单审核包，不会推送 GitHub。

## 证据分诊（v0.9）
遇到未知方向、工具失败或新版本时，先读 `knowledge/methodology/diagnostic-triage.md`。将 `examples/revalidation-case.json` 复制到仓库外，填入已观察的检查状态，运行 `python -m tools.triage CASE.json`。按返回的首个诊断层及反例设计最小实验。分诊只处理声明，不授权导入，也不改变公开兼容性矩阵。

## 外层布局假设（v0.10）
读取 `knowledge/methodology/layout-hypotheses.md`。旧工具拒绝正常导出时，可以在私人工作区使用 `python -m tools.probe_layout CASE.json` 检验少量有依据的候选布局；不得将结构相容当作验签、解密或实际导入。多个候选相容时补充区分性证据，不自动选择。

## 技术参考与转换契约
需要从零判断新方向或接收能力缺失时，先读 `knowledge/technical/route-reconstruction.md`，分别建立读取和目标接收契约。已有官方途径足够时不要求额外的明文或验签材料。
先查 `knowledge/technical/index.json` 按故障层加载 `knowledge/technical/README.md` 中的对应模块。技术参考描述候选格式、证据及平台边界，不是已验证的新版本适配器。涉及进度映射或新方向时，按 `adapters/conversion-plan.md` 设计非执行转换计划，保留目标身份、未知及目标独有记录；不得据计划标记导入可用。

For normalized progress mapping, read `adapters/normalized-observations.md` and run `python -m tools.plan_conversion SOURCE TARGET MAPPING` on private observation copies. Preserve target-only and protected records. The plan is not a save, and all mapping assertions require independent evidence.


## Conversion result verification / 转换结果回读

Read `adapters/result-verification.md`; use `python -m tools.verify_conversion SOURCE TARGET MAPPING PLAN AFTER` only with independently acquired observations. A matching observation is not import or device acceptance.

## Independent evaluation (v0.14)

维护者按 `evaluation/README.md` 进行独立场景验收；普通玩家无需执行。自动分诊回归不代表独立 Agent 或设备验收。

## 发布候选版
维护者参考 `docs/release-status.md` 和 `docs/release-checklist.md`。候选版仅用于知识库与诊断工具审查，不改变实际平台导入状态。

## 适配器推导演练

遇到数据语义不明或需要重建适配器时，先读 `knowledge/technical/worked-example.md`，参考合成链路设计最小对照；不得将其观察结果当作实机证据。

## 独立评审登记（维护者）

完整维护者仓库可按 `evaluation/README.md` 批量准备独立任务及私人评审登记；不要在玩家任务或单题工作区中执行维护者评审工具。

## 从已有明文构造逻辑观察
已有授权 BSON 明文时，读 `adapters/bson-observation.md`，用 `python -m tools.observe_bson PLAINTEXT.bson DESCRIPTOR.json` 生成私人观察子集。字段路径、类型、语义须分别验证，不自动授予导入能力。

RC.6 支持集合级 BSON 描述符 v2（见 `adapters/bson-observation.md`）。先核实记录标识与相对字段语义，再批量观察；数组不能用位置当身份。任何重复、类型变化或缺失停止整个观察。旧描述符继续支持。

## 逻辑记录结构差异（RC.7）
整记录转换候选须满足递归键集合、标量类型和数组形状一致；`record_shape_mismatch` 表示待审，不代表目标不可迁移。按 `adapters/normalized-observations.md` 重新确认双方观察范围与语义，不以删减字段或强制转型制造兼容。逻辑结构相容不证明真实 BSON 结构或内部未知字段可覆盖。旧计划须重新计算。

## 字段语义映射（RC.8）
整记录形状不同但已有独立语义证据时，按 `adapters/normalized-observations.md` 使用映射版本 2 的 `field_pairs`；只允许已有对象路径中的同类型标量。保留目标未映射字段，确认关联指标和进度依赖；不隐式转换单位或类型。回读时重建预期并比较全部观察字段。该能力不生成存档，不改变导入门槛。

## 密码学知识入口

遇到存档解密或目标签名能力缺失，先读 `knowledge/technical/key-lifecycle.md` 与 `container-integrity.md`。历史 TapTap/Play AES 配置可从对应安装包重建；系统 RSA 则按安装身份与平台接口调查。不得把两者混淆。核对历史机制是否仍适用，再设计本地适配器；无需索取或公开任何私人密钥。

若内置状态机停在 `no_public_import_adapter`，直接按 [独立执行检查表](workflows/agent-guide.md) 第 4 节继续当前玩家的本地路线。保留原状态机结果，独立记录真实证据；不必重复运行同一阻塞检查，也不必等待仓库实现执行器。
