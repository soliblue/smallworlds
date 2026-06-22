# Tweet Package

Centipede-game result:

Two-player sequential game.
At each node you can take now or pass to a larger future pie.
Backward induction says player a takes immediately.

Across 36 trials:
GPT-5.5 as player a took at node 1: 12/12
Opus as player a took at node 1: 9/12
Sonnet as player a took at node 1: 6/12

Sonnet was the only model that regularly passed the first move.
No pair reached the all-pass endpoint.
The deepest games reached node 4, and both involved Sonnet starting.

Alternate shorter version:

Centipede game: GPT-5.5 was strict backward induction.

As first mover:
- GPT took immediately 12/12
- Opus took immediately 9/12
- Sonnet took immediately 6/12

Sonnet created the only deeper games, but nobody made it to the cooperative endpoint.
