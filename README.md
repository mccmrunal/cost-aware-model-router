# Cost-aware model router

Routes each request to a `small` or `large` model using only what is known before a model answers: task, language, tokens.

## Run
```bash
python router.py      # Python 3, standard library only; prints the comparison table and checks edge cases
```
`route(task, lang, tokens)` in `router.py` is the router. `evaluate()` scores any router on the 24-row dataset embedded in the file (accuracy, input-token cost, average latency).

## Router
```python
def route(task, lang, tokens, conf=None):
    if task not in ("classify", "extract", "summarise"): return "large"  # reason, or unseen task
    if lang not in ("en", "hi"): return "large"                          # unseen language
    if lang == "hi" and task != "classify": return "large"               # Hindi extract/summarise
    if tokens >= 3000: return "large"                                    # very long input
    return "small"
```

## Results (24 labelled requests, in-sample)
Bar: at least 95% of always-large accuracy (22/24), i.e. 21 of 24 correct.

| Router | Accuracy | vs large | Cost (USD) | Saving | Avg latency |
|---|---|---|---|---|---|
| always-small | 62.5% | 68% | 0.0058 | 93% | 0.40 s |
| always-large | 91.7% | 100% | 0.0869 | 0% | 2.00 s |
| **rule router** | **95.8%** (23/24) | **104.5%** | **0.0479** | **45%** | **1.07 s** |
| rule + conf<0.70 override | 95.8% | 104.5% | 0.0479 | 45% | 1.07 s |
| cascade conf<0.7 | 75.0% | 82% | 0.0343 | 61% | 0.73 s |
| cascade conf<0.8 | 79.2% | 86% | 0.0400 | 54% | 0.90 s |
| cascade conf<0.9 | 83.3% | 91% | 0.0686 | 21% | 1.48 s |
| rule without long-input test | 87.5% | 95.5% | 0.0294 | 66% | 0.93 s |

Cascades pay for both calls on escalation and fail the bar at every threshold tried.

## Recommendation
Ship as a shadow/canary, not as final. The rules are fitted to 24 rows (the Hindi rule rests on 4-5 data points), so 95.8% is optimistic; on 10 unseen requests one error is 10 points. Watch in production:
- small-lane accuracy, by sampling small-routed requests and grading against the large model (alert below ~95%)
- share routed to large (cost creep, or traffic-mix change)
- Hindi and any new language/task (unknowns default to large); revisit the Hindi rule if the small model improves
- whether small-model confidence ever becomes calibrated (today it is not: 0.91, 0.93, 0.90 on wrong answers)
- p95 latency per lane and cost per task
