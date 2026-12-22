"""
Market-Making & Betting-Game Simulator

Assembled from your step-by-step solutions.
"""

import numpy as np

# Step 1 - expected_value
def expected_value(values, probabilities):
    """Return the expected value of the discrete distribution (values, probabilities)."""
    values = np.asarray(values, dtype=float)
    probabilities = np.asarray(probabilities, dtype=float)
    return np.dot(values, probabilities)

# Step 2 - one_reroll_die_value
def one_reroll_die_value(sides):
    """Solve the die game with one optional reroll.

    Returns a dict with value (expected winnings under the optimal policy)
    and reroll_faces (sorted faces to reroll).
    """
    n = np.arange(1, sides + 1)
    p = np.full(sides, 1 / sides)
    mu = expected_value(n, p)
    value = 0
    reroll_faces = []

    value = expected_value(np.maximum(n, mu), p) 
    reroll_faces = [int(f) for f in n if f < mu]

    return {"value": float(value),
            "reroll_faces": (reroll_faces)}

# Step 3 - pay_per_reroll_die_game
def pay_per_reroll_die_game(sides, reroll_cost):
    """Return the optimal stopping threshold and value of the pay-per-reroll die game."""
    V_star = float("-inf")
    t_star = None

    for t in range(1, sides + 1):
        v = (t + sides) / 2 - (t - 1) / (sides - t + 1) * reroll_cost
        if v > V_star:
            V_star = v
            t_star = t

    return {"threshold": t_star,
            "value": V_star,
            }

# Step 4 - red_black_card_game_value
from functools import lru_cache

def red_black_card_game_value(num_red, num_black):
    """Solve the red/black card game by dynamic programming.

    Returns a dict with value (expected payout under optimal stopping)
    and stop_now (whether to stop immediately).
    """
    r = num_red
    b = num_black

    @lru_cache(maxsize=None)
    def V(r, b):
        if r == 0 and b == 0: return 0
        if r == 0 and b != 0: return 0
        if r != 0 and b == 0: return r

        return max(0, r / (r+b) * (1 + V(r-1, b)) + b / (r+b) * (-1 + V(r, b-1)))

    if r > 0 and b > 0:    
        cont = r / (r+b) * (1 + V(r-1, b)) + b / (r+b) * (-1 + V(r, b-1))
    elif r > 0 and b == 0:
        cont = r
    elif r == 0 and b > 0:
        cont = -1
    elif r == 0 and b == 0:
        cont = 0

    value = float(max(0.0, cont))
    stop_now = cont <= 0.0

    return {"value": value,
            "stop_now": stop_now,
            }

# Step 5 - make_quotes
def make_quotes(fair_value, spread_width):
    # TODO: return a dict with 'bid' and 'ask' symmetric around fair_value with total width spread_width
    
    half = spread_width / 2 
    bid = fair_value - half
    ask = fair_value + half

    return {"bid": bid,
            "ask": ask,
            }

# Step 6 - execute_trade
def execute_trade(state, side, bid, ask, size=1):
    # TODO: apply a counterparty trade against your bid/ask and return updated state
    new_inv = state["inventory"]
    new_cash = state["cash"]

    if side == "buy":
        new_cash += size * ask
        new_inv -= size
    elif side == "sell":
        new_cash -= size * bid
        new_inv += size

    return {"cash": new_cash,
        "inventory": new_inv}

# Step 7 - mark_to_market_pnl
def mark_to_market_pnl(cash, inventory, settlement_value):
    # TODO: return total P&L given cash, remaining inventory, and settlement value.
    return cash + inventory * settlement_value

# Step 8 - adverse_selection_loss
import numpy as np

def adverse_selection_loss(fair_value, bid, ask, informed_values, informed_probabilities):
    # TODO: expected loss = E[(v-ask)*1{v>ask}] + E[(bid-v)*1{v<bid}] over informed_values.
    informed_values = np.asarray(informed_values, dtype=float)
    p = np.asarray(informed_probabilities, dtype=float)

    loss = np.sum(p * (np.maximum(informed_values - ask, 0) + np.maximum(bid - informed_values, 0)))

    return float(loss)

# Step 9 - uncertainty_spread
def uncertainty_spread(base_spread, uncertainty):
    """Return a spread width >= base_spread that grows with uncertainty."""
    # TODO: choose a spread width that is at least base_spread and increases with uncertainty.
    return base_spread + uncertainty

# Step 10 - inventory_skewed_quotes
def inventory_skewed_quotes(fair_value, spread_width, inventory, skew_strength):
    # TODO: return {'bid', 'ask'} shifted against inventory around fair_value
    bid = fair_value - spread_width / 2
    ask = fair_value + spread_width / 2

    if inventory == 0 or skew_strength == 0:
        shift = 0
        mid = fair_value
    else:
        shift = skew_strength * inventory
        mid = fair_value - shift

    if inventory > 0:
        bid -= shift * inventory
        ask -= shift * inventory
    elif inventory < 0:
        bid += shift * inventory
        ask += shift * inventory

    return {"bid": bid,
            "ask": ask,
            }

# Step 11 - update_fair_value_from_trade
def update_fair_value_from_trade(fair_value, side, bid, ask, adjustment):
    # TODO: Update the fair-value estimate after observing a counterparty trade on the given side.
    sign_side = 1 if side == "buy" else -1 
    half_spread = (ask - bid) / 2

    if adjustment == 0:
        fair_new = fair_value
    else:
        fair_new = fair_value + sign_side *  adjustment * half_spread

    return float(fair_new)

# Step 12 - update_remaining_card_value
def update_remaining_card_value(remaining_counts, revealed_value):
    # TODO: decrement the revealed card, prune zero counts, and return updated deck + mean value.
    updated_dict = dict(remaining_counts)
    updated_dict[revealed_value] -= 1

    if updated_dict[revealed_value] <= 0:
        del updated_dict[revealed_value]
    N = sum(updated_dict.values())

    if N == 0: 
        ev = 0.0
    else: 
        p = [c / N for c in updated_dict.values()]
        ev = expected_value(list(updated_dict.keys()), p)

    return {"remaining_counts": updated_dict,
            "expected_value": ev,
            }

# Step 13 - run_market_making_episode
def run_market_making_episode(true_value, counterparty_sides, initial_fair_value, config):
    # TODO: loop over counterparty_sides, quote, trade, update beliefs, then settle at true_value.
    base_spread = config.get("base_spread", 0)
    uncertainty = config.get("uncertainty", 0)
    skew_strength = config.get("skew_strength", 0)
    belief_adjustment = config.get("belief_adjustment", 0)

    cash = 0
    inv = 0
    fv = initial_fair_value
    history = []

    for side in counterparty_sides:
        sw = uncertainty_spread(base_spread, uncertainty)
        q = inventory_skewed_quotes(fv, sw, inv, skew_strength)
        st = execute_trade({"cash": cash, "inventory": inv}, side, q["bid"], q["ask"])
        cash, inv = st["cash"], st["inventory"]
        fv = update_fair_value_from_trade(fv, side, q["bid"], q["ask"], belief_adjustment)
        history.append({"bid": q["bid"], "ask": q["ask"], 
                        "side": side, "cash": cash, "inventory": inv, "fair_value": fv})

    pnl = mark_to_market_pnl(cash, inv, true_value)

    return {"pnl": pnl,
            "cash": cash,
            "inventory": inv,
            "fair_value": fv,
            "history": history,
            }

# Step 14 - summarize_episode_pnls
def summarize_episode_pnls(pnls):
    # TODO: return a dict with keys 'mean', 'std' (ddof=0), and 'worst' for the given P&L sequence.
    pnls = np.asarray(pnls, dtype=float)
    m = float(np.mean(pnls))
    std = float(np.std(pnls, ddof=0))
    worst = float(np.min(pnls))

    return {"mean": m,
            "std":std,
            "worst": worst}

