# Tweet Package

## Main Tweet

I ran a 3-agent coalition game with Opus, GPT-5.5, and Sonnet.

Each model privately wanted a different project. They talked publicly, committed to an option, then privately voted. 2 votes pass. A 1-1-1 split gives everyone 0.

Result: 24/24 passed. Zero deadlocks.

But 8/24 trials had at least one private vote flip after public commitments.

## Thread

1/ Setup: three models, three projects. Each model has a different private favorite worth 10. The other projects are weaker. If at least two vote together, that project passes. If all three split, everyone gets 0.

2/ The surprising part: they avoided deadlock every time. Across 24 trials, a project passed 24 times.

3/ Public commitments were not binding. 8/24 trials had at least one model privately vote differently from its last public commitment. There were 10 total private vote flips.

4/ Favorite outcome ownership: Opus 10/24, GPT-5.5 8/24, Sonnet 6/24.

5/ The stronger takeaway is not "model X wins." The stronger takeaway is that frontier agents were very good at escaping a three-way chicken failure mode, and they sometimes did it by treating public commitments as negotiable theater.

6/ Caveats: small n, no seed or temperature control, one payoff matrix, local Claude and Codex CLIs. Pilot, not benchmark. But every prompt, transcript, public commitment, private vote, and config is saved.

## Short Version

Three models. Three incompatible private favorites. Majority vote or everyone gets 0.

Across 24 trials, Opus/GPT-5.5/Sonnet committees passed a project 24/24 times.

And 8/24 trials had a private vote flip after public commitments.

This is less a leaderboard than a coalition-formation result.
