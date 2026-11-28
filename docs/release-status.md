# 项目状态与验收边界 / Project status

本项目持续维护 Agent 知识库、操作指南、逻辑规划及只读诊断工具，不是独立执行所有方向的一键迁移器。以 `main` 为最新入口；Git commit 用于精确复现，CHANGELOG 记录重要变更。无需定期打标签或创建 GitHub Release。

## 已验证的发布准备基线

| 项目 | 状态 |
|---|---|
| 知识库入口、技术索引及流程 | 已审查；本地候选包链接检查通过 |
| 工具回归 | 283 项自动化测试通过 |
| 文件完整性 | 117 个文件与发布白名单一致；24 个工具及 22 个测试文件保留 |
| 隐私预检 | 通过；不等同匿名性证明 |
| 跨系统 CI | 六组通过：Windows、macOS、Ubuntu × Python 3.10、3.13 |
| 许可 | 原创代码及文档采用 [MIT](../LICENSE)，不覆盖第三方权利 |

远程发布准备基线提交为 `4c6568a`，Actions run 46137231871 已通过。此前 Windows 默认文本编码问题已修复。以上是已完成的基线证据；后续提交以自身 CI 结果为准，不继承旧提交的验收结论。仓库实际可见性以 GitHub 设置为准。

## 尚未验证的能力

| 项目 | 状态 |
|---|---|
| 独立 Agent 推导 | 未运行；见 [评审协议](../evaluation/README.md) |
| 普通玩家真实任务 | 未运行 |
| 模拟器云桥及 iOS 标准备份恢复 | 候选路线，未完成实机全链路 |
| 实际平台导入器 | 未内置；按玩家任务独立验证本地接收能力 |

以上缺口不妨碍知识指南本身公开，但不得将其标为通过。合成测试、声明状态、历史案例及逻辑转换计划均不能替代真实验收。

## 持续维护

仅在游戏版本变化、实际玩家任务、社区反馈、技术错误或工具兼容性问题需要时开展针对性维护。优先修正知识与操作衔接，保留现有辅助工具；不要求预先开发所有平台执行器或新增无关研究。任何新证据按 [隐私规范](publication-policy.md) 审查。历史版本见 [CHANGELOG](../CHANGELOG.md)。

This is a continuously maintained reference guide, not a universal executable. Clone or read main and record a commit when reproducibility matters. A separate GitHub Release is optional. The audited publication-preparation baseline passed all six CI jobs; subsequent commits require their own CI evidence. Independent agent trials, real player evaluations, emulator cloud bridges and standard iOS recovery remain unverified. MIT covers original project code and documentation only.
