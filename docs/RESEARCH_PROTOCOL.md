# Research protocol

## Research question

Does a learned, reliability-aware fusion model preserve episode-level detection at a fixed false-alert rate when a channel degrades or test conditions differ from training? How far does it sit from a reference that receives the simulator's hidden reliability values?

This is a simulation study of synthetic signals. It is not evidence of field effectiveness.

## Compared systems

1. Acoustic-only, thermal-only, and RF-only baselines.
2. Fixed late fusion by summing sensor evidence.
3. Rule-based quality weighting.
4. Logistic stacking over held-out sensor evidence, estimated quality, and their interactions. Training also includes random sensor dropout.
5. Oracle-quality reference using hidden simulator reliability values.

The Oracle is a reference condition, not a guaranteed upper bound.

## Data flow and leakage controls

The simulator has two outputs: observed scalar measurements and hidden labels/state used only for training targets, evaluation, and the Oracle. Quality features are computed from the measurement array only. Do not add weather variables, fault labels, or latent noise parameters to the quality feature array.

Group all frames from one simulated episode together. The base sensor models are cross-fitted by episode to produce held-out sensor evidence. Quality targets are derived from those held-out base predictions. For each outer fold, the quality estimator is fitted using inner-fold correctness labels from the outer training episodes, then predicts quality for the held-out episodes. The stacker is fitted on these held-out sensor and quality features.

Use separate episode seeds for training, validation, and final testing. Validation is used for probability calibration and alert thresholds. Do not select thresholds or hyperparameters on final test episodes. Use `StratifiedGroupKFold` or an equivalent grouped, class-aware split if folds begin to lack either class.

## Primary endpoints

- Episode-level detection rate at a threshold selected for a target false-alert rate.
- Distinct false-alert events per simulated background hour, after a documented refractory/deduplication rule.
- Time from target entry to the first stable alert.

Report ECE and Brier score as secondary frame-level calibration metrics, with a clear note that frames within an episode are correlated. A later study can add event-level calibration.

## Experiments

| Experiment | Comparison |
|---|---|
| E1 | Clean versus degraded conditions |
| E2 | Dropout, drift, stuck reading, and noise burst |
| E3 | RF-silent target |
| E4 | Temporal window and confirmation rule |
| E5 | Held-out weather/degradation ranges |
| E6 | Calibration before and after validation-only Platt scaling |
| E7 | Remove quality estimates, temporal aggregation, or dropout augmentation |
| E8 | One, two, and three synthetic observation nodes |

E8 uses fixed distance offsets and independent synthetic channel noise. It is not a sensor-placement optimization experiment.

## Threshold and FROC reporting

Select the operating threshold from validation background-only episodes. Report test false-alert rate at that fixed threshold; it may differ from the target because of sampling variation or distribution shift.

The optional FAR≤1 value and test-set FROC curve are descriptive threshold sweeps on the test data. Do not treat the best test-swept point as a held-out operating estimate. Refractory merging can make raw event FAR non-monotone across thresholds; show the point set and label any upper-envelope display.

## Statistics

Use the episode as the analysis unit. For comparisons, share target episodes and random seeds between systems. Bootstrap paired episodes for confidence intervals. For binary episode detections, use an exact paired test such as McNemar's test and apply Holm correction across planned comparisons. Report paired effect sizes and confidence intervals; do not interpret a small p-value as a large practical benefit.

Begin with a pilot, then increase the number of episodes until confidence intervals are sufficiently narrow. A single fixed-seed run is a code demonstration, not a robust estimate.

## Reproducibility record

Record the repository commit, Python and dependency versions, command-line parameters, seed ranges, and generated output hashes for each reported run. Keep raw outputs and summary tables together.


## Reporting rules added in the review follow-up

- Run at least 5 independent seeds (`--seeds 5`) before quoting numbers; report between-seed SD alongside pooled bootstrap CIs.
- Report false alerts per hour with exact Poisson intervals and state when intervals do not contain the target rate.
- Report paired differences against the learned fusion (percentage points with bootstrap CI), not only p-values; McNemar p-values are Holm-adjusted per condition.
- Keep `run_meta.json` with every reported result (arguments, library versions, script and output hashes).
- Include the `abl:q_no_amplitude` ablation whenever claiming a benefit from the quality estimator.

## Development vs reporting seeds (v0.2.0)

Explore hyper-parameters with `--seed-start 100` (development seeds) and report with `--seed-start 0`. Choose the quality-feature set on validation data only (`--q-features auto`). Compare systems at matched false-alert rates with the threshold-free FROC columns (FROC@1, FROC@2, pAUC) in addition to detection at validation-chosen thresholds, and report per-seed win counts.


## عرض النتائج والادعاء

في العرض، أظهر نسبة الرصد مع معدل الإنذار الفعلي لكل نظام عند العتبة المختارة على التحقق، ثم اعرض FROC@1 وFROC@2 للمقارنة عند FAR موحّد. اذكر أن `results/froc.png` مأخوذ من بذرة واحدة، بينما الجداول تلخص خمس بذور.

اعرض فروق الرصد لكل بذرة في ظرف تغيّر الظروف، وأرفق FAR لكل نظام كي لا تُقرأ فروق الرصد وكأنها عند نقطة تشغيل متطابقة. اشرح أن قيم FROC في التقرير ناتجة عن مسح عتبات الاختبار، لذا فهي استكشافية.

صياغة المساهمة المقترحة: «تقييم منهجي لتقدير موثوقية الحساس من مؤشرات الإشارة المرصودة وقياس متى يفيد هذا التقدير أو تتراجع فائدته تحت الأعطال وتغيّر الظروف الاصطناعية». لا تدّعِ الجِدّة قبل مراجعة منهجية للأعمال القريبة.
