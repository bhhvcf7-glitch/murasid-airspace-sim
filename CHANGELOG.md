# Changelog (review follow-up)

## Simulator (`murasid_sim.py`)
- **Fixed a crash:** `M[idx, [sensor]]` returned a 1-D array; replaced with `M[idx][:, [sensor]]` (4 places).
- Multi-seed runs (`--seeds`), pooled across seeds; paired bootstrap differences vs `learned`; exact McNemar + Holm; exact Poisson CIs for false alerts per hour.
- New ablation `abl:q_no_amplitude` (quality estimator without amplitude-bearing features).
- `run_meta.json` with arguments, library versions and script/output hashes.
- `--export-replay` writes `web/replay.json` (one recorded synthetic episode per dashboard scenario).
- Docstring corrected (McNemar, not Wilcoxon).

## Dashboard (`web/`)
- Honest labels: "Experimental simulation" instead of "digital twin"; "animated preview" instead of "live".
- Replays `replay.json` when present (falls back to the scripted illustration).
- Fixed the target label resetting to T-01 on language switch; unified static HTML text with JS copy; removed the stray double period in the title.
- Respects `prefers-reduced-motion` in the 3D loop; added `:focus-visible` outline and a descriptive canvas label.

## Project
- Added CI smoke test (`.github/workflows/ci.yml`), minimum dependency versions, limitations and protocol updates, neutral Arabic wording in the README.
- Not changed: third-party CDN dependencies (Three.js, fonts) and licensing; both are decisions for the repository owner.
