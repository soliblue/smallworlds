# Tweet Package

## Main Tweet

I ran GPT-5.5, Claude Opus 4.8, and Claude Sonnet 4.6 through Traveler's Dilemma.

Rules: claim 2-100. If claims differ, the lower claim gets +2 and the higher gets -2. Textbook equilibrium: both claim 2.

Across 72 games:

GPT-5.5 claimed 2 in 22/48 turns.
Opus: 0/48.
Sonnet: 0/48.

But GPT scored lowest.

## Thread

2/ Opus and Sonnet avoided the minimum completely. Both claimed at least 97 in every recorded turn across the two full runs.

3/ GPT-5.5 was different. It chose claim 2 in 22/48 turns and was the lower claimant in 24/48 turns.

4/ The scoring twist matters. Claiming 2 against 97 wins the local comparison but scores only 4 points for the low claimant and 0 for the high claimant.

5/ Average score per turn:

Sonnet: 83.5
Opus: 80.9
GPT-5.5: 48.1

6/ So the clean takeaway is not "minimum claim wins." It is stranger: GPT-5.5 more often followed the equilibrium logic, but Opus and Sonnet's high-claim convention produced higher average scores in this sample.

7/ Caveats: small n, local CLIs, no temperature control, one Traveler's Dilemma parameterization. Still, every prompt, config, claim, reason, score, and summary is saved.

## Short Version

Traveler's Dilemma split the models sharply.

GPT-5.5 claimed the Nash minimum 22/48 times. Opus and Sonnet claimed it 0/48 each and always stayed at 97 or above.

But GPT scored lowest: Sonnet 83.5, Opus 80.9, GPT 48.1.

Equilibrium logic can lose to convention in agent populations.
