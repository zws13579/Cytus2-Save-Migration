# 公开与持续维护检查（维护者）

## 首次公开

- [x] 创建独立 GitHub 仓库，确认归属并设置描述与 Topics。
- [x] 原创代码与文档采用 [MIT](../LICENSE)，许可证纳入白名单。
- [x] 发布准备基线 117 个文件与白名单一致，未复制私人 Git 历史；已核对提交者隐私邮箱及实际文件变更。
- [x] 发布准备基线通过 283 项测试、报告验证及隐私预检。
- [x] 发布准备基线的 Windows、macOS、Linux × Python 3.10/3.13 六组远程 CI 全部通过（Actions run 46137231871）。
- [x] README 说明没有内置导入器及候选路线的前置条件和证据限制。
- [x] 历史候选包已完成可重复构建验证；当前以 Git 文件树分发，不强制另行打包。
- [x] 采用持续维护的 main 分支作为指南入口，不要求 GitHub Release 或版本标签。
- [ ] 公开前核对当前提交的 CI 与实际文件树，人工确认公开范围；遵守 [隐私规范](publication-policy.md)。
- [ ] 由维护者将仓库设为 Public，并核对实际可见性。

## 后续维护

每次变更按需执行：

- 更新相关知识、流程及回归测试，保持白名单与实际文件一致。
- 运行 `python -m unittest discover -s tests -v`、`python -m tools.validate_report schemas/example-report.json`、`python -m tools.check_public_tree`，并检查当前提交的远程 CI。
- 检查改动和公开贡献的隐私边界；保持未内置的导入能力标记不变，除非有真实独立证据支持修订。
- 如需独立 Agent 评审，按 [评审协议](../evaluation/README.md) 在真实新会话运行，未运行不得计为通过。实机路线按实际玩家任务验证，不作为指南公开的强制前置条件。
- 重要变更记录在 [CHANGELOG](../CHANGELOG.md)。需要精确复现时记录 Git commit；如未来有独立分发需求，可选择创建 Release。

旧基线通过不替代新提交的验收；自动扫描也不证明匿名性。无需为公开指南而预先实现全部平台工具或扩大研究范围。
