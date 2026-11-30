# Changelog

## 0.2.0 (professional-level pass)

**Science / protocol**
- Quality-feature set (`all` vs `no_amp`) is chosen on validation data per seed (`--q-features auto`); the alternative is reported as `abl:q_alt_features`.
- Threshold-free FROC columns (FROC@1, FROC@2, pAUC over FAR 0.25-4) for matched-FAR comparison; per-seed win counts and `per_seed.csv`.
- Development seeds (`--seed-start 100`) separate from reporting seeds; hyper-parameters (quality model, stacker regularisation) explored there; defaults unchanged.
- Reporting now uses 5 seeds. New finding documented: learned fusion helps in clean/degraded/silent-RF but fails under shift.

**Engineering**
- 15 unit tests and a CLI smoke test (`python -m unittest discover -s tests`), including a leakage guard (quality features are a pure function of measurements) and a regression test for the earlier indexing crash.
- `pyproject.toml` with a `murasid-sim` entry point; CI matrix for Python 3.10-3.12 plus JavaScript syntax and `replay.json` schema checks.
- `docs/MODEL_CARD.md`; limitations and protocol updated.

**Dashboard**
- Shows the fixed-fusion probability next to the learned-fusion probability when replaying simulator output.

## 0.1.1 (review follow-up)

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

## Packaging and verification
- Added `pyproject.toml` and the `murasid-sim` console command.
- Added 16 automated tests across simulator, statistics, fusion, and CLI output.
- Added the research model card and five-seed report with per-seed results and provenance.
- Tightened validation wording and closed file handles in the CLI smoke test.

## GitHub Actions runtime refresh
- Updated CI and Pages workflows to current action majors using the Node.js 24 runtime.

## Dashboard version label
- Synchronized the displayed dashboard version with the packaged simulator release (`0.2.0`).

## Research presentation updates
- Added matched-FAR comparison alongside detection and realized FAR.
- Added a per-seed shift comparison plot with realized FAR for both systems.
- Connected the dashboard to the study question across the four test conditions.
- Clarified the pooled five-seed results, seed-0 FROC figure and evaluation-only contribution.
