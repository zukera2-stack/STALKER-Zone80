# MUD06A.1b — native Chrono 10.0.0, static contact comparison
2026-12-09 — **NATIVE_RUNTIME_PASS / STATIC_CONTACT_MEASURED / INITIAL_GEOMETRY_PASS / HOLD20_INCONCLUSIVE / ROLLING_NOT_RUN / OVERALL_PARTIAL**. Supersedes only the runtime availability blocker in MUD06A.1a; its independent geometry analysis is retained. No Arma, P:, map, production, D12 or main changes.

## Execution and provenance
ChatGPT Linux still cannot resolve GitHub/Anaconda, no pychrono installed. Alternative: one named standard public GitHub-hosted Ubuntu 24.04 job on existing draft PR #64 branch only, read-only contents permission, exact branch/path trigger, no self-hosted runner or PC. Official release conda package projectchrono/label/release/linux-64/pychrono-10.0.0-py312h98ab86c_0.conda, Python 3.12. Package build verified via conda list; upstream source pin from audit 9faf13dd8f1128dd75ed233a9627027b0422c3f7, binary not independently proven to match source SHA exactly. Logs contain explicit environment package URLs and baseline SHA256 cb31599ed84157c0155e8dabc6ace5750aeeecfbf079537c34d43a5b93e36275. Source and workflow pinned by run commits; no new native dependencies for Arma. Runner is ephemeral, not a persistent installation. Both jobs completed successfully.
- [R1 run 48282363513](https://github.com/zukera2-stack/STALKER-Zone80/actions/runs/48282363513), job 148228001916, head cd9816481b37d921319a64402e936b026816ce41. [Raw force records](../../tools/smart_mud/mud06a1/native_r1_results.json).
- [R2 run 48282893662](https://github.com/zukera2-stack/STALKER-Zone80/actions/runs/48282893662), job 148229840701, head 0c7225b752e1cb25fa79e95d90c4c2a19ccd8ad3. [Raw force and center history](../../tools/smart_mud/mud06a1/native_r2_results.json).
- Probe sources native_chrono_probe.py, native_chrono_r2.py, core_comparison.py in tools/smart_mud/mud06a1. Branch-only workflow .github/workflows/smart-mud-chrono-reference.yml; R1 original workflow preserved in its immutable run commit. No further launch triggered by these documentation/result paths. Do not merge this diagnostic workflow without review.
- Local comparison in ChatGPT Linux Python, baseline 26/26 and independent reference 7/7 PASS. Actual MUD06A.0 step() called 120 times per case with self-consistent prescribed footprint; geometry factor from MUD06A.1a unchanged. Six native mesh inputs verified exactly against GitHub R2 JSON. Reproduce: python tools/smart_mud/mud06a1/core_comparison.py tools/smart_mud/mud06a1/native_r2_results.json. Local script SHA256 9ba16cafaf510a07588baee2a0f3fc7a2fc1be86958866c25ea81adb3ad7823a. Local full comparison JSON SHA256 db0db1df0c206f319001175b6587b188e92078b7b0f9b1afd9058c1eb5631282 (generated from mesh-only input with equivalent fields). No changes to baseline code or physical coefficients.

## Experiment
Native Chrono ChSystemSMC + Bullet ray queries + veh.SCMTerrain in co-simulation mode. Fixed rigid cylinder radius .50 m, width .32 m; prescribed depths .03/.075/.14 m, two illustrative soil profiles firm/wet from MUD06A.1a, fresh terrain per case, Ke=1e8 Pa/m, R_damp=0, no bulldozing, dt=.001 s, no gravity and no solver-applied SCM forces (measured via GetContactForceBody). R1: 18 cases, nominal grid .08/.04/.02, five steps. R2: 18 cases, .02 grid, 20 steps (.02 simulated seconds, not a long physical time), cylinder at two ray offsets .10/.02 m and a generated closed 256-sided triangle mesh at .10 m. R2 asserts prescribed wheel position and finite force. This is native fixed-displacement test, NOT ChTireTestRig or a load-controlled rolling wheel.

## Force comparison
Mean absolute force error = abs(F_reference/F_native - 1). R1 first and fifth steps:
| Grid | First mean | Fifth mean |
|---|---:|---:|
| .08 m | 19.04% | 16.26% |
| .04 m | 3.32% | 77.99% |
| .02 m | 3.85% | 75.11% |

R2 first vs twentieth step:
| Collision representation | Initial error mean | Final error mean | Max abs force drift |
|---|---:|---:|---:|
| cylinder, offset .10 | 3.85% | 75.28% | 51.64% |
| cylinder, offset .02 | 4.05% | 76.87% | 56.92% |
| triangle mesh, offset .10 | 1.42% | 33.97% | 43.67% |

Mesh center penetration tracked prescribed depth within 5.34e-8 m in sampled steps; center pressure is nearly constant; total force still falls 7.90–43.67% across the six cases. Cylinder center depth deviations are mm-scale. Ray offset alone does not remove force drift. Cause of total force loss not proven: source-level hypotheses include near-threshold elastic/plastic contact sensitivity, contact perimeter/hull/ray precision, or pressure redistribution. No assertion that this is a confirmed Chrono bug or realistic relaxation. Must examine full spatial per-node pressure/contact coverage, repeat with lower elastic stiffness and convergence/step controls, plate control, then independent true load-controlled rolling rig. Do not tune physical soil params against ambiguous repeated fixed-depth force.

## Direct core comparison
Inverted measured native mesh force with either flat or geometry-corrected load root; then actually executed baseline soil_core.step 120 x .05 s with footprint/alpha at inverted z, moisture modifiers disabled, compaction gain zero and same coefficients. Compare predicted depth with native prescribed depth (not a measured load-controlled depth). No fitting to these six data points.
| Phase | Flat kernel mean/max absolute depth error | Geometry-corrected mean/max |
|---|---:|---:|
| First | 22.6313% / 23.0835% | 0.6496% / 0.9498% |
| Step 20 | 35.5363% / 46.4477% | 16.0163% / 30.4114% |

Six fresh-contact cases support geometry correction as candidate. Hold discrepancy still material. No dynamic traction, rolling resistance, tire torque/slip calibration or real-world soil measurements. Next MUD06A.1c: native plate + mesh load-controlled settling/unload and ChTireTestRig rolling (measure actual force/torque/speed/sinkage/contact, step/grid convergence, independent holdout). SURF3/C4A remain independent Arma gates. No merge or stage promotion.
