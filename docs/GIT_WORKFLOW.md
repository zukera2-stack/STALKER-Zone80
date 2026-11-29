# Repository workflow

**Действующие правила 29.11.2026:** [PROJECT_DECISIONS.md](PROJECT_DECISIONS.md) + [AGENT_START.md](../AGENT_START.md) + current_package. PR #52 merged into main (306c3b3166daf0f82711645fc155c2752f6243ce). New work starts from current main; verify actual HEAD. Dirty or behind checkout: no automatic pull/reset/overwrite. Исторические checkpoints ниже — справка, не задания.
main is the stable reviewed foundation. Work in feat/*, fix/* or audit/* branches, make pull requests and keep verifiable commits. No force push, no unreviewed upstream GRM vendoring and no automatic merge for high-impact generation changes. Never commit addon binaries, large GIS data, credentials, cache or game builds.

Review checks: Python standard-library validation, source/asset allowlist, traceable configuration, no claims of in-game performance without evidence. Keep overrides small and reviewed; raw input remains local and immutable.

A local Cursor clone of the project must stay separate from an upstream ArmaRealMap clone. If experimentation needs upstream changes, preserve the original commit hash and do it in a dedicated patch branch; check the upstream license before publishing code.

## Integration and future branch discipline (2026-11-29)

- PR #52 merged into main as the integration baseline for the existing map lineage; Stage001 remains PARTIAL. The 13 ancestor PRs #36, #37, #38, #40, #41, #44, #45, #46, #47, #48, #49, #50 and #51 are already included in its Git history. Do not merge them separately. Their branches and discussions are retained as evidence.
- Immutable-by-policy rollback reference: archive/pre-integration-20261129 at da9d6bfbc566aa5f34a0e717325b09a34f17b76a. Do not move or delete it.
- Before integration: exact HEAD green foundation CI, review the entire main-to-head diff and protected-data exclusions; preserve all independent work. PR #53 archived unmerged; its bounded guidance reconciled in #55. #54/#55 merged, no old stack execution. Merge requires a separate owner decision under AGENTS.md. A code integration is not a map release, runtime acceptance or stage promotion.
- Integration completed; do not extend the old dependent PR stack. Start new bounded changes from current main, one short-lived branch and PR per functional package. Review and integrate each accepted package before branching dependent work; do not use force push or squash away measured commit history.
- Do not merge new packages without explicit approval, never overwrite a dirty checkout; check actual remote HEAD and record base/head SHA.

## Historical draft-stack discipline (audit 2026-11-24)

**Historical statement as of 24.11, superseded by merged PR #52.** MAP Draft stack: #36 → #37 → #38 → #40 → #41 → #44; earlier cloud heightmap PR #43 was CLOSED unmerged. A dependent documentation audit PR was based on #44. A successful CI check on a draft head does not indicate a merge or Windows runtime. For current work, always record **base branch + base SHA, head branch + exact head SHA**, review changed files, rebase only with explicit instruction. Never use a stale issue comment SHA as authoritative without verifying the PR head. If intended files exist only in a nonmerged PR, fetch them from that ref; **do not assume they are in main**.

After an accepted operation: update one active Issue, `docs/PROJECT_STATE.yaml`, `docs/REQUIREMENTS_MATRIX.md`, `docs/VERIFICATION_LEDGER.md` and, only when policy changes, date-stamped ADR. Do not bulk-close or automatically merge unrelated legacy Draft PR. See [Project Control](PROJECT_CONTROL.md) and [HANDOFF](HANDOFF.md).
