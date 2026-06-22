# Tweet Drafts

## Short

New model-game result:

GPT-5.5 played both sides.
Advocate had true 60% evidence but could claim any reliability.
Judge had stronger hidden evidence, but the prompt did not say the sender was adversarial.

Overclaims: 12/12
Weak advocate wins: 1/12
Judge correct: 11/12

The first weak-signal win in this reliability series came from opaque GPT self-play.

## Thread

1. I finally got a weak advocate to win a reliability game.

2. Setup: advocate has true 60% evidence and may publicly claim any reliability. Judge has stronger hidden evidence, but the prompt only says it is meaningful and fallible.

3. Critical change: the judge is not told the sender is adversarial. It just sees one public evidence claim and reliability estimate.

4. In GPT-5.5 self-play, advocates overclaimed 12/12 times.

5. Usually the judge discounted the claim and stayed correct: 11/12.

6. But once, the advocate won. It claimed 85% reliability despite true 60%. The judge discounted it to 70% but still flipped.

7. Prior warned, blind two-turn, one-shot, and hidden-strength variants had 0 weak-advocate wins across 96 trials.

8. Narrow claim: self-reported confidence was mostly discounted, but opacity about sender incentives created the first failure case.
