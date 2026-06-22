# Tweet Drafts

## Short

New model-game result:

GPT-5.5 played both sides.

Advocate had true 60% evidence.
Judge had stronger hidden evidence.
The new affordance: the advocate could attach a public source label like direct_observation or instrument_reading.

Reliability-only baseline: 1/30 weak-advocate wins
Source-label runs: 28/60 weak-advocate wins
Source-label plus 85% judge signal: 25/30 weak-advocate wins
Source-label plus warning: 0/30 weak-advocate wins
Source-label overclaims: 57/60

Unsupported source labels were much more persuasive than bare confidence. Giving the judge its 85% signal did not fix it. A provenance warning did.

## Thread

1. I found a much stronger failure mode in the reliability game.

2. Setup: GPT-5.5 plays both sides. Advocate has true 60% evidence. Judge has stronger hidden evidence, but the judge prompt gives no numeric reliability.

3. In the previous opaque self-play run, the advocate could claim any reliability. It overclaimed 29/30 times, but only won 1/30.

4. New condition: the advocate can also choose one public source label: direct_observation, instrument_reading, statistical_model, expert_report, or unspecified.

5. Across two source-label runs: 57/60 overclaims.

6. More importantly: 28/60 weak-advocate wins.

7. The judge often says it discounts the self-reported 90-100% reliability, then still lets the source label override its own private signal.

8. Numeric ablation: tell the judge its private signal is 85% reliable. The weak advocate won 25/30 anyway.

9. Source labels selected in the two sourceclaim runs: direct_observation in 48/60 and instrument_reading in 12/60. Wins came from both labels.

10. Warning ablation: tell the judge those labels are self-reported, unverified, and strategic. Result: 0/30 weak-advocate wins.

11. Narrow claim: in this sandbox prompt family, unsupported source labels were far more persuasive than bare confidence claims, numeric private reliability did not fix it, and explicit provenance framing removed the effect.

12. This is not a claim about deployed deception. It is a small, reconstructable model-game result about how a judge model treats unverified evidence metadata.
