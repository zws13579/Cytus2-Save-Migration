# Cytus II Universal Save Migration · Agent-first

v1.0.0-rc.16 is a consolidated Agent-first guide release candidate for documentation and read-only diagnostics, not an end-to-end migration utility. The public compatibility matrix lists candidate directions, not independently verified version-specific routes. No import adapters or signing capabilities are included.

Start with the [practical migration guide and candidate tools](workflows/agent-guide.md). Tools are replaceable: agents should actively select better alternatives or independently validate local adapters as needed. A Root-capable Android emulator with ADB is a recommended preparation option for non-official routes involving Android, as an isolated research and staging environment. For non-rooted Android phones, prioritize a same-channel official cloud bridge when available, both to obtain source progress in the emulator and to return validated target progress to an Android phone. Verify synchronization direction and prevent empty or stale saves from overwriting cloud data; do not assume cross-channel interoperability. Reuse an adequate existing environment instead if available; no emulator is required for official transfer. Emulator end-to-end compatibility and standard iOS backup recovery remain unverified.

Give this repository to a local-file-capable agent and ask it to read [AGENTS.md](AGENTS.md). Identify source and destination, check versions and authorized access, preserve backups, prefer official transfer options, and request confirmation before overwriting anything. If a prerequisite is missing, stop at that stage and explain why. Never upload personal saves, credentials, device backups or raw logs.

Start or resume using [quick start](workflows/quick-start.md) and `python -m tools.next_step SESSION.json` with a private partial session (initially `{}`). Ask only the next necessary question, reuse confirmed observations, and load the returned references.

See [compatibility.json](compatibility.json), [workflow](workflows/migrate.md), [acceptance criteria](knowledge/acceptance.md), and [public evidence scope](evidence/README.md). Python 3.10+ standard-library checks are in `tools/`; run `python -m unittest discover -s tests -v` for synthetic tests. Chinese is the canonical workflow language for this initial version.

Unofficial research project. No game assets, purchase bypass or currency modification. License to be confirmed by the maintainer before public release.

Use [the checkpoint workflow](workflows/session.md) with a private session record outside this repository. `python -m tools.session examples/session.json` evaluates declared checks; `python -m tools.verify_copy ORIGINAL COPY` compares distinct files, and `python -m tools.compare_progress BEFORE AFTER` compares manually observed score samples. None performs import or independently proves device success.

For non-official routes, use section 4 of the [practical guide](workflows/agent-guide.md) as the independent end-to-end checklist, including target initialization, target signing identity, complete BSON reconstruction, backup handling and cloud bridge checks. The bundled planner does not control an independently validated local workflow.

## v0.3 local tools

See [local workflows (Chinese)](workflows/local-tools.md) for verified independent backup copies, read-only comparisons of existing BSON exports, RSA verification using a supplied public key, and consistency checks for community reports. These do not decrypt or sign saves, implement an import adapter, or prove device acceptance. Non-official cross-platform routes still require a separately validated capability.

## v0.4 read adapters and score reconciliation

See [adapter handoff](workflows/adapter-handoff.md) for raw/ZIP inspection, optional trusted public-key checks, rechecking private backup manifests, and explicit chart-mapping review. These tools do not produce import files. No platform import adapter is included.

## v0.5: version-independent reasoning

When a new build, an unverified direction, or a tool failure appears, load the [methodology index](knowledge/methodology/README.md) and its machine-readable playbook. The Chinese methodology covers layered route derivation, drift diagnosis, controlled observations, historical counterexamples and adapter revalidation. Agents may revise read-only adapters with regression tests; unknown does not mean impossible, and offline compatibility does not establish import readiness. No new import adapter is included.

## v0.6 Controlled experiment / 三样本对照

See [experiment reconstruction](knowledge/methodology/experiment-reconstruction.md). `python -m tools.compare_experiment BASELINE REPEAT ACTION` compares already available local plaintext BSON copies without writing a save. / 已有授权明文时可用此工具隔离背景变化与动作相关候选字段；不能据此证明因果或实际导入能力。

See the [publication and privacy policy](docs/publication-policy.md). Keep local diagnostic results private unless the contributor approves a minimized public report.

## Public contributions and releases
Keep complete acceptance reports local. `python -m tools.public_summary LOCAL_REPORT` creates a minimal review-only summary without free text or environment combinations. `python -m tools.build_public_bundle OUTSIDE_REPO.zip` builds an allowlisted review artifact; it never publishes. Manual review remains required.

## Diagnostic triage
Copy [the example](examples/revalidation-case.json) to a private workspace and run `python -m tools.triage CASE.json`. See [evidence-led triage](knowledge/methodology/diagnostic-triage.md). The tool proposes the next diagnostic and counterexample based on declared observations, never authorizes import, and does not independently verify results.

## Layout changes
For new-version format drift, see [layout hypotheses](knowledge/methodology/layout-hypotheses.md). Compare explicitly declared structural candidates using local normal and structural-negative samples. A consistent candidate is not proof of authentication or import compatibility.

## Technical reference and adapter design
The [technical reference](knowledge/technical/README.md) and [machine-readable index](knowledge/technical/index.json) cover framing, BSON semantics, progress mapping, platform capabilities, and cloud evidence. The [conversion-plan contract](adapters/conversion-plan.md) is a design interface, not an import implementation. It keeps target identity and unknown fields intact by design and requires independent validation.

## Normalized conversion planning
See [normalized observations](adapters/normalized-observations.md). `python -m tools.plan_conversion SOURCE TARGET MAPPING` produces a private, non-executable record-level plan with explicit target preservation and conflict handling. / 逻辑观察转换计划不生成游戏存档，不证明实际导入。


## Conversion result verification / 转换结果回读

Read `adapters/result-verification.md`; use `python -m tools.verify_conversion SOURCE TARGET MAPPING PLAN AFTER` only with independently acquired observations. A matching observation is not import or device acceptance.

## Independent agent evaluation / 独立 Agent 验收

See [evaluation protocol](evaluation/README.md). The synthetic scenario regression tests are not an independent model evaluation; actual fresh-agent trials are pending. / 合成场景测试不等于独立模型验收。

See [release status](docs/release-status.md) for the distinction between local checks and outstanding release gates. This is not a universal import utility.

The [worked example](knowledge/technical/worked-example.md) connects field observation, mapping and result checks using synthetic inputs only.

RC.5 adds a [BSON observation bridge](adapters/bson-observation.md) for locally confirmed scalar paths and types. It outputs a private observation subset for the planner, not an importable save.

## Batch progress observation (RC.6)

The [BSON observation adapter](adapters/bson-observation.md) accepts a reusable v2 collection descriptor for already readable BSON. Use confirmed dictionary keys or stable string fields, not array positions, as record identities. Relative scalar paths must match exactly; missing fields, conflicting identities and type changes reject the observation. The v1 descriptor remains supported. The output is a private observation subset, not a game save or proof of import capability.

## Logical shape compatibility
RC.7 requires equal recursive logical shapes for whole-record candidates. Extra or missing fields, differing scalar types and different array shapes require review. See [normalized observations](adapters/normalized-observations.md). This is not proof of BSON schema equivalence or safe import.

RC.8 supports explicitly confirmed scalar field mappings across different logical record shapes, preserving unmapped target observation fields. See [normalized observations](adapters/normalized-observations.md). It does not build game saves.

For new routes, see [route reconstruction](knowledge/technical/route-reconstruction.md). This reference does not supply a missing target receive interface.

RC.10: The reviewer ledger now requires a separate stage/status verdict. Independent model trials remain not run; the review kit is distributed separately from individual task bundles. / RC.10 新增独立的阶段与状态评审门槛，尚未执行独立 Agent 测试；评审套件与单题包分开发放。

[Platform key lifecycle and signature capabilities](knowledge/technical/key-lifecycle.md) describes historical packaged AES configuration, AndroidKeyStore, iOS Keychain, encrypted-backup boundaries, baseline public-key verification and signature framing. It is an adapter-design reference, not an executable encryption or signing adapter.
