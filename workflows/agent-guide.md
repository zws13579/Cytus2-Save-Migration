# Agent-first 万向迁移指南 / Practical route selection

本指南的交付物是可复用技术知识和验证方法，不是强制依赖固定工具的一键软件。由玩家本地 Agent 根据实际设备、版本、权限与预算完成任务；公开仓库不自带加解密、签名或导入执行器。

## 1. 先选最短可行路线

1. 确认本人游玩进度、两端发行渠道、版本、源档可取得性、目标正常保存基线及用户希望保留的进度。先检查官方同步或客服恢复；适用即可结项，不引入逆向或额外工具。
2. 官方路线不适用时，分别确认源读取和目标接收方式。优先已有授权入口、普通设备的标准备份恢复和隔离的安卓环境；无需默认 Root 真实手机、越狱或购买工具。
3. 在本地独立副本上按 [密钥生命周期](../knowledge/technical/key-lifecycle.md)、[容器格式](../knowledge/technical/container-integrity.md)、[BSON 语义](../knowledge/technical/bson-semantics.md) 确认两端实际格式，再依据 [进度映射](../knowledge/technical/progress-mapping.md) 在目标完整基线上合并已验证的游玩记录。未知字段、目标身份、设置、购买权益和货币保持目标值。
4. 仅在目标接收契约、密码学及回滚条件都成立时，由本地 Agent 选择或实现适用的适配器；先独立回读核验，再征得玩家对具体导入或恢复操作的确认。不要将仓库中的逻辑观察计划误当作完整 BSON 或可导入存档。
5. 按 [验收标准](../knowledge/acceptance.md) 检查实际成绩、角色、剧情、重启及正常保存；云上传、云内容一致性与跨设备恢复分别验收。只完成玩家当前目标所必需的阶段。

## 2. 平台候选路线

| 平台 | 源端读取 / 目标接收候选 | 目标签名能力调查 |
|---|---|---|
| Android TapTap | 官方渠道；已有 Root/授权文件入口；隔离模拟器 | 按实际存档格式核对是否使用系统 RSA、Legacy/Current 分支及应用身份 |
| Android Google Play | 官方渠道；已有 Root/授权文件入口；隔离模拟器 | AndroidKeyStore、应用自身正常签名能力、目标原档验签 |
| iOS 侧载 | 官方可用功能；合法容器的应用数据导出恢复 | 目标安装实例的 Keychain 身份；侧载不保证与正版相同 |
| iOS App Store | 官方同步；标准加密备份及应用数据恢复；其他授权入口 | 目标 Keychain 及应用自身签名能力，用户自己的加密备份可作为候选 |

历史国服与国际服安装包内 AES 配置不同；历史 Android/iOS 国际服 AES 密钥经过独立指纹核对一致。该结论不意味着共享 RSA 签名身份，也不是新版本的保证。实际签名布局及机制以目标正常文件和 [密码学参考](../knowledge/technical/key-lifecycle.md) 为准。

### 推荐准备项：Root 安卓模拟器

涉及 Android 端的非官方迁移时，优先推荐支持 Root 的安卓模拟器作为隔离的文件访问、游戏安装、存档中转及 Android 正常保存测试环境。Agent 应按电脑系统及架构、Root/ADB 支持、游戏渠道能否正常运行、快照或独立备份能力、维护状态及预算自主选择产品，不固定品牌。已有合适的环境则复用；官方同步可用或任务仅涉及 iOS 时无需额外安装。优先在电脑上准备可回滚的模拟器快照，确认 ADB 可达、对应渠道可运行及文件入口可用。模拟器可减少在真实安卓手机上修改权限的需求，但不能自动取得原手机档案；不能代替 iOS 安装身份，也不保证模拟器上的签名可在真实手机使用。云端跨平台是否互通须另行确认。当前指南没有独立实测模拟器全链路，不将此作为必选步骤。

### 优先候选：同渠道云存档桥接（无 Root 真机 ↔ Root 模拟器）

推荐模拟器的主要价值不只是调试：如果玩家的日常安卓手机没有 Root，而相应发行渠道提供可用的官方云存档，可将同渠道云同步作为真实手机与可控模拟器之间的双向数据桥梁。直接官方迁移能满足目标时，仍优先直接迁移，无需引入模拟器。

1. **源端入站**：先核对源手机的有效进度、发行渠道、账号和云端状态。保留可用备份；确认官方同步机制及实际覆盖方向。让源手机正常上传，再在兼容的 Root 模拟器中安装同渠道游戏，通过官方入口恢复同一账号的进度。避免新装空档反向覆盖云端；如无法确认同步方向或出现冲突，暂停同步并保留现场。
2. **模拟器中转**：核对恢复后的真实成绩、角色与剧情等进度，再独立备份模拟器中的源数据。Agent 通过可用的本地文件接口进行分析和转换。若目标为另一 Android 渠道，在独立的目标安装实例上建立正常基线，验证目标格式、身份及接收能力，按本文的转换与验收规则处理。不要把源渠道的账号、购买权益、货币或签名身份直接复制到目标渠道。
3. **目标 Android 出站**：目标模拟器本地实机验收通过后，若目标渠道提供可用的云同步，在明确覆盖方向且获得玩家确认的前提下使用正常游戏入口上传。让目标真机通过该渠道官方机制恢复；先保护目标真机已有进度，防止其旧档覆盖新云档。分别验证上传完成、目标真机恢复、重启与正常保存。没有目标渠道云同步时，另选可验证的接收方式。
4. **涉及 iOS**：Android 云桥只能解决 Android 端的取档或回传；不能假设 iOS 与 Android 云服务互通，也不能代替 iOS 目标签名身份及导入能力。iOS 端按下节标准备份等候选路线独立处理。

简化路线：无 Root 安卓源手机 → 同渠道官方云存档 → Root 模拟器源安装 → 经验证的本地转换 → Root 模拟器目标安装 → 目标渠道官方云存档 → 无 Root 安卓目标手机。两条云桥可按需单独使用。每条云桥需验证当前渠道的云功能、模拟器登录及恢复能力、实际同步方向和进度一致性；云开关开启或上传提示不是跨设备恢复证明。若渠道无云功能、账号不可用、模拟器不兼容或恢复失败，Agent 应寻找其他授权取档/接收方式，而不是默认要求 Root 真机。当前路线为候选工作流，未独立完成模拟器端到端实测。

### 不依赖系统漏洞的 iOS 候选路线

优先考虑目标设备自己的正常加密备份与标准恢复能力。iMazing 提供应用数据备份/恢复与备份编辑功能；Apple Devices 提供常规设备备份/恢复；爱思助手分类应用备份不能假定含应用文档。商业工具功能与费用、当前系统兼容性及实际恢复范围需要查最新说明。

开源候选 `pymobiledevice3`、`libimobiledevice` 提供备份协议相关能力；`iphone-manager` 可作为应用数据合并的实现参考，但其底层可能执行设备级恢复，并非任意文件的实时沙盒写入。选择性备份、选择性数据合并、选择性恢复是不同能力。不要用名称推断只会更改一个应用；如实际操作为整机恢复，须告知玩家影响及回退成本。

备份容器的文件层加密与游戏存档本身的 AES/RSA 是独立的。保持目标原始备份及身份，不用源设备整机备份覆盖目标；确认工具能接收目标游戏文件、保留其他数据及原签名身份，再通过实际加载及正常新存档验签验收。独立格式研究可查 Manifest.db、MBFile 的 NSKeyedArchiver 元数据、文件长度、保护类别和文件密钥等；不要假设摘要一定存在或算法固定。仅在实际路线遇到相应问题时才深入这些格式，不必自行编写备份编辑器。公开指南尚无标准恢复实机结论，也不声称无需漏洞即可完成所有方向。

## 3. 工具是候选，不是依赖

| 用途 | 可选工具或参考 |
|---|---|
| Android 隔离研究与中转（推荐） | 支持 Root、ADB 和快照或独立备份的安卓模拟器；由 Agent 按当前兼容性自主选型 |
| Android 文件及调试 | [ADB](https://developer.android.com/tools/adb)、[MT 管理器](https://mt.cc/)、[Termux](https://github.com/termux/termux-app) |
| IL2CPP 及原生代码分析 | [Il2CppDumper](https://github.com/Perfare/Il2CppDumper)、[Cpp2IL](https://github.com/SamboyCoding/Cpp2IL)、[Ghidra](https://github.com/NationalSecurityAgency/ghidra) |
| 本地密码学及 BSON | [OpenSSL](https://www.openssl.org/)、[cryptography](https://cryptography.io/)、[PyMongo BSON](https://pymongo.readthedocs.io/en/stable/api/bson/) |
| iOS 已有授权容器入口 | WQFiles、[LiveContainer](https://github.com/LiveContainer/LiveContainer)；依赖系统/安装方式，非必须 |
| iOS 常规备份与恢复 | [Apple Devices 指南](https://support.apple.com/guide/devices-windows/welcome/windows)、[爱思助手](https://www.i4.cn/)、[iMazing 应用数据恢复](https://imazing.com/guides/how-to-export-backup-and-transfer-ios-apps-data-and-settings)、[iMazing 备份编辑](https://imazing.com/guides/how-to-edit-iphone-ipad-backup) |
| iOS 开源协议与解析 | [pymobiledevice3](https://github.com/doronz88/pymobiledevice3)、[libimobiledevice](https://github.com/libimobiledevice/libimobiledevice)、[iphone-manager](https://github.com/tmkaio/iphone-manager)、[备份格式参考](https://github.com/pmeenan/golemine/blob/main/docs/iOS-Backup-Format.md) |

Agent **应主动寻找更合适的替代工具**，先复用已安装工具，按当前文档、源码、维护状态、平台兼容性、许可证、预算及风险选择。不存在固定工具链。不要把工具网页的功能声明当作游戏实机验收；不要默认付费或安装未知二进制。缺少执行能力时，可在私人工作区自行编写最小适配脚本并验证，不必等待仓库更新。避免为玩家任务以外的候选路线扩展研究。

本仓库提供的 Python 工具只是可选的诊断与逻辑规划参考。若状态机返回 `no_public_import_adapter`，其含义是**仓库未内置该执行能力**，不是任务永远无法完成。Agent 可继续根据上述知识查找适用能力并独立验证；不得伪造状态、跳过真实写入门槛或上传私人材料。仅当缺少实际必要条件且无可行替代时报告具体阻塞。

## 4. 从玩家请求到结项：独立执行检查表

本表是手动路线的主线，而不是新增研究任务或软件依赖。Agent 自己完成电脑端工作，只让玩家执行登录、授权、正常游戏操作及必须由本人确认的恢复。每阶段在私人工作区记录实际输入、输出、依据、状态和下一步；可沿用已有工具，也可直接记录 Markdown 检查点。官方直迁成功时跳过不适用阶段。

| 阶段 | 输入 / 玩家操作 | Agent 产出与通过条件 |
|---|---|---|
| 0. 确定目标 | 源和目标渠道、版本、现有进度、希望保留的内容 | 选择最短路线，明确官方直迁是否适用、目标原有进度如何保留 |
| 1. 取档 | 源设备正常保存；无 Root 时按入站云桥恢复到模拟器；iOS 按可用备份入口 | 源主档、备份档、可用恢复依据及进度观察；核对恢复方向及内容，不把截图当文件 |
| 2. 目标初始化 | 目标游戏正常启动、完成必要教程、正常游玩或设置操作触发保存，退出后再打开 | 独立目标主档、备份档及版本/身份/进度基线；iOS 若使用加密备份路线，在初始化后制作目标备份 |
| 3. 准备读取与接收 | 现有两端正常样本及可用工具 | 分别验证 AES、BSON、目标 RSA 身份（如适用）、实际导入入口、主备档与回滚策略；接收条件未知时先解决该缺口 |
| 4. 数据合并 | 已验证的两端完整 BSON | 按 [进度映射](../knowledge/technical/progress-mapping.md) 得到目标完整文档和预期差异清单；目标独有记录、身份、权益及未知数据保留 |
| 5. 离线产物 | 完整目标 BSON 及已确认的目标密码学契约 | 由本地适配器构建候选；独立回读验证类型、内容及目标完整性，未通过不进入实机 |
| 6. 导入 | 玩家确认具体覆盖/恢复范围；目标游戏不再并发写入 | 使用已验证的接收方式；记录实际写入文件及回读结果，不覆盖独立原始备份 |
| 7. 本地验收 | 玩家启动、查看进度、完全退出重启、正常触发新保存 | 成绩、角色、iM、OS 等按需求核对；新保存后的文件和再次启动正常，必要时验签 |
| 8. 云桥出站 | 玩家确认当前本地进度正确、云同步方向与覆盖范围 | 目标模拟器正常上传，目标真机通过同渠道官方功能恢复并核对；iOS 按需恢复日常云同步 |
| 9. 结项 | 玩家确认实际结果 | 原档、目标基线、候选/最终文件和验收报告在私人工作区保存；清楚记录未迁移内容与未验证步骤 |

### 目标签名能力准备（在构建候选之前）

Android：在真正承担接收任务的目标安装实例上建立基线，调查当前保存调用使用的签名服务与应用身份。Root 模拟器有利于建立可控环境，但不能假定普通 ADB shell、另一应用或源安装实例拥有目标 AndroidKeyStore 权限。优先评估应用正常保存能力或适用的本地授权适配器，按 [密钥生命周期](../knowledge/technical/key-lifecycle.md) 使用目标原档及可信公钥确认身份。若仅能在模拟器完成签名，真机应通过同渠道官方恢复取得进度，而非直接假设模拟器签名通用。

iOS：先取得目标安装实例生成的正常存档，再根据现有入口选择应用正常签名能力或本人加密设备备份的候选能力。若使用备份，应是目标初始化后的备份，而不是源端或其他签名身份的备份；备份密码仅在可信本地工具输入。先核验目标原档与候选签名身份的对应关系，再决定是否可以构建候选。标准备份恢复仍需独立验证接收范围和恢复后的签名身份；不为此默认安装侧载软件。

所有平台先以正常样本验证签名契约与身份，再进入目标适配器。不要把 AES 共用、Root 可读文件或备份可解析当成目标签名能力。签名无法建立时报告确切缺口，保留已完成的读取与映射工作；只对当前任务调查可行替代。

### 主档、备份档与回退

历史主档名为 `save_data_00`，历史备份可位于 `SaveBackups/<版本>`；以当前实际目录和游戏保存行为为准。独立保存目标原始主档及全部相关备份，不把游戏内滚动备份作为唯一回退。记录每个文件的角色、时间、完整性和对应版本。主备不一致可能只是正常的历史快照，不能据此判定损坏；不要盲目把同一候选复制到所有版本目录。导入计划必须说明主档和备份各如何处理、游戏何时可能自动恢复旧档、如何恢复独立原件。发现旧进度回弹、损坏提示或签名身份变化时停止后续保存及云同步，保留现场，从最后通过的检查点定位原因。不要以卸载游戏、清除系统密钥或删除云档作为默认回退。

### 云桥每一段独立验收

入站记录源真机实际进度、上传反馈、模拟器恢复后的相同已玩谱面及角色/剧情、模拟器独立备份；出站记录目标模拟器本地验收、目标渠道上传反馈、真机实际恢复和真机自主保存。每段分别标记 `pass / fail / blocked / not_tested / not_applicable`。不以同一设备显示云开关 ON 或上传提示代替另一设备真实恢复。出现覆盖方向不明、空档或旧档冲突时暂不选择覆盖，由玩家确认正确版本；不要求为证明云恢复而删除唯一有效本地档。

### 内置状态机与自主适配的接续

`tools.session` / `tools.next_step` 只跟踪内置诊断与官方路径，`blocked/no_public_import_adapter` 是其能力边界。此时将已确认事实带入本节独立检查表，在私人记录中标明 `bundled_planner: blocked` 与 `local_route: investigating`；有实际证据后才推进相应本地阶段，保持原工具状态不变。每个检查点保存证据位置、适配器版本或来源、未解决条件及下一项必要行动。完成后按 [验收](../knowledge/acceptance.md) 和 [排错](troubleshooting.md) 结项；无需反复调用必然返回相同阻塞的状态机，更不能通过虚报官方路线来继续。换 Agent 时交接私人记录与原件位置，不重复已完成阶段。

## English summary

This is a reference guide, not a fixed toolchain or a universal executable. Prefer official transfer. Independently establish source access, a normal target baseline, compatible data semantics, target signing identity where applicable, and a verified reception/rollback mechanism. Root-capable Android emulators with ADB are recommended, but optional, isolated research and staging environments for non-official routes involving Android. Choose the tool dynamically, reuse an adequate existing environment, and verify channel compatibility and rollback support. For a non-rooted Android phone, prioritize a same-channel official cloud bridge when available: upload verified source progress, restore it into an isolated rooted emulator, verify and back up the restored data, perform the local migration on an independently validated target installation, then use the target channel’s official cloud service to restore to the target Android phone if supported. Guard against an empty or stale installation overwriting the cloud; obtain approval for any conflict resolution and verify actual recovery. Each cloud leg is optional and needs independent validation. Cross-channel and Android/iOS cloud interoperability must not be assumed. An emulator cannot sign for iOS or automatically access every phone. Standard encrypted iOS backup and recovery is a candidate route; application-data selection does not guarantee app-only restoration, and device-level recovery can affect other data. Preserve target identity and unrelated files; independently verify post-restore saves. The guide does not establish end-to-end emulator or standard iOS restore compatibility.

Use the table above as starting references only. Actively research better maintained and more compatible replacements, reuse installed tools, prefer standard documented interfaces, and implement small local adapters when appropriate. The bundled diagnostic planner's `no_public_import_adapter` means no bundled implementation, not an inherent impossibility. Continue with independently verified local capabilities when available; do not falsify the built-in planner state. Never require optional research, expose secrets, or extend the task beyond the player's goal. Obtain explicit approval before an actual overwrite or restore.

For a complete non-official route, follow section 4 as the independent checkpoint workflow: initialize and back up the real target, establish target signing readiness, reconstruct the full target BSON (not a logical observation), independently check the candidate and its reception/rollback plan, then validate local loading, normal saving and each required cloud bridge. The companion progress-mapping reference lists historical field leads, not a universal write whitelist. Preserve the original bundled planner result while tracking the independently validated local workflow; do not repeat an unchanged blocked state.
