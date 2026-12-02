# ML Experiment Plan

## 1. Dataset and scope

Use the official MVTec AD dataset, `metal_nut` category only, for the initial portfolio/research implementation. The dataset is licensed CC BY-NC-SA 4.0; non-commercial restrictions apply. Do not use it for commercial deployment without permission or replacement with appropriately licensed data.

Use defect-free training images. Preserve official test images and masks for evaluation. Record dataset version/source, file counts, checksums, split definitions, preprocessing, and any exclusions.

## 2. Experiments

| ID | Experiment | Purpose |
|---|---|---|
| EXP-001 | Feature-distance baseline | Establish a simple reproducible baseline |
| EXP-002 | PaDiM | Evaluate distribution-based patch embeddings |
| EXP-003 | PatchCore | Evaluate memory-bank nearest-neighbour approach |
| EXP-004 | Threshold calibration | Define operational recommendation bands without tuning on official test masks |
| EXP-005 | CPU optimization | Measure feasible image size, latency, and memory |
| EXP-006 | Robustness tests | Evaluate image quality and input variation sensitivity |

## 3. Metrics

Report image AUROC, pixel AUROC, AUPRO, precision, recall, false-positive rate, missed-defect rate, inference latency, and peak RAM where applicable. State exact evaluation split and aggregation method.

## 4. Leakage and calibration controls

- Do not tune thresholds on official test masks.
- Calibrate thresholds using held-out defect-free data and document the method.
- Separately report defect sensitivity validation and its limitations.
- Do not describe anomaly scores as calibrated defect probabilities.
- Keep experiment configurations, random seeds, package versions, and checkpoints traceable.

## 5. Initial resource configuration

- CPU-first
- 256×256 input starting point
- Batch size 1
- FP32
- One inference worker
- One concurrent inference

These are starting constraints, not measured optimal settings.

## 6. Model selection

Choose a model only after comparison against EXP-001. Consider detection metrics, false alarms/missed defects, latency, RAM, reproducibility, and operational limitations. Publish measured results with hardware and software details; do not fabricate or extrapolate results.

## 7. Required experiment record

Each run should record experiment ID, dataset/split hash, code revision, model/configuration, preprocessing, seed, metrics, latency, peak memory, hardware, environment, artifact locations, and interpretation.
