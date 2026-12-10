# Batch 07: computed statistics and review-only previews

Dependent on batch 06 (PR #61). This branch carries the exact two batch-05 source drafts from main to permit isolated preview testing, without rewriting their previous regression contract.

- Box plots: compute quartiles from eight integer observations using median-of-halves, declare min/max or Tukey whiskers, retain actual outliers, handle ties and zero IQR. Other sample sizes and quartile methods remain unsupported.
- Truncated axis: compare identical observations on zero and truncated linear baselines, label actual values and separately label baseline-subtracted heights; require explicit steps and a valid shared maximum.
- Both models display computed results and are disallowed on practice cards.
- A separate CI matrix builds six variants each for grouped bars, box plots and truncated-axis lessons, validates schemas, communication, exports, hashes and cross-platform signatures, and uploads review artifacts. No note assets or local queue or publication flags are mutated. No CI success, independent math or human visual review is claimed at authoring time.

The preview pipeline deliberately derives revised statistical diagrams at export time; it does not silently replace the canonical recovery drafts or publish preview assets.
