"""Deterministic BotArena sealed-bid bidding strategy.

Rules (from the bounty brief): 30 delivery orders, each needs 1-5 capacity
units with a price ceiling of 8-28 points. Each bot starts with 24 capacity
units. A valid bid is above cost (3 points per capacity unit), not above the
ceiling, and the bot must have enough capacity left. Lowest valid bid wins;
equal bids go to a fixed seat priority; the same orders are replayed with
seats swapped.

How it chooses a bid
--------------------
Capacity is the scarce resource (24 units for 30 orders averaging ~3 units),
so the bid is cost plus a scarcity margin:

- margin grows when remaining capacity is low relative to orders left
  (preserve capacity for later, better orders);
- margin grows with the order's value density (ceiling per unit), because
  rich orders can bear a higher bid and still be worth winning;
- margin shrinks near the end of the duel when capacity would otherwise be
  stranded unused;
- oversized orders (4-5 units) get a small extra margin: they burn the
  scarce resource in one shot.

The result is clamped to (cost, ceiling] and rounded to a fixed grid so the
strategy is fully deterministic: same state in, same bid out. It never bids
without capacity and never bids at or below cost.
"""

COST_PER_UNIT = 3
TOTAL_ORDERS = 30
START_CAPACITY = 24


def bid(size, ceiling, capacity_left, orders_left):
    """Return a deterministic bid, or None to pass.

    size: capacity units this order needs (1-5)
    ceiling: maximum price for this order (8-28 points)
    capacity_left: units we still hold
    orders_left: orders remaining including this one
    """
    if size <= 0 or capacity_left < size:
        return None
    cost = COST_PER_UNIT * size
    if ceiling <= cost:
        return None

    # Scarcity: capacity per remaining order vs the ~3 units an average
    # order needs. Below 1.0 we are capacity-poor and must be picky.
    cap_per_order = capacity_left / max(orders_left, 1)
    scarcity = max(0.0, 1.5 - cap_per_order)  # 0 when plentiful, up to ~1.5

    # Value density: ceiling per unit ranges ~1.6 (8/5) to 28 (28/1);
    # cost is 3/unit, so density above ~6 is a rich order.
    density = ceiling / size

    # Endgame: with few orders left, stranded capacity is worthless.
    endgame = 1.0 if orders_left <= 4 else 0.0

    # Coefficients tuned in local simulation against fixed-margin opponents
    # (5%-100%): capacity is scarce enough that a healthy base margin beats
    # undercutting, because winning cheap orders strands capacity.
    margin_rate = 0.40 + 0.40 * scarcity + 0.03 * max(0.0, density - 4.0)
    margin_rate -= 0.10 * endgame
    if size >= 4:
        margin_rate += 0.05
    margin_rate = min(max(margin_rate, 0.02), 0.85)

    raw = cost * (1.0 + margin_rate)
    # Fixed 0.25-point grid keeps bids deterministic and avoids ties
    # clustering exactly on round numbers other bots favour.
    snapped = round(raw * 4) / 4.0 + 0.01
    return min(max(snapped, cost + 0.01), float(ceiling))


class Strategy:
    """Stateful wrapper tracking capacity across one duel."""

    def __init__(self):
        self.capacity = START_CAPACITY
        self.seen = 0

    def on_order(self, size, ceiling):
        self.seen += 1
        orders_left = TOTAL_ORDERS - self.seen + 1
        return bid(size, ceiling, self.capacity, orders_left)

    def on_win(self, size):
        self.capacity -= size
