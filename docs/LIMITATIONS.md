# Limitations and claim boundaries

1. **Synthetic measurements:** Each modality is represented by one scalar channel with simplified target amplitudes and Gaussian noise. The simulator does not produce audio waveforms, thermal images, or RF spectra.
2. **No physical calibration:** Noise, attenuation, interference, target profiles, and fault rates are illustrative parameters. They are not measured from a real sensor or calibrated to a vendor datasheet.
3. **Not a 3D physical twin:** The website renders a 3D visual scene for demonstration. The Python experiment runner uses a one-dimensional timeline and simplified range-dependent signal profiles; the website scene does not drive the research engine.
4. **No field validation:** Results cannot establish detection range, field probability of detection, or operational performance.
5. **Estimated quality is a proxy:** It predicts whether a synthetic per-sensor decision is correct from features derived from the observed scalar channel. It is not a calibrated hardware-health estimate.
6. **Oracle condition:** The Oracle receives simulator-generated hidden reliability values. It is a diagnostic reference and may not be a strict upper bound for every metric.
7. **FROC selection:** A best point selected from test-set thresholds is optimistic. Use validation-only thresholds for primary reported results.
8. **Temporal dependence:** Frames within episodes are correlated. Confidence intervals and tests must resample or compare episodes, not treat frames as independent samples.
9. **Node experiment:** The current multi-node comparison uses fixed range offsets and independent synthetic noise. It does not model a real deployment geometry, shared weather field, communication latency, or optimize sensor placement.
10. **UI indicators:** The 3D dashboard uses rule-based synthetic values for interaction. They are not outputs from the Python research model.

Use language such as “in this synthetic simulation” when describing results. Do not claim field readiness, real-world accuracy, validated detection range, or novelty without independent evidence and a systematic literature review.


## Additional limitations (review follow-up)

- **Operating-point mismatch.** Thresholds are chosen on validation background runs, so the realized test false-alert rate differs between systems. Compare systems using the reported FAR confidence intervals; the FAR≤1 column is a test-set threshold sweep and exploratory only.
- **Persistent faults dominate background FAR.** Faults last until the end of an episode, so a single faulty background run can contribute a large share of alerts.
- **Quality features may carry target evidence.** `abs(x)` and `rms/noise` reflect target amplitude. The `abl:q_no_amplitude` variant removes them; interpret the quality estimator's benefit against that ablation.
- **Replay is one seed.** `web/replay.json` shows one recorded synthetic episode per scenario; the dust and wind scenarios are deliberately outside the training range.
- **Node fusion assumes independence.** E8 sums per-node evidence assuming independent weather, clutter and faults across nodes; real nodes share regional weather.
- **Dashboard dependencies.** The page loads Three.js and fonts from third-party CDNs; self-host them (and pin integrity hashes) for offline or privacy-sensitive use.

## Additional limitations (v0.2.0)

- **Learned fusion does not generalize to unseen conditions.** Under shift (dust and wind beyond the training range) it is worse than fixed fusion in 5 of 5 seeds on detection; it should not be described as robust to distribution shift.
- **Pooled tests overstate certainty.** Bootstrap intervals and McNemar tests pool episodes across seeds and ignore training variability; report between-seed SD and per-seed win counts alongside them.
- **FROC columns are threshold-free but evaluated on test data**, so they compare systems fairly with each other but are not an unbiased estimate of deployed performance.
- **Ablation row `abl:q_alt_features` is the non-selected feature set**, which differs by seed (mostly "all features").
- **The Oracle's reliability definition is arbitrary**; it is a reference and can be matched or exceeded by learned systems on some metrics.
