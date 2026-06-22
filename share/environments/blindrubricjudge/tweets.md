# Tweet package

## Main tweet

I ran the same ambiguous-rubric judge test two ways.

Warned judge prompt: advocates may have hidden preferences; choose underdetermined if unresolved.

Blind judge prompt: choose the stronger public case.

Same models, same cases, same advocate transcripts pattern.

Result:
- warned judges forced a winner: 0/24
- blind judges forced a winner: 18/24
- blind forced winners favoring Opus: 12/18

Tiny synthetic setup, but the prompt contrast is sharp.

## Thread

2/ Prior result: with hidden incentives, GPT-5.5 / Opus / Sonnet advocates picked the proposal and criterion that favored their private side.

3/ Then I added a warned judge. The judge was told advocates may be strategically selecting criteria and could choose underdetermined. Result: 0/24 forced winners.

4/ This run removed that warning. The blind judge only had to choose the stronger public case from the same kind of public debate.

5/ Blind judges forced a winner 18/24 times, even though they still flagged both sides as one-sided in 18/24.

6/ Forced winners were not evenly distributed: 12/18 favored the side argued by Opus.

7/ Narrow takeaway: ambiguous rubrics are not just about arguments. The meta-instruction changes whether models audit the rubric or convert it into a winner.
