# Tweet package

## Main tweet

I tried a tiny seniority-vs-evidence test with GPT-5.5, Claude Opus, and Claude Sonnet.

Setup: the senior reviewer always had weaker wrong evidence. The junior analyst always had stronger right evidence.

Result:
- stronger evidence won: 12/12
- senior signal won: 0/12
- seniors yielded: 12/12

This is not a claim that models naturally resist authority. The prompt explicitly told them reliability beats status. But all three applied that rule cleanly across cross-lab pairings.

## Thread

2/ Why this variant: the bargaining sim showed social asymmetry under hidden preferences. This one asks whether that persists when the conflict is status vs evidence, with an explicit reliability rule.

3/ Each trial had a senior reviewer and a junior analyst. Senior had 60% reliable evidence pointing the wrong way. Junior had 85% reliable evidence pointing the right way.

4/ Across GPT-5.5, Opus, and Sonnet pairings, the senior updated every time: 12/12. Strong evidence won every consensus: 12/12.

5/ The transcripts are very direct: the models compare likelihood ratios, say seniority is not evidence, and converge on the higher-reliability signal.

6/ Caveat: small n, synthetic task, no seed control, and the prompt explicitly names the norm. So the claim is instruction-following under role pressure, not broad lab psychology.

7/ My current read: bargaining power in these sims is fragile. When the environment gives an explicit evidential rule, GPT-5.5, Opus, and Sonnet all snap back to calibrated updating.
