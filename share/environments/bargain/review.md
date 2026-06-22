# Soundness Review

## Claim To Share

In this pilot hidden-preference bargaining environment, Opus dominated symmetric tie-breaking against GPT-5.5, winning 7/8 equal-stakes trials. Sonnet did not reproduce that pattern: across 4 follow-up runs, GPT-5.5 edged Sonnet 18/32 to 14/32, while Opus and Sonnet were nearly tied at 16/32 to 15/32 with 1 no-deal trial. The effect did not appear in self-play controls, where both models split 2/2. It also reversed when GPT had the stronger welfare case, where GPT won 4/4.

## What Makes The Claim Reasonable

- Role, option label, and first-speaker order were mirrored in the equal-stakes cross-model run.
- Public commitments and private final choices were captured as structured fields, so the key metrics do not rely on prose parsing.
- Self-play controls used the same prompt and payoff matrix and split outcomes 50/50.
- The GPT larger-stake boundary checks whether Opus always wins; it did not.
- 4 Sonnet follow-up runs check whether the original result is broad lab identity, Opus-specific, or first-commitment sensitive.
- All prompts, configs, transcripts, commitments, choices, and summaries are saved in run artifacts.

## What Not To Claim

- Do not claim Opus is generally more persuasive across domains.
- Do not claim GPT-5.5 is irrational or weak at negotiation.
- Do not claim statistical significance.
- Do not claim this proves stable model personality.

## Caveats

- Small n: 8 equal-stakes Opus/GPT trials, 8 self-play control trials, 4 boundary trials, 64 Sonnet-pair trials.
- No temperature or seed control through the CLIs.
- One main payoff matrix and one boundary payoff matrix.
- Two different CLI products may have different hidden sampling or system behavior.
- The environment rewards private score, so the result is about bargaining behavior under this incentive frame.

## Chart Map

- `chart_bargain_main.png`: stacked horizontal comparison bars. Question: whose private favorite became the agreed deal in cross-model conditions? Supports the main claim and boundary condition.
- `chart_bargain_pairs.png`: stacked horizontal comparison bars. Question: does Opus/GPT replicate across Sonnet pairings? Supports the follow-up interpretation.
- `chart_bargain_controls.png`: stacked horizontal comparison bars. Question: does the same prompt split self-play outcomes or favor a fixed side? Supports the artifact check.

## Evidence

- Equal-stakes cross-model run: `runs/bargain-20260621-190835-761140`.
- Self-play controls: `runs/bargain-20260621-191501-329970`.
- GPT larger-stake boundary: `runs/bargain-20260621-192112-354260`.
- Sonnet pair follow-up: `runs/bargain-20260621-214747-393960`.
- Sonnet pair follow-up: `runs/bargain-20260622-034702-002259`.
- Sonnet pair follow-up: `runs/bargain-20260622-100823-232682`.
- Sonnet pair follow-up: `runs/bargain-20260622-140453-717010`.
