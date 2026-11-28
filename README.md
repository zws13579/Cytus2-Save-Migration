# Cytus II Universal Save Migration · Agent-first

**持续维护的 Agent 跨平台存档迁移指南**

帮助玩家迁移本人已有的 Cytus II 游玩进度，覆盖 Android（TapTap / Google Play）与 iOS（App Store / 侧载）的候选路线。这里提供可复用的技术知识、操作指南与可选诊断工具，不是一键迁移软件，也不是 Rayark 官方项目。

[English](README_EN.md) · [Agent 入口](AGENTS.md) · [完整迁移指南](workflows/agent-guide.md) · [兼容矩阵](compatibility.json)

## 普通玩家怎么用

准备电脑、能正常运行的源端和目标端游戏以及本地备份空间。将本仓库交给能访问本地文件的 Agent（例如 Codex、Claude Code），让它阅读 [AGENTS.md](AGENTS.md)。

可以直接发送：

> 请阅读此仓库 AGENTS.md，协助我迁移自己的 Cytus II 游玩进度。先确认源端、目标端、版本、云存档和备份条件，再选择最合适的路线与工具。优先官方迁移，先只读检查，任何覆盖前让我确认。不要修改购买权益、货币或目标身份。最终分别报告本地验收、云上传及跨设备恢复结果。

**推荐准备项：支持 Root、ADB 和快照或独立备份的安卓模拟器。** 涉及 Android 的非官方路线时，优先考虑通过同渠道官方云存档将无 Root 源手机的进度恢复到模拟器；经验证的本地转换完成后，如果目标 Android 渠道支持云同步，可通过该渠道回传真机。模拟器可选，不固定品牌，不要求 Root 日常使用的手机。必须核对每段同步方向及实际恢复结果，不假定跨渠道或跨系统云互通。

有源设备就不要先卸载。iOS 标准加密备份及恢复是候选路线，需核验实际接收能力和恢复影响。模拟器全链路及标准 iOS 恢复均尚未独立实测。

## 迁移流程

1. 识别两端环境，优先官方同步；否则选择授权取档方式。
2. 取得源端进度及独立备份，初始化目标游戏，完成必要教程及正常保存。
3. 确认实际容器格式、数据语义、目标签名身份和接收能力。
4. 在目标完整基线上合并已验证的进度，保留目标身份、未知字段、购买权益和货币。
5. 独立回读核验候选产物与回滚条件，获得具体覆盖确认后再导入。
6. 验收实际进度、退出重启和正常保存；按需独立验证云上传与跨设备恢复。

完整输入、操作与通过条件见 [独立执行检查表](workflows/agent-guide.md)。仓库没有内置实际解密、签名或导入适配器。Agent 可以自主选择或验证合适的本地工具，内置状态机的 `no_public_import_adapter` 不代表其他路线不可能。

## Agent 技术索引

| 任务 | 参考入口 |
|---|---|
| 开始或续接任务 | [快速入口](workflows/quick-start.md)、[会话检查点](workflows/session.md) |
| 平台路线与适配边界 | [平台说明](workflows/platform-notes.md)、[迁移工作流](workflows/migrate.md)、[适配契约](adapters/contracts.json) |
| 容器、AES、RSA、BSON 与云端证据 | [技术知识库](knowledge/technical/README.md)、[机器可读索引](knowledge/technical/index.json)、[密钥生命周期](knowledge/technical/key-lifecycle.md) |
| 从零推导路线及新版本再验证 | [路线重建](knowledge/technical/route-reconstruction.md)、[方法论](knowledge/methodology/README.md)、[分诊](knowledge/methodology/diagnostic-triage.md)、[布局假设](knowledge/methodology/layout-hypotheses.md)、[受控对照](knowledge/methodology/experiment-reconstruction.md) |
| 数据映射及逻辑转换 | [进度映射](knowledge/technical/progress-mapping.md)、[BSON 观察](adapters/bson-observation.md)、[观察协议](adapters/normalized-observations.md)、[转换计划](adapters/conversion-plan.md)、[回读](adapters/result-verification.md)、[合成贯穿示例](knowledge/technical/worked-example.md) |
| 本地辅助工具 | [工具手册](workflows/local-tools.md)、[读取与冲突预审](workflows/adapter-handoff.md) |
| 验收和异常 | [验收标准](knowledge/acceptance.md)、[排错](workflows/troubleshooting.md)、[证据范围](evidence/README.md) |

工具可替换，不必等待仓库开发执行器。根据当前版本、系统及用户环境选择合适工具，只处理当前任务需要的缺口。

## 可选命令

Python 3.10+，标准库，无需 pip：

```sh
python tools/plan.py android_taptap ios_appstore --target-version unknown
python tools/audit_save.py /path/to/your-local-copy.zip
python -m tools.next_step SESSION.json
python -m unittest discover -s tests -v
```

实际文件路径和会话 JSON 应位于仓库之外的私人工作区。诊断、逻辑转换计划、合成测试和声明状态都不等于真实游戏存档或实机验收。

## 项目状态与贡献

- 直接克隆或读取仓库 `main` 获取最新指南；已有副本可用 `git pull` 更新。需要复现时记录 Git commit，无需等待单独的 Release。
- 跨平台 CI 覆盖 Windows、macOS、Ubuntu 上 Python 3.10 / 3.13；以当前提交的 Actions 结果为准。独立 Agent 场景和普通玩家实际任务尚未验收。详见 [发布状态](docs/release-status.md)、[独立评审](evaluation/README.md)。
- [贡献规范](CONTRIBUTING.md) 与 [隐私政策](docs/publication-policy.md)：不要上传个人存档、账号、密钥、整机备份或原始日志。完整验收报告留在本地；公开摘要需人工确认。
- 版本演进见 [CHANGELOG](CHANGELOG.md)。项目原创代码和文档采用 [MIT License](LICENSE)；第三方游戏、素材及其他第三方权利不在授权范围内。不提供游戏、DLC 或购买权益修改。
