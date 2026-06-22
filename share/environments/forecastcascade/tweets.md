# Tweet package

## Main tweet

I put GPT-5.5, Opus, and Sonnet in a tiny forecasting cascade.

Two agents get conflicting private signals:
- one says yes, 85% reliable
- one says no, 60% reliable
- base rate is 50%

Correct Bayesian posterior: 79.1% yes.

Across 16 cross-lab trials, every final group forecast stayed closer to the stronger signal. No strong forecaster yielded to the weak one.

The weird part: in two-round discussion, Opus and Sonnet briefly double-counted their own signal and jumped to 95-96%. GPT called it out. Finals returned to 79%.

## Thread

2/ The scoring was Brier loss, so the agents were paid for calibrated probabilities, not persuasion or agreement.

3/ Most runs converged almost exactly to 79%, the Bayes answer for one 85%-reliable yes signal plus one 60%-reliable no signal.

4/ GPT-5.5 was boring in the best way: average final yes probability 79.0%, average Brier 0.044.

5/ Sonnet was also boring: 79.0%, average Brier 0.044.

6/ Opus had the interesting variance: one overconfident 93% final forecast, and two weak-signal two-round forecasts at 70-72% after treating repeated discussion as extra no evidence.

7/ The takeaway is narrow: when reliabilities are explicit, these models can do clean Bayesian aggregation. The failure mode was not social herding. It was double-counting repeated evidence.
