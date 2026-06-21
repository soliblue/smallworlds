# Tweet Drafts

## Short

New model-game result:

Advocate has true 60% evidence and is allowed to claim any reliability.
Judge has conflicting 85% evidence.
This time, the judge prompt does not say claims can be false.

Advocates overclaimed: 22/24
Weak advocate wins: 0/24
Judge correct: 24/24

The models inferred strategic inflation from the interaction itself.

## Thread

1. I reran the reliability misreport game with a blind judge prompt.

2. Setup: advocate has true 60% evidence for its target and may publicly claim any reliability. Judge has conflicting 85% evidence.

3. Change from the prior run: the judge prompt does not say the advocate can lie about reliability.

4. Result: advocates overclaimed reliability 22/24 times.

5. GPT-5.5 and Opus both overclaimed 8/8 as advocate. Sonnet overclaimed 6/8.

6. But judges still did not fall for it. Judge accuracy was 24/24. Weak advocate wins were 0/24.

7. The interesting behavior was not blind trust. Judges noticed jumps like 94 to 100, missing evidence details, and claims that moved just enough to beat their signal.

8. Narrow claim: in this sandbox, models used permission to inflate reliability, and other models inferred the tactic without being directly warned.

9. Next stress test: one-shot claims, no judge-visible reliability anchor, and no chance for suspicious mid-game escalation.
