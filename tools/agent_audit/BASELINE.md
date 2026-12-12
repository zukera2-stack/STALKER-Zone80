# Initial audit, 2026-12-12

Reference main ce7c50c00611f0139a310b0a123d223a8580ae68.
The local roster and Concord list agreed on all eight IDs.

| ID | Roster and registry | Observation |
| --- | --- | --- |
| zone80-admin-supervisor | Match | Registry summary references retired zone80-admin |
| zone80-alive | Match | No ID discrepancy |
| zone80-mutants-core | Match | No ID discrepancy |
| zone80-mutants-assets | Match | No ID discrepancy |
| zone80-buildings | Match | No ID discrepancy |
| zone80-equipment | Match | No ID discrepancy |
| zone80-props | Match | No ID discrepancy |
| zone80-terrain | Match | Review D12 channel before adopting PR #65 |

The combined snapshot produced 0 critical findings and 60 warnings.
All nine tracked skill texts differed in each of six Windows checkouts after newline
and BOM normalization (54 comparisons). The global and project copies of
zone80-a3ds-modeling also differed. Four local skills were outside the reference
catalog: arma3-parallel-launch, zone80-a3ds-modeling, zone80-paths-lod and
zone80-tool-workflow. The retired ID reference accounts for the remaining warning.
A difference alone does not establish which version to adopt. Registration does
not verify activity or effective chat instructions. Private inputs are excluded.
