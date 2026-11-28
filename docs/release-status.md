# 发布验收边界 / Release status

当前候选版为 v1.0.0-rc.16，发布对象是 Agent 知识库、操作指南、逻辑规划和只读诊断工具，不是能够独立执行所有方向的迁移器。发布候选标识不等同 GitHub Release。

| 门槛 | 当前状态 | 核验方式 |
|---|---|---|
| 知识库入口与引用 | RC.16 本地检查通过 | 干净包入口、技术索引、工作流及链接 |
| 工具回归 | RC.16 基线 283 项通过 | 单元测试及报告验证 |
| 文件完整性 | RC.16 基线 116 文件与远端白名单一致 | Git 文件树逐文件核对；发布准备新增 LICENSE 并同步清单 |
| 隐私预检 | RC.16 基线通过 | 自动扫描与发布树审查；不保证匿名 |
| 跨系统远程 CI | RC.16 基线六组通过 | Actions run 46136292532；Windows、macOS、Ubuntu × Python 3.10、3.13 |
| 发布准备提交 CI | 须核对最新提交的结果 | 不将旧基线结果替代新提交验收 |
| 独立 Agent 推导 | 未运行 | 依照 [评审协议](../evaluation/README.md) 在真实独立会话中执行 |
| 普通玩家真实任务 | 未运行 | 实际任务验收 |
| 模拟器云桥接及 iOS 标准备份恢复 | 候选，未完成实机全链路 | 当前渠道、设备及实际恢复验证 |
| 实际平台导入器 | 未内置 | 本地 Agent 独立验证所需能力 |
| 项目原创代码与文档许可 | MIT | [LICENSE](../LICENSE)，不覆盖第三方权利 |
| 首次公开与 Release | 待执行 | 仓库设置与实际发布记录 |

首次远程 CI 中 Windows 默认文本编码导致一项测试出错；显式使用 UTF-8 后六组全部通过（基线提交 dcb740a）。发布准备仅整理首页、状态、检查表及许可，不改变工具功能或平台导入标记。

维护者可选择在独立 Agent 评审尚未完成时公开此有限范围的知识指南候选版，保留未运行和未验证标记，不宣称通用实机兼容性。后续版本演进见 [CHANGELOG](../CHANGELOG.md)。

The RC.16 baseline passed the six-platform/interpreter CI matrix after a Windows UTF-8 test fix. Check the latest release-preparation commit separately. Independent agent trials, real player evaluations, emulator cloud bridges and standard iOS recovery remain unverified. MIT covers original project code and documentation only. Public visibility and a GitHub Release are separate publication actions, not implied by a candidate version label.
