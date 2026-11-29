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
