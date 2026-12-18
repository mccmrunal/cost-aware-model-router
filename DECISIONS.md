# Decisions

**Rules on task/language/length, not confidence.** In the data the small model is wrong at 0.91, 0.93 and 0.90 confidence (Hindi extract, Hindi reason). Confidence only catches some English failures (rows 7, 14), which the length rule also catches.

**Rejected: small-first cascade with confidence fallback.** Pays both calls on escalation and, because confidence misses the Hindi/reasoning errors, fails the 95% bar at every threshold tried (0.7/0.8/0.9). Cheaper only by being less accurate.

**Rejected: a trained model (logistic regression / tree).** 24 rows; a learned model would be an opaque way to memorise the same four patterns. Hand rules are inspectable and auditable.

**Unknown task or language -> large.** The 10 held-out requests may contain values not in the 24 rows. A wrong "small" costs accuracy; a wrong "large" only costs money, and accuracy is the constraint.

**Kept the 3000-token rule** although only rows 7 and 14 depend on it. Without it the router scores 87.5% (95.5% of large) and saves 66%, but passes only because row 19 favours small; no margin. Kept as the safer one.

**Cut:** confidence is accepted by the API but unused (a conf<0.70 override changes nothing on this data); no per-model latency percentiles; no cost-of-error weighting (all errors equal); no cross-validation (too few rows to be meaningful).

**Known limits:** in-sample result; row 17 is unrecoverable (both models wrong); row 19 makes the router beat always-large, which is luck, not skill.
