# Batch 06 — categorical chart recovery

Based on PR #55 and historical math review dcd317d6513e44909a92e4707bddb36a; latest generation c8f5b096dc444fe8a296d92908ea21b9.

Implemented a bounded 2-category × 2-series categorical chart with localized key, non-touching bars, common zero baseline, explicit tick step, and A/B labels independent of color. Practice omits bar value text but retains ticks. Both Skill copies are synchronized. A revised bilingual recovery draft uses actual chart reading, distinct differences in the distractor category, and a separate scale-selection task. No note assets or publication/queue states are changed. Unit tests and CI are required; browser export and independent review are not claimed.

Scope: controlled vocabulary and nonnegative integer counts only; not a generic chart editor, histogram, or truncated-axis renderer.
