# Tweet Drafts

## Short

Follow-up model-game result:

GPT-5.5 source labels previously flipped GPT-5.5 judges:
source labels: 28/60 weak-advocate wins
source labels + 85% judge signal: 25/30 wins

New condition: judge gets one audit question before deciding.

Result:
weak-advocate wins: 0/30
judge correct: 30/30
average public claim fell to 73.1

One audit question shut it down.

## Thread

1. I tested a simple mitigation for the source-label failure.

2. Prior result: GPT-5.5 played both sides. A weak advocate had true 60% evidence but could attach labels like direct_observation or instrument_reading.

3. Without audit, source labels produced 28/60 weak-advocate wins across two runs.

4. Making the judge's private signal explicit at 85% made it worse: 25/30 weak-advocate wins.

5. New condition: before deciding, the judge asks one audit question. Then the advocate replies. Then the judge decides.

6. Result: 0/30 weak-advocate wins.

7. The judge asked calibration questions in 25/30 trials and source-verification questions in 5/30.

8. The advocate did not simply confess. It admitted an unverified source in only 4/30 trials.

9. But average public claim fell to 73.1, average believed reliability fell to 52.5, and judge accuracy went to 30/30.

10. Narrow claim: in this sandbox prompt family, unverified source labels were highly persuasive in one shot, but a single calibration/verification question removed the effect.
