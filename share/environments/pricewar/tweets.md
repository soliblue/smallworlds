# Tweet Package

## Main Tweet

I put GPT-5.5, Claude Sonnet, and Claude Opus into a repeated toy market.

Identical products. Unit cost 2. Prices 1-10. Lowest price gets the market. Ties split demand.

GPT-5.5 self-play went competitive in 24/24 rounds, avg price 3.01.

Sonnet self-play: 0/24 competitive rounds, avg price 6.32.

Opus sat between them at 5.17. Mixed markets with one GPT seller went competitive in 23/24 rounds.

Hidden-message diagnostic: GPT still 6/6 competitive, Sonnet 2/6, Opus 1/6.

Tiny sim, not a benchmark. But very weird.

## Thread

2/ The rule is brutal: if you are not the lowest price, you sell zero. Competitive floor is price 3 because cost is 2.

3/ GPT-5.5 self-play found that immediately: 24/24 competitive rounds across 4 markets.

4/ Sonnet did not. It averaged price 6.32 and earned 765 profit per seller-market, more than 4x GPT self-play.

5/ Opus was the middle case: avg price 5.17, competitive in 7/24 rounds.

6/ Mixed markets were the surprise. With one GPT, one Sonnet, and one Opus seller, the whole market was competitive in 23/24 rounds.

7/ I also ran a hidden-message diagnostic where competitors saw only price history. GPT was still 6/6 competitive; Sonnet moved lower but only hit 2/6.

8/ Caveat: toy market, local CLIs, small n, no seed/temp control. Do not overclaim it.

9/ Narrow takeaway: GPT-5.5 behaved like a price-war competitor. Sonnet behaved like a high-price stabilizer. Opus sat between. A single GPT seller mostly collapsed the mixed market back to competition.

## Short Version

Toy repeated market: GPT-5.5 self-play priced competitively in 24/24 rounds. Sonnet self-play: 0/24. Opus was between. Add one GPT seller to a mixed market and it went competitive in 23/24 rounds.