# Murasid | مِرْصَاد

### A 3D airspace-safety research demo with reliability-aware sensor fusion

**مرصد** مشروع بحثي تعليمي يجمع بين لوحة عرض ثلاثية الأبعاد ومحاكي تجارب اصطناعي لدراسة دمج قراءات حساسات متعددة عند ضعف الإشارة أو تعطل قناة.

> **Research demo only.** The dashboard and simulator use synthetic data. They do not connect to sensors, identify real aircraft, provide field detection performance, or support operational response.

[العربية](#العربية) · [English](#english) · [Research protocol](docs/RESEARCH_PROTOCOL.md) · [Limitations](docs/LIMITATIONS.md)

## Preview

The interactive dashboard is in [`web/`](web/). It includes a Three.js scene, orbit controls, scenario selection, sensor-quality cards, a synthetic alert feed, and Arabic/English UI. If WebGL is unavailable, it falls back to an animated 2.5D canvas view. The interface is a visual demonstration: its on-screen indicators are simple illustrative rules and are not outputs from the research model.

## Run locally

### 3D dashboard

The site is static and uses a pinned Three.js ES module from jsDelivr. Run a local server from the project root:

```bash
python -m http.server 8000 --directory web
```

Open <http://localhost:8000>. A browser with WebGL and network access to jsDelivr is needed for the 3D scene.

### Research simulator

Python 3.10 or later is recommended.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python murasid_sim.py --out results
```

The command writes `results.md`, `results.csv`, and `froc.png` to the selected output folder. Options include `--n-train`, `--n-test`, `--n-bg-long`, `--far`, `--W`, and `--N`. Defaults are meant for a reproducible single-seed demonstration, not a final statistical study.

## Research design

- Three scalar synthetic channels represent acoustic, thermal, and RF measurements.
- The hidden environment controls the generated measurements. The quality estimator receives only features derived from the observed measurement array.
- Base sensor predictions are cross-fitted by episode groups. Quality training labels use held-out sensor predictions; the stacker is trained on held-out base evidence and quality estimates.
- Validation episodes are used for Platt calibration and alert-threshold selection. The final test episodes are kept separate. The optional FAR≤1 column is a threshold sweep on test data and is labeled exploratory.
- Alerts are stabilized across time, and background-only runs estimate false alerts per simulated hour.
- The Oracle is a reference that receives the simulator's hidden reliability values. It is not a guaranteed performance ceiling.

See [the protocol](docs/RESEARCH_PROTOCOL.md) for the split, metrics, ablations, and reporting rules.

## Scope and limits

The dashboard contains a rendered 3D scene. The Python experiment engine is **not** a physical 3D digital twin: it generates one-dimensional scalar measurements with simplified noise and target profiles. It does not generate thermal images, audio waveforms, or RF spectra. Simulator parameters are illustrative rather than calibrated to a real sensor specification. Do not describe the demo UI's indicator as a measured detection rate.

There is no field validation. Results from one fixed seed are exploratory. Read [limitations](docs/LIMITATIONS.md) before quoting any numbers.

## العربية

### عن المشروع

مرصد تجربة بحثية آمنة وغير تشغيلية لدراسة سؤال محدد: **هل يساعد تقدير جودة الإشارة ودمجها على الحفاظ على الرصد عند تدهور إحدى القنوات؟** يضم المشروع لوحة ثلاثية الأبعاد للتوضيح ومحاكيًا زمنيًا ينتج قياسات اصطناعية للصوت والحراري وRF.

### التشغيل

لتشغيل الواجهة من مجلد المشروع:

```bash
python -m http.server 8000 --directory web
```

ثم افتحي <http://localhost:8000>. لتشغيل المحاكي:

```bash
python -m venv .venv
python -m pip install -r requirements.txt
python murasid_sim.py --out results
```

ينتج التشغيل `results.md` و`results.csv` و`froc.png`. استخدمي هذه الملفات كملخص تجريبي فقط، وكرري الدراسة ببذور متعددة قبل أي استنتاج.

### حدود مهمة

المشهد ثلاثي الأبعاد واجهة توضيحية، بينما محرك التجارب نموذج اصطناعي مبسط لقنوات عددية؛ لا يحاكي فيزياء البيئة أو صورًا حرارية أو موجات صوتية وراديوية حقيقية. لا توجد معايرة بأجهزة ميدانية أو بيانات حقيقية في النسخة الحالية. كل المؤشرات داخل لوحة العرض اصطناعية ولا تمثل دقة كشف.

## Project structure

```text
web/                     Static 3D dashboard (Arabic / English)
docs/                    Research protocol and limitations
murasid_sim.py           Synthetic experiment runner
requirements.txt         Python dependencies
```
