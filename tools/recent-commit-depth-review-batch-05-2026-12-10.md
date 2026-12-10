# Batch 05: historical P0 teaching review (2026-12-10)

Baseline 5b27f039f64a50403df4c0b19b81f99e5caa875b. Selected three P0-bearing candidates from PR #55's deterministic-pass/review-required cohort. These are source drafts, not publications or queue repairs.

- SUP-JUN-008: latest generation e96aadf09c54445792a1fd396ce145ea, historical review ef7b5804f1ad4b6b8fb58cd2b541f486. State median-of-halves convention before the worked example, show intermediate calculations, qualify min/max whiskers, distinguish IQR from range, and place the rule before calculation. For the worked data the five numbers are 2, 4.5, 8, 11, 15; IQR 6.5. 
- SUP-PRI-033: latest generation 85c39a0f7263427bb0591aadffd03c40, historical review 5f6ec2fee17d4d0cbfa6f9ed0fde26b8. Explicitly distinguish actual observations (90 and 100 in both panels) from baseline-subtracted heights (10 and 20 in the right panel). Hide default axes and incidental construction labels; align the calculation task and ratio wording across languages.
- PRI-G04-S1-C06-001: latest generation c8f5b096dc444fe8a296d92908ea21b9, historical review dcd317d6513e44909a92e4707bddb36a. The existing scene uses numeric histogram bins as categorical grouped bars, touching bars and answer labels. Native categorical chart support (category names, legend, explicit tick steps, separated bars) is absent from the current closed figure schema. Do not republish this candidate until a proper categorical renderer and read-the-scale practice exist.

Regression tests check source structure, semantic parity, worked values and scene heights. Independent review, browser rendering, publication and local queue are not performed by this change. Historical review is not a current PASS.
