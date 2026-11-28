# Cytus II Universal Save Migration · Agent-first

**Continuously maintained Agent-first cross-platform save migration guide**

A knowledge base, practical guide and optional diagnostics for moving a player's own Cytus II progress between candidate Android (TapTap / Google Play) and iOS (App Store / sideloaded) routes. This is not a one-click migration utility or an official Rayark project.

[中文](README.md) · [Agent instructions](AGENTS.md) · [Practical guide](workflows/agent-guide.md) · [Compatibility matrix](compatibility.json)

## For players

Prepare a computer, working source and destination game installations, and private backup space. Give this repository to a local-file-capable agent (for example Codex or Claude Code) and ask it to read [AGENTS.md](AGENTS.md).

Suggested prompt:

> Read AGENTS.md and help migrate my own Cytus II progress. Identify the source, destination, versions, cloud state and backup options. Prefer official transfer, select suitable tools, begin with read-only checks, and ask me before overwriting anything. Preserve destination identity, purchase entitlements and currency. Report local acceptance, cloud upload and cross-device recovery separately.

**Recommended optional preparation: a Root-capable Android emulator with ADB and snapshots or independent backups.** For non-official Android routes, consider a same-channel official cloud bridge from a non-rooted phone to an isolated emulator. After verified local migration, use the destination channel's official cloud service to return progress to an Android phone if supported. Check synchronization direction and actual recovery separately; do not assume cross-channel or cross-platform cloud interoperability. No particular emulator is required, and official transfer may need none.

Do not uninstall the source game before securing a backup. Standard encrypted iOS backup and recovery is a candidate route requiring separate confirmation of reception and recovery scope. Emulator end-to-end compatibility and standard iOS recovery remain independently unverified.

## Migration workflow

1. Identify both environments and prefer official transfer; otherwise select authorized source access.
2. Acquire and independently back up the source, initialize the destination, complete any required tutorial and trigger normal saving.
3. Establish the actual container, data semantics, destination signing identity and reception contract.
4. Merge verified progress into the complete destination baseline, preserving identity, unknown fields, purchase entitlements and currency.
5. Independently validate the candidate and rollback plan; obtain specific approval before import.
6. Check actual progress, restart and ordinary saving; verify cloud upload and cross-device recovery separately if required.

See the [independent checkpoint workflow](workflows/agent-guide.md) for inputs, actions and acceptance gates. No executable decryption, signing or import adapter is bundled. Agents may choose or independently validate suitable local tools. The bundled planner's `no_public_import_adapter` does not rule out another independently validated route.

## Agent reference index

| Task | Reference |
|---|---|
| Start or resume | [Quick start](workflows/quick-start.md), [session checkpoints](workflows/session.md) |
| Platform routes | [Platform notes](workflows/platform-notes.md), [migration workflow](workflows/migrate.md), [adapter contracts](adapters/contracts.json) |
| Container, AES, RSA, BSON and cloud evidence | [Technical reference](knowledge/technical/README.md), [machine-readable index](knowledge/technical/index.json), [key lifecycle](knowledge/technical/key-lifecycle.md) |
| New routes and version drift | [Route reconstruction](knowledge/technical/route-reconstruction.md), [methodology](knowledge/methodology/README.md), [triage](knowledge/methodology/diagnostic-triage.md), [layout hypotheses](knowledge/methodology/layout-hypotheses.md), [controlled experiments](knowledge/methodology/experiment-reconstruction.md) |
| Data mapping and logical conversion | [Progress mapping](knowledge/technical/progress-mapping.md), [BSON observation](adapters/bson-observation.md), [observation protocol](adapters/normalized-observations.md), [conversion plan](adapters/conversion-plan.md), [result verification](adapters/result-verification.md), [synthetic worked example](knowledge/technical/worked-example.md) |
| Optional local tools | [Local tools](workflows/local-tools.md), [adapter handoff](workflows/adapter-handoff.md) |
| Acceptance and troubleshooting | [Acceptance criteria](knowledge/acceptance.md), [troubleshooting](workflows/troubleshooting.md), [evidence scope](evidence/README.md) |

Some detailed technical references are in Chinese. Agents should select tools dynamically, reuse adequate existing environments and investigate only gaps relevant to the current player's task.

## Optional commands

Python 3.10+, standard library only:

```sh
python tools/plan.py android_taptap ios_appstore --target-version unknown
python tools/audit_save.py /path/to/your-local-copy.zip
python -m tools.next_step SESSION.json
python -m unittest discover -s tests -v
```

Keep real files and session records in a private workspace outside this repository. Diagnostic output, logical plans, synthetic tests and declared states do not constitute actual game saves or device acceptance.

## Status and contributions

- Clone or read the `main` branch for the latest guide; use `git pull` to update an existing clone. Record a Git commit for reproducibility. No separate Release is required.
- Cross-platform CI covers Windows, macOS and Ubuntu with Python 3.10 and 3.13; check Actions for the commit in use. Independent agent trials and real player task evaluations remain pending. See [release status](docs/release-status.md) and [evaluation protocol](evaluation/README.md).
- Follow the [contribution guide](CONTRIBUTING.md) and [privacy policy](docs/publication-policy.md). Never publish personal saves, credentials, keys, device backups or raw logs. Keep complete reports local; review minimized summaries before publication.
- Development history: [CHANGELOG](CHANGELOG.md). Original project code and documentation are licensed under the [MIT License](LICENSE); third-party games, assets and rights are not covered. No game binaries, DLC or purchase-entitlement modification is supplied.
