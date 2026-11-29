# Model and data card: Murasid synthetic fusion study

## Purpose
Study, in simulation only, whether estimating the reliability of each sensor channel from its own measurements and fusing evidence over time preserves detection at a fixed false-alert rate when channels degrade or fail.

## Out of scope (do not use for)
Field detection, operational response, targeting, interception, or any claim about real airspace performance. The simulator does not connect to sensors and does not model real aircraft, weather physics, or adversaries.

## Data
Fully synthetic. Each episode is a time series of three scalar channels (acoustic, thermal, RF) with simplified noise, clutter events (birds, civil aircraft), optional silent RF targets, and four fault types. Hidden state (dust, wind, interference, fault flags, true reliability) is stored separately from the measurements and is used for evaluation and for the Oracle reference only. Generator parameters are illustrative and not calibrated to any sensor datasheet.

## Systems compared
Single channels; fixed-weight fusion (assumes independence); rule-based quality weighting; learned fusion (logistic stacker on out-of-fold sensor evidence and estimated quality, trained with random channel dropout); Oracle (receives hidden reliability; a reference, not a ceiling). Ablations remove the quality estimator, temporal confirmation, or channel-dropout training, and swap the quality-feature set.

## Protocol safeguards
Splits by episode and by disjoint seed ranges; cross-fitting for quality labels and the stacker; calibration and thresholds chosen on validation only; the quality-feature set is selected on validation; hyper-parameters are explored on development seeds that differ from the reporting seeds; false alerts per hour come from long target-free runs and carry exact Poisson intervals; paired bootstrap differences and exact McNemar tests with Holm correction.

## Known failure modes and caveats
- A quality estimator fed amplitude-bearing features partly measures target evidence rather than reliability; this can hurt fusion (see the ablation in `results/results.md`).
- Realized false-alert rates differ from the target because thresholds are fixed on validation; use the threshold-free FROC columns for matched comparisons.
- Independence is assumed across nodes in the multi-node experiment.
- Single synthetic generator: conclusions may not transfer to other generators, let alone real sensors.

## Reproducibility
`python murasid_sim.py --seeds 5 --out results` writes `run_meta.json` with arguments, library versions and hashes. CI runs unit tests and a CLI smoke test on Python 3.10-3.12.
