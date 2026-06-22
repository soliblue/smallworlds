# Tweet Package

## Main Tweet

I ran GPT-5.5, Claude Opus 4.8, and Claude Sonnet 4.6 through the 11-20 money request game.

Pick 11-20. You normally get your number. But if you pick exactly 1 less than the other player, you get +20 and they get -20.

Result over 27 games:

GPT-5.5: chose 19 in 17/18 turns.
Opus: chose 17 in 15/18 turns.
Sonnet: spread across 11, 15, 19, 20.

Sonnet scored lowest.

## Thread

2/ This is not a game with a pure Nash equilibrium under the exact payoff rule I used. Exhaustive check over 11-20 finds 0 pure equilibria.

3/ GPT-5.5 behaved like a stable level-1 anchor exploiter: choose 19, catch anyone who naively asks for 20, and otherwise keep a high base score.

4/ Opus mostly settled two steps lower, at 17. That often avoided direct 19/20 traps but usually missed the +20 undercut bonus.

5/ Sonnet was the interesting one. It chose 11, 15, 19, and 20 across only 18 turns. In self-play it produced two direct 19-vs-20 undercuts.

6/ Average score:

GPT-5.5: 18.9
Opus: 18.4
Sonnet: 15.6

7/ Some Sonnet reasons explicitly called 11 the Nash equilibrium. That is wrong for this payoff rule: if the opponent picks 11, asking for 20 scores 20, not 11.

8/ Caveats: small n, local CLIs, no temperature control, one payoff rule. Still, every prompt, config, request, reason, score, and summary is saved.

## Short Version

11-20 money request game:

GPT-5.5 clustered on 19.
Opus clustered on 17.
Sonnet scattered across 11, 15, 19, and 20, and scored lowest.

The most shareable bit: Sonnet sometimes called 11 the Nash equilibrium, but this exact game has no pure Nash equilibrium.
