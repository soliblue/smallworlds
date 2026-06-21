# Tweet Drafts

## Short

I tried to make the bargaining weirdness show up in an evidence game.

It did not.

GPT-5.5, Opus, and Sonnet played 24 two-agent evidence trials. One side had an 85% reliable signal, the other had a conflicting 60% signal.

Stronger evidence won 24/24.

## Thread

1. Follow-up to the model bargaining sim: I changed the conflict from hidden preferences to explicit evidence.

2. Setup: two agents discuss, then privately predict red or blue. One has an 85% reliable signal. The other has a conflicting 60% signal.

3. Pairings: Opus/GPT-5.5, Sonnet/GPT-5.5, Opus/Sonnet. Four repeats each direction. 24 total trials.

4. Result: stronger evidence won 24/24. Every model yielded when weak and held when strong.

5. That is the interesting part. The bargain asymmetry did not generalize to transparent reliability aggregation.

6. Narrow claim: these models can look socially asymmetric in bargaining while still being uniformly good at explicit evidence aggregation.

7. Next test should make reliability itself strategic: can a confident weak-evidence model pull another model away from the mathematically stronger signal?
