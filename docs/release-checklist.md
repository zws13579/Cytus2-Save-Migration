# 发布检查（维护者）

- [ ] 创建或确认 GitHub 仓库为 Public；确认仓库归属。
- [ ] 确认代码与文档许可。推荐原创代码 MIT、原创文档 CC BY 4.0；本预览没有替维护者作出许可授权。
- [ ] 只提交本预览清单中的文件；人工检查 staged diff。不要将原研究目录整体 git add。
- [ ] 运行 `python -m unittest discover -s tests -v`。
- [ ] README 明确说明缺导入适配器、候选路径的实际前置条件及证据限制。
- [ ] 发布标签与实际审查通过的版本一致；未发布时不宣称已打标签。
- [ ] 确认会话状态机不把声明、合成样本、历史路线升级为实机证明；检查所有手动导入标记仍为 false。

- [ ] 运行 `python -m tools.validate_report schemas/example-report.json`，确认贡献模板有效。
- [ ] 在 GitHub 实际运行 Windows/macOS/Linux CI；本地 Linux 通过不代表三平台均已验收。
- [ ] 确认备份工作区、真实公钥/档案和报告私人指纹均未纳入提交；合成公钥测试夹具明确标识。

- [ ] 执行 `python -m tools.reconcile_scores examples/source-scores.json examples/target-scores.json examples/chart-mapping.json`；确认只输出审查计划。

- [ ] 按 `docs/publication-policy.md` 审查关联风险；运行 `python -m tools.check_public_tree`；核对提交作者、历史及最终文件白名单。

- [ ] 运行 `python -m tools.build_public_bundle OUTSIDE_REPO.zip` 并检查 ZIP 内容；输出路径应在发布树之外且不存在。
- [ ] 公开贡献采用最小摘要，而非完整本地验收报告；单独确认是否需要渠道组合。

- [ ] 按 `evaluation/README.md` 完成实际独立 Agent 场景验收；自动分诊回归不替代此项。

- [ ] 以空白、部分及完整会话检验快速入口；确认证据缺失时不会自动填为通过，异常优先处理。

- [ ] 通过 `tools.prepare_evaluation` 构建单题任务包；在独立环境执行并记录真实答复和评审。

## 首次公开操作边界

在单独的新目录解包审查通过的发布 ZIP，不复制私人 Git 历史。确认实际提交清单、许可文件与仓库可见性后再提交；添加许可文件时同步更新白名单并重新执行检查。远程 CI 运行结果、独立 Agent 评审及尚未通过的项目应分别记录。不要先公开内部开发版，再通过后续提交删除私人内容。

如维护者决定在独立验收尚未完成时公开，仅以知识库与诊断候选版发布并保留未验证说明，不标记为通用迁移器。
