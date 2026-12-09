# MUD06A.1c — native rolling wheel, load feedback, directional contact
2026-12-09 — **NATIVE_ROLLING_CO_SIM_PASS (10/10 scoped gates) / INDEPENDENT_STRIP_COMPARISON_PASS / FULL_TIRE_RIG_NOT_RUN / GAME_NOT_RUN**. Continuation of MUD06A.1b in draft PR #64. No workstation, map, P:, Arma, production, D12/current_package or main changes. No merge.

## Reproducible execution
- [GitHub Actions run 48285742578](https://github.com/zukera2-stack/STALKER-Zone80/actions/runs/48285742578), job 148239797856, run head d2d25e197c520eb04ad55ce1f78db551abb7fb56. Final job success. Official PyChrono 10.0.0 py312h98ab86c_0, Ubuntu 24.04 ephemeral runner, branch/path restricted, contents read-only, no self-hosted machine. Prior R1/R2 native fixed-depth evidence retained.
- Source: [native_chrono_rolling.py](../../tools/smart_mud/mud06a1/native_chrono_rolling.py); [native_rolling_results.json](../../tools/smart_mud/mud06a1/native_rolling_results.json) contains all 10 records, sampled traces and residual soil nodes extracted from actual native job logs. Same release and baseline as MUD06A.1b.
- Independent 1D rolling strip and comparison: [rolling_reference.py](../../tools/smart_mud/mud06a1/rolling_reference.py), [compare_rolling.py](../../tools/smart_mud/mud06a1/compare_rolling.py). Executed in ChatGPT Linux using pinned MUD06A.0 and contact_reference.py. Reproduce in Python with NumPy/SciPy: python tools/smart_mud/mud06a1/rolling_reference.py ; python tools/smart_mud/mud06a1/compare_rolling.py tools/smart_mud/mud06a1/native_rolling_results.json . Numerical normal-force residual <0.001 N and depth difference <1e-5 m on doubling quadrature samples in six 2 kN synthetic cases; positive computed horizontal+rotational loss. No fit to native measurements. No changes to baseline source.
- Baseline input: 256-sided triangle mesh, R=.5 m, b=.32 m; two synthetic profiles firm/wet from prior independent reference. ChSystemSMC + Bullet + native SCMTerrain co-simulation. Native wheel kinematics imposed every step, rotation axis +Y, x velocity .6 m/s (2.16 km/h); q=(R*omega-v)/v commanded 0/.3/.6. Actual readback verifies translation and angular speed. This q uses vehicle-speed denominator, not normalized max-speed convention and not freely evolving slip.
- Native vertical force feedback: prescribed x and rotation, h controlled by low-pass measured native Fz minus load (20 ms filter, mobility 1/18000 m/(N s), velocity capped .25 m/s, depth limited .001–.42 m). Two seconds stationary settling followed by three seconds rolling, 1.8 m travel, report last 1.5 s. Native SCM force/torque read from GetContactForceBody; gravity zero and force application disabled in native co-simulation, vertical DOF external first-order load controller, NOT native mass/suspension integration or official ChTireTestRig. No bulldozing; no separate berm/soil-volume validation. All cases fresh terrain. Ke=1e8, damping=0. Grid .04/.02 m, dt .002/.001 s. Rut sampled at 15 centerline nodes behind wheel, excluding initial settling point. Plastic depth obtained via native GetNodeInfo.
- Acceptance criterion established in code: finite results, correct kinematics, abs(mean load error)<=10%, no depth clamp/no missing contact during run, nonzero retained plastic deformation. 10/10 pass, 8250 samples during averaging windows; max absolute mean load error 5.43975%, zero clamp/no-hit steps, all measured horizontal+rotational power losses positive. Native job success does not imply a release gate.

## Results: 6 primary cases, grid .04 m and dt .002 s
| Profile | q | Mean Fz (N) | Mean Fx (N) | Mean Ty (N m) | Mean wheel depth (m) | Mean retained plastic rut (m) | Horizontal+rotational power loss (W) |
|---|---:|---:|---:|---:|---:|---:|---:|
| firm | 0 | 1992.017 | -399.286 | 45.056 | .048383 | .047518 | 185.504 |
| firm | .3 | 1991.156 | 1031.157 | -659.561 | .049184 | .048256 | 410.221 |
| firm | .6 | 1990.391 | 1183.676 | -732.717 | .049826 | .048857 | 696.612 |
| wet | 0 | 1909.531 | -402.450 | -29.697 | .121780 | .116918 | 277.107 |
| wet | .3 | 1901.882 | 469.081 | -450.785 | .123966 | .118741 | 421.775 |
| wet | .6 | 1891.205 | 671.056 | -542.030 | .126404 | .120721 | 638.064 |
Wet 4 kN control, q=.3: Fz=3865.330 N, Fx=914.704 N, Ty=-989.806 Nm, depth=.194811 m, retained plastic rut=.187440 m, loss=995.274 W. Report both actual and target loads. Negative Fx at prescribed q=0 is net resistance at imposed nominal no-slip speed, NOT torque-free rolling resistance of a freely rotating tire. Positive Fx is native soil traction, not a second motor force for Arma. Loss = -(Fx*V+Ty*omega), excludes vertical feedback work; not total energy balance of coupled suspension. Wet .3 traction 54.51% below firm .3 under approximate target load. Soil profiles are illustrative, not site measurements.

## Resolution controls
At q=.3 and 2 kN: .04→.02 m grid with dt=.002, firm depth -0.729%, Fx +0.198%, torque -0.187%, power -0.769%, retained terrain height -0.674%; wet depth -0.096%, Fx +0.392%, torque -0.183%, power -0.566%, retained terrain height -0.046%. Wet dt .002→.001 at .04 m: depth +0.257%, Fx -0.258%, torque -0.071%, power +0.053%, retained terrain height +0.190%. Max difference 0.769% among tested mean Fz/Fx/Ty/depth/power/rut height quantities. This is a local convergence check, not an assurance for all wheel geometries, speeds, loading or grid phase. Grid .04 m is a candidate for near-contact, not for entire map.

## Independent directional contact model
At fresh leading edge the local penetration rises, pressure follows Bekker; behind axle the already plastically compressed soil unloads elastically (pressure nonnegative). This produces asymmetric support and normal-force moment. For each longitudinal sample x with wheel-relative vertical radius r=sqrt(R^2-x^2), tangent relative velocity v_rel=v-omega*r. Integrate accumulated displacement j along passage, use Mohr-Coulomb/Janosi-Hanamoto, sign of Ft opposes v_rel, compute Fz/Fx and Ty using point moment. Solve target measured mean Fz by brentq; no coefficient fitting. This is one-dimensional strip quadrature with uniform width, steady fresh pass, not a persistent 2D wheel solver. It replaces the symmetric full-footprint static assumption for this narrow rolling case, but does not explain the earlier fixed-depth hold drift. Baseline stationary code unmodified.
Compared against six primary cases using actual mean load (not command). Mean absolute/max errors:
| Metric | Mean | Max |
|---|---:|---:|
| Original symmetric static integration depth | 34.13697% | 35.47880% |
| Asymmetric rolling strip depth | 1.46392% | 2.54935% |
| Longitudinal Fx | 1.76209% | 3.75400% |
| Ty absolute (Nm) | 5.10890 | 10.68799 |
| Horizontal+rotational power loss | 1.27820% | 3.03483% |
| Retained plastic rut | 2.43467% | 5.82069% |
4 kN wet case: depth error +0.27997%, Fx +0.41815%, Ty abs 7.62009 Nm, power +0.96380%, plastic rut +3.99590%. Independent higher load case within same synthetic profiles and geometry; no claim of external real-world validation.

## Gate and next operation
MUD06A.1c controlled rolling co-simulation passes its scoped criteria. The planned true load-controlled native mass/suspension/ChTireTestRig and static plate/hold diagnosis remain NOT RUN. No actual free slip or free-rolling torque, reverse, speed sweep, mixed terrain, overlapping ruts, berms, stationary transition, actual field soil calibration, or Arma. Do not copy native net traction/normal forces into CarX (double count). Keep residual drag and dissipative impulse only after dry/native baseline comparison. Next MUD06A.2: integrate directional load/unload and contact-point shear into a separate offline kernel candidate; stable stationary/rolling transition, reverse, different wheel sizes/loads/speeds, retained rut history, two-wheel repeated track, controlled independent holdout. Continue native true suspension/hold gate separately; SURF3/C4A remain independent game gates. No production authorization.
