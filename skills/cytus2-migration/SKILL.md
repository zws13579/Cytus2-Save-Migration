---
name: cytus2-migration
description: Guide a player through authorized Cytus II save migration planning, backups, read-only diagnostics, and staged acceptance. Use for cross-platform or cross-device progress transfer and cloud sync troubleshooting.
---

For new or resumed tasks, read `workflows/quick-start.md` and run `python -m tools.next_step SESSION.json` on a private partial session. Load the returned references as needed.

Read repository-root `AGENTS.md` and `compatibility.json`, then `workflows/migrate.md`. Identify source and target channels and versions. Run the route planner and backup audit only on local copies. Prefer official transfer methods; stop at missing prerequisites. This preview does not include a write/import adapter. For acceptance use `knowledge/acceptance.md` and `schemas/acceptance.schema.json`; consult troubleshooting as needed. Do not ask the player to provide private files or secrets to a public service. Do not claim a historical case is independently reproduced by the user.

Use `workflows/session.md` and `python -m tools.session SESSION.json` for the next checkpoint. Keep actual session records outside the repository. The copy and score-sample tools do not perform import or independently establish device success.

For v0.3, read `workflows/local-tools.md`. The tools can prepare verified copies outside the repository, compare existing authorized BSON exports, check historical-format signatures against a supplied public key, and validate report consistency. Do not infer import readiness or independent verification from these results.

For unknown versions, reverse routes or tool failures, load `knowledge/methodology/README.md` and `revalidation-playbook.json`. Follow the read-only revalidation process before changing compatibility claims.

For controlled version revalidation, consult `knowledge/methodology/experiment-reconstruction.md` and use `tools.compare_experiment` only on existing authorized plaintext exports. The result identifies patterns, not causality.

公开贡献应使用 `python -m tools.public_summary LOCAL_REPORT` 生成最小摘要；完整报告留在私人工作区。摘要仍须人工确认。

For a new version or failed tool, use `knowledge/methodology/diagnostic-triage.md` and `python -m tools.triage CASE.json` with a private case record. The result selects a diagnostic, not an import action.

For framing changes, read `knowledge/methodology/layout-hypotheses.md` and use `tools.probe_layout` with private declared samples. No consistent candidate establishes cryptographic validity or import readiness.

For technical reasoning load `knowledge/technical/index.json` and the relevant module in `knowledge/technical/README.md`. Use `adapters/conversion-plan.md` for non-executable mapping designs. The reference describes conditional models, not verified compatibility for new versions.

For normalized progress mapping, read `adapters/normalized-observations.md` and run `python -m tools.plan_conversion SOURCE TARGET MAPPING` on private observation copies. Preserve target-only and protected records. The plan is not a save, and all mapping assertions require independent evidence.


## Conversion result verification / 转换结果回读

Read `adapters/result-verification.md`; use `python -m tools.verify_conversion SOURCE TARGET MAPPING PLAN AFTER` only with independently acquired observations. A matching observation is not import or device acceptance.

If `plan_conversion` reports `record_shape_mismatch`, consult `adapters/normalized-observations.md`, check both observation schemas and preserve target-specific fields. Recompute older plans. Equal logical shapes do not establish raw BSON compatibility.

For new routes or a missing target interface, read `knowledge/technical/route-reconstruction.md`. Separate the read contract from the receive contract; do not demand plaintext or signature inputs if the supported official route suffices.

For practical platform routes and replaceable tool candidates read `workflows/agent-guide.md`. Actively select more suitable tools or independently validate local adapters; `no_public_import_adapter` describes the bundled planner, not inherent infeasibility. Obtain approval and verify reception and rollback before any overwrite.
