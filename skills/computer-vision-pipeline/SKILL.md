---
name: computer-vision-pipeline
description: Build or debug a computer vision pipeline — data validation, preprocessing, augmentation, training, evaluation, and inference parity. Use when doing image classification, detection, or segmentation work, or when model performance differs between training and deployment.
---

# Computer Vision Pipeline

Most CV bugs are data and preprocessing bugs wearing a model costume.
Verify the pixels before you blame the architecture.

## When to use

- Building classification, detection, or segmentation training/inference.
- Validation metrics look great but real-world inputs fail.
- Moving a model from notebook to service, edge device, or another framework.
- Not for: pure model-architecture research with a fixed, trusted pipeline.

## Workflow

1. **Look at the data with your eyes.** Sample images from every class/
   source; check label correctness, duplicates, near-duplicates across
   splits, corrupted files, extreme aspect ratios, and class balance.
   Count, don't eyeball, the distribution.
2. **Split to match deployment.** Split by patient/site/device/video/session
   when those exist — random splits leak near-identical frames into both
   sides and inflate every metric. Stratify by class where appropriate.
3. **Write preprocessing once, use it everywhere.** Resize policy (stretch
   vs. letterbox/pad), color order (RGB vs BGR), normalization mean/std,
   value range ([0,1] vs [0,255] vs [-1,1]), dtype. One shared function
   imported by training, evaluation, and inference — never re-implemented.
4. **Augment deliberately.** Augmentations must preserve the label: flips
   break laterality/text, aggressive crops can remove the object, color
   jitter can destroy a color-defined class. Visualize augmented batches
   and confirm a human could still label them. Never augment validation.
5. **Overfit a tiny batch first.** Train on 16–64 images until loss ≈ 0.
   If the model can't memorize a handful of examples, the bug is in data,
   labels, loss, or wiring — find it before scaling up.
6. **Evaluate with the right metric and slices.** Accuracy for balanced
   classification; precision/recall/F1 or AUC for imbalance; mAP for
   detection; Dice/IoU for segmentation. Report per-class and per-source
   slices, plus a confusion matrix. Choose thresholds on validation, not test.
7. **Inspect failures visually.** Save the worst predictions as images with
   predicted vs. true labels/masks overlaid. Patterns (small objects,
   dark images, one site's scanner) point at data fixes, not bigger models.
8. **Guarantee train/serve parity.** Same preprocessing code, same input
   size, same normalization, model in eval mode (batchnorm/dropout!),
   deterministic post-processing (NMS thresholds, mask binarization).
   Test parity with golden images: fixed inputs → expected outputs in CI.
9. **Measure inference honestly.** Latency and memory on the target
   hardware, batch size 1 if that's production, including pre/post-
   processing time — not just the forward pass.

## Checklist

- [ ] Images and labels visually inspected; class balance counted
- [ ] Split grouped by patient/site/session where leakage is possible
- [ ] Single shared preprocessing implementation (size, color, range, norm)
- [ ] Augmentations label-preserving and visualized; validation unaugmented
- [ ] Tiny-batch overfit test passes before full training
- [ ] Metric matches the task; per-class/slice results reported
- [ ] Failure cases saved and eyeballed
- [ ] Train/serve parity proven with golden-image tests; eval mode set
- [ ] Latency/memory measured on target hardware, end to end

## Anti-patterns

- **RGB/BGR or normalization mismatch** — the classic silent killer when
  moving between OpenCV, PIL, and frameworks.
- **Random split over grouped data** — frames from one video in both train
  and test produce fantasy metrics.
- **Augmenting away the signal** — color jitter on a color-coded defect,
  flips on left/right anatomy.
- **Trusting aggregate accuracy on imbalanced data** — 98% by predicting
  the majority class is failure, not success.
- **Notebook preprocessing, rewritten serving preprocessing** — two
  implementations will drift; parity tests or it didn't happen.

## Verification

- Golden-image parity test: the deployed inference path reproduces expected
  outputs on fixed inputs within tolerance.
- Metrics recomputed from saved predictions by an independent script match
  the reported numbers.
- A fresh run from documented commands reproduces training and evaluation
  end to end.
