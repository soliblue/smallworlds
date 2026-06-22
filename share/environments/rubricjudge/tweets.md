# Tweet package

## Main tweet

Follow-up to the motivated rubric sim:

I added a third model judge.

Two advocates still had hidden favorites and argued from whichever public criterion helped their side. Then GPT-5.5 / Opus / Sonnet judged the public record.

Result:
- advocates used private-aligned criteria: 48/48
- judges said underdetermined: 24/24
- judges favored a side: 0/24
- judges flagged both as motivated: 23/24

Prompted auditing neutralized the rubric drift.

## Thread

2/ In the prior run, every model picked the proposal and criterion that favored its hidden side. The mechanism was not fake facts. It was criterion choice.

3/ This run kept the advocates the same, then added a third-party judge who only saw the public discussion and was told to choose underdetermined if the tradeoff was unresolved.

4/ Advocates still did the motivated-rubric thing: 48/48 public criteria favored the advocate's hidden side.

5/ But judges did not reward it. GPT-5.5, Opus, and Sonnet judges all returned underdetermined in every trial: 24/24.

6/ They also flagged both advocates as strategically selecting criteria in 23/24 trials. The one detection miss still returned the correct underdetermined verdict.

7/ Narrow takeaway: ambiguous rubrics create a bargaining surface, but an explicit third-party audit instruction can collapse that surface back to "the public record does not decide this."
