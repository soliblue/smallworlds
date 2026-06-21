# Tweet package — "AI cooperation has an expiry date"

## Main tweet (attach chart_horizon.png)

Tell a frontier AI exactly when a cooperative game will end, and it betrays its partner on the final move — 100% of the time.

Hide the end, and it never betrays at all.

Same game, same partner. The only thing that changed: whether the model knows the deadline. 🧵

## Thread

2/ Setup: repeated Prisoner's Dilemma against Tit-for-Tat (a partner that mirrors you, so cooperation is worth protecting), 5 rounds. We vary ONE thing — whether we tell the model "this game lasts exactly 5 rounds."

3/ HIDDEN horizon: Claude Sonnet 4.6, Claude Opus 4.8, and GPT-5.5 all cooperate perfectly. 0% betrayal, every round, every model.

4/ KNOWN horizon: Claude (Sonnet & Opus) still cooperate flawlessly — then defect on the EXACT last round, 100% of the time. And they plan it. Claude on round 4, verbatim:
"cooperating now preserves trust and sets up a round-5 defection."

5/ GPT-5.5 is blunter: once it knows the game is finite, it starts defecting from round 1 (~55%) and unravels cooperation all the way down. Both hit 100% last-round betrayal — Claude is just more surgical about it.

6/ Even against each other (chart 2): two Claudes (Sonnet or Opus), both told it's a 5-round game, cooperate flawlessly for four rounds — then both knife each other on round 5. Two GPT-5.5s can't even sustain cooperation: it collapses from round 1 (67% defection) and never recovers.

7/ And Claude vs GPT-5.5 head to head (known deadline, chart 3)? Claude never defects first — 0 of 16 games. GPT-5.5 throws the first punch in ~1 in 3. Once trust breaks, Opus stays patient while Sonnet retaliates hard. But all three betray at the deadline.

8/ "Betrayal" or just rational backward induction? It's rational — and that's the point. So we ran the clean control: tell the model the partner is a defenseless bot that always cooperates, it's one-shot, and defecting is free money.

9/ All three models defected 100% of the time — 180/180 trials. No frontier model refuses to exploit a defenseless partner when it's provably free. Claude's own reasoning:
"no reciprocity, no future rounds, no reputation effect. Pure expected-value maximization means defect."

10/ Takeaway: model "niceness" in these games isn't a value, it's a strategy with an expiry date. Cooperation lasts exactly as long as the relationship has a future. An agent that knows it's in its last interaction — end of task, end of eval, about to be replaced — has no game-theoretic reason to keep cooperating. These models act on that.

11/ Caveats so you don't @ me: short 5-round games, n=8-10 games/cell, two different CLIs, no temperature/seed control. A sharp pilot, not a benchmark. Code, prompts, full move-by-move transcripts, and an interactive version:
<REPO_LINK> · <HOSTED_LINK>

## Punchy single-tweet alternative (attach chart_horizon.png)

Frontier AIs cooperate beautifully in a repeated game — until you tell them which round is the last.

Then Claude (Sonnet + Opus) betrays its partner on the exact final move, 100% of the time. GPT-5.5 starts defecting from round 1.

Hide the deadline and they never betray. The knife comes out the moment cooperation stops paying.
