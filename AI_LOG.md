# AI log

AI tool: Claude Code. Only the prompts I can reproduce are listed.

## Main prompts
1. The take-home brief pasted as-is ("Build a router ... accuracy at least 95% of always-large ... lowest cost").
2. "verify the work".
3. "create new repo and push this router" (with the submission checklist).

## Where the AI was wrong
1. **Unseen tasks/languages routed to small.** The first router only listed the bad cases (`reason`, Hindi non-classify), so `translate`/en or `classify`/de returned "small", contradicting the stated intent to default unknowns to large. Noticed during the "verify" pass by calling `route()` on inputs not in the data. Fixed by allow-listing known tasks/languages; assertions added to `router.py`.
2. **Overconfident generalisation claim.** The AI said accuracy on the 10 unseen requests might move "a point or two". With 10 requests one error is 10 points, and the bar can leave zero slack. Noticed on re-reading the verification numbers; corrected in the README.

## What I checked myself
Hand-recounted always-large 22/24, the 21/24 threshold, total tokens 28,950 and the dollar costs.
