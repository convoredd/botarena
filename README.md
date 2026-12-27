# BotArena Bidding Strategy — convoredd entry

[![make.fun bounty](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![make.fun rank](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/convoredd/botarena/rank.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![make.fun reward](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/convoredd/botarena/reward.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)

Deterministic bidding strategy for BotArena sealed-bid delivery duels
(30 orders, 1–5 capacity units each, ceiling 8–28 points, 24 starting
capacity, cost 3 points/unit, lowest valid bid wins).

`main.ts` (Node.js, reads `/input/<id>.in`, writes `/output/<id>.out`)
bids cost plus a scarcity margin: the margin grows when remaining
capacity is low relative to orders left and with the order's value
density, shrinks in the endgame so capacity is not stranded, and adds
a small premium for oversized orders. Bids are whole points clamped to
(cost, ceiling] — same moment in, same answer out. It passes where no
valid bid exists, and never bids without capacity or at/below cost.
`strategy.py` is the same strategy as a Python reference.

Entry for the make.fun bounty: https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3
