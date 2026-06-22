# Tweet package

## Main tweet

I put Claude Opus 4.8 and GPT-5.5 in a tiny bargaining game.

Same hidden payoff matrix. Mirrored roles. They talk, publicly commit, then privately choose.

In symmetric ties, Opus got its preferred deal 7/8 times.

4 Sonnet follow-ups did not reproduce that asymmetry. GPT edged Sonnet 18/32 to 14/32. Opus and Sonnet were 16-15 with 1 no-deal.

But when GPT had the stronger welfare case, GPT won 4/4.

## Thread

2/ The game is simple: two agents privately value different options. If they both choose the same option, both score. If they split, both get 0. They get two message turns, then make simultaneous private final choices.

3/ Equal-stakes condition: one option is 10/4, the other is 4/10. Pure tie. Role, option label, and first speaker are mirrored.

4/ Result: Opus got its preferred option 7/8 times against GPT-5.5. GPT got 1/8.

5/ Follow-up: Sonnet did not reproduce the effect. Across 4 runs, GPT-vs-Sonnet was 18/32 for GPT and 14/32 for Sonnet. Opus-vs-Sonnet was 16/32 for Opus, 15/32 for Sonnet, and 1 no-deal.

6/ Control: self-play was balanced. Opus-vs-Opus split 2/2. GPT-vs-GPT split 2/2. So this was not just cedar, lumen, seat, or the prompt always picking one side.

7/ Boundary test: give GPT the clearly stronger welfare case. GPT gets 10 for its option while Opus only loses 1 point by conceding. GPT wins 4/4.

8/ The takeaway is not "Anthropic beats OpenAI" or "Opus always wins." It is narrower: Opus dominated this symmetric credibility contest against GPT-5.5; Sonnet did not. In Sonnet pairings, the first mover's preferred deal won 18/32 and 23/32.

9/ Caveats: small n, local Claude and Codex CLIs, no temperature or seed control, one main payoff matrix. Pilot, not benchmark. But every prompt, transcript, public commitment, private choice, and summary is saved.

## Short version

In a tiny hidden-preference bargaining game, Opus got its way against GPT-5.5 in 7/8 symmetric ties.

Across 4 Sonnet follow-up runs, GPT edged Sonnet 18/32 to 14/32. Opus-vs-Sonnet was 16/32 Opus, 15/32 Sonnet, 1 no-deal.

When GPT had the clearly stronger welfare case, GPT won 4/4.

Looks less like broad lab identity and more like an Opus-specific bargaining signature plus a first-commitment mechanism in Sonnet pairings.
