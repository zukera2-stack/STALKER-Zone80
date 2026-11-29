# GitHub legacy archive index — 29.11.2026

Main integration #52 merged as `306c3b3166daf0f82711645fc155c2752f6243ce`. Stage001 PARTIAL. The 16 old PR heads are not ancestors of main, unlike the 13 previously closed map-lineage PRs. Their Git history is retained on original branches and ten verified remote archive tags. Do not merge old branches wholesale; reuse specific tested artifacts only if the current Issue requires them. This is repository triage, not line-by-line code acceptance.

| PR | Preserved ref | Disposition |
|---|---|---|
| [#9](https://github.com/zukera2-stack/STALKER-Zone80/pull/9) | [archive/pr-9-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-9-20261129) | GM environment report; historical evidence only, current GM 26.2 policy in D09. |
| [#10](https://github.com/zukera2-stack/STALKER-Zone80/pull/10) | [archive/pr-10-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-10-20261129) | GIS tile audit; historical evidence only. |
| [#12](https://github.com/zukera2-stack/STALKER-Zone80/pull/12) | [archive/pr-12-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-12-20261129) | GIS synthetic tile reproducibility tools; reuse only for concrete future regression. |
| [#14](https://github.com/zukera2-stack/STALKER-Zone80/pull/14) | [archive/pr-16-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-16-20261129) | GRM modular synthetic export; exact head ancestor of PR #16. |
| [#16](https://github.com/zukera2-stack/STALKER-Zone80/pull/16) | [archive/pr-16-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-16-20261129) | Combined synthetic TB/GRM import tooling; not a current production route. |
| [#17](https://github.com/zukera2-stack/STALKER-Zone80/pull/17) | [archive/pr-17-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-17-20261129) | Early Arma skill and CI. Current skill exists in main with changed contents; compare before reusing its old CI. |
| [#18](https://github.com/zukera2-stack/STALKER-Zone80/pull/18) | [archive/pr-18-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-18-20261129) | Early TB launch diagnostics; historical. |
| [#19](https://github.com/zukera2-stack/STALKER-Zone80/pull/19) | [archive/pr-19-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-19-20261129) | Early TB graphics diagnostics; historical. |
| [#20](https://github.com/zukera2-stack/STALKER-Zone80/pull/20) | [archive/pr-20-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-20-20261129) | Standalone D3D9 probe; retain for future concrete graphics incident only. |
| [#22](https://github.com/zukera2-stack/STALKER-Zone80/pull/22) | [archive/pr-33-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-33-20261129) | Read-only UIA inventory; ancestor of #33. |
| [#24](https://github.com/zukera2-stack/STALKER-Zone80/pull/24) | [archive/pr-24-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-24-20261129) | Issue-first policy already implemented in current AGENTS and AGENT_START; no old file overwrite. |
| [#25](https://github.com/zukera2-stack/STALKER-Zone80/pull/25) | [archive/pr-33-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-33-20261129) | SOAK preflight; ancestor of #33. |
| [#27](https://github.com/zukera2-stack/STALKER-Zone80/pull/27) | [archive/pr-33-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-33-20261129) | SOAK Windows job/cleanup; ancestor of #33. |
| [#29](https://github.com/zukera2-stack/STALKER-Zone80/pull/29) | [archive/pr-33-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-33-20261129) | SOAK retry; ancestor of #33. |
| [#31](https://github.com/zukera2-stack/STALKER-Zone80/pull/31) | [archive/pr-33-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-33-20261129) | Partial Windows SOAK; ancestor of #33. |
| [#33](https://github.com/zukera2-stack/STALKER-Zone80/pull/33) | [archive/pr-33-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-33-20261129) | Final durable SOAK diagnostic lineage; owner paused general SOAK, retain as evidence only. |

PR [#53](https://github.com/zukera2-stack/STALKER-Zone80/pull/53) has one independent documentation commit f869bf1897b74d9ccf7818a084cb757391e83a57. Its additions contain the superseded Desktop Commander prohibition and old execution context. Do not merge it unchanged. Keep open for targeted review/reconciliation of optional Superpowers methodology with D10; plugin activation and behavioral QA remain untested.

Previous 13 ancestor PRs are integrated through #52. All branches remain intact. Historical cloud acquisition workflow is moved out of .github/workflows; its bytes remain in tools/map001/historical-public-geodata.yml and Git history. Do not dispatch it; D09 GM-only remains authoritative.

### Optional methodology — PR #53

Original commit f869bf1897b74d9ccf7818a084cb757391e83a57 is retained in [archive/pr-53-20261129](https://github.com/zukera2-stack/STALKER-Zone80/tree/archive/pr-53-20261129). Its useful bounded RED/GREEN/review guidance is reconciled in the existing autonomy skill; obsolete permissions and channel instructions are not adopted. No plugin install or behavioral/native QA.
