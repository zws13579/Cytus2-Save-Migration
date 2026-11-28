# v0.4：文件读取适配与进度冲突计划

本阶段落实统一数据层的**读取与对照**部分。原始存档格式和目标平台签名不同，所以必须将文件证据、谱面观察、实际导入能力分别管理。三个工具都不会访问游戏容器或生成可导入存档。

## 1. 已导出存档的统一入口

在私人工作目录已有 `save_data_00` 原件的独立副本或其 ZIP 时：

```sh
python -m tools.export_adapter LOCAL_EXPORT.zip
python -m tools.export_adapter LOCAL_EXPORT.zip --public-pem LOCAL_TRUSTED_PUBLIC.pem
```

同一个接口支持原始文件与 ZIP，单一主档、同一容器下的 SaveBackups、CRC、观察到的外层结构、可选公钥验签。不会将 ZIP 解包到磁盘；多主档、重复归一化路径、路径穿越、非普通文件成员、加密压缩包、不相属的备份和超限文件会拒绝。`layout_reviewed` 不等于可导入，缺备份时不会假装存在；签名错误或不识别布局返回非零退出码。公钥来源仍需独立验证。玩家不具备已授权导出入口时停止，不要求上传真实档案或凭据。

## 2. 恢复基线重新核验

```sh
python -m tools.verify_workspace PRIVATE_BACKUP_DIRECTORY
```

用于 Agent 新会话或后续验收前，读取 `prepare_backups` 生成的私人 manifest 并核对两个文件的长度与 SHA-256。只能说明文件与现有清单一致，不证明清单未被篡改或恢复一定成功；应保留独立原件。任何缺文件、内容变化、清单路径异常都停止后续操作。

## 3. 跨渠道谱面冲突预审

```sh
python -m tools.reconcile_scores SOURCE_OBSERVATIONS.json TARGET_OBSERVATIONS.json CONFIRMED_MAPPING.json
```

沿用 `examples/source-scores.json` 和 `examples/target-scores.json` 的人工观察结构。映射格式见 `examples/chart-mapping.json`，仅在 Agent 与玩家明确核对了曲目、谱面及难度确实对应时标记 `confirmed_same_chart`；其他情况标 `unverified` 或不建立映射。名称相同不保证谱面相同，不做模糊匹配。每条源、目标谱面只能使用一次。

输出是本地观察项的零基索引和分类，不包含真实成绩值或账户数据：

- `source_score_higher`：源端观察成绩更高，供后续验收讨论；不是写入指令。
- `preserve_higher_target`：避免在迁移计划中忽略已有更高的目标成绩。
- `equal`：观察成绩相同。
- `review_mapping`、`review_target_chart_availability`：证据不足，不猜测或创建曲目。

未映射的源记录会进入待审查列表；目标独有记录不删除。`sample_plan_complete` 仅代表此批人工样本都有明确的对应关系，不代表已完成全量迁移、谱面语义或设备验证。不同渠道的购买权益、货币、角色及剧情不能由成绩推导。实际手动导入适配器仍缺失，原有会话阻塞条件保持不变。

## 4. Agent 决策

在确认环境和官方途径之后，先使用备份及读取适配器。如果源端、目标端已有游戏内成绩观察，执行映射预审；保留任何无法确认的差异。若只能通过外部、已验证的合法导入途径完成任务，仍需要该途径本身的验证和玩家确认；仓库不会生成写入包。最后按 `knowledge/acceptance.md` 进行真实实机验收。
