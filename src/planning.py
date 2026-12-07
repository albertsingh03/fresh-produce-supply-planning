"""Weekly supply planning for perishable produce, simulated on invented data.

Each week we decide how much of each item to buy for next week. Buy too little and customers go unserved;
buy too much and stock expires. How much to over-buy depends on the margin and on how long the item keeps,
which is the classic newsvendor trade-off. We compare three buying policies on identical demand."""
import math, random, statistics
from statistics import NormalDist

WEEKS = 78
HISTORY = 12            # weeks of history before scoring starts
ITEMS = {  # name: (mean weekly demand, noise sd share, shelf life in weeks, unit cost, price, seasonality amplitude)
    "leafy greens": (800, 0.30, 1, 1.2, 3.6, 0.10),
    "tomatoes": (1500, 0.22, 2, 0.9, 1.7, 0.20),
    "bananas": (2000, 0.15, 2, 0.8, 1.4, 0.05),
    "berries": (400, 0.35, 1, 3.5, 8.0, 0.25),
    "carrots": (1800, 0.12, 3, 0.5, 0.95, 0.05),
    "onions": (2500, 0.10, 3, 0.45, 0.8, 0.08),
    "mangoes": (700, 0.30, 2, 1.6, 4.4, 0.50),
    "herbs": (150, 0.40, 1, 2.0, 7.0, 0.10),
}
SALVAGE = 0.0           # expired stock is worth nothing


def make_demand(seed=8):
    rng = random.Random(seed)
    out = {}
    for name, (mu, sd, _, _, _, amp) in ITEMS.items():
        out[name] = [max(0, round(rng.gauss(mu * (1 + amp * math.sin(2 * math.pi * w / 52)), sd * mu))) for w in range(WEEKS)]
    return out


def critical_ratio(price, cost, salvage=SALVAGE):
    """Share of the time we want to avoid running out: underage cost / (underage + overage cost)."""
    under, over = price - cost, cost - salvage
    return under / (under + over)


def leftover_value(cost, shelf):
    """Approximation: stock that can wait another week is not a total loss, because it can still be sold.
    1-week items keep nothing; longer-lived items keep part of their cost, capped at 80%."""
    return cost * min(0.8, (shelf - 1) * 0.4)


def newsvendor_z(price, cost, shelf=1):
    cr = critical_ratio(price, cost, leftover_value(cost, shelf))
    return NormalDist().inv_cdf(min(0.999, max(0.001, cr)))


def forecast(history, window=6):
    f = statistics.fmean(history[-window:])
    # one-step errors of the same method over the last 12 weeks
    errs = [history[i] - statistics.fmean(history[max(0, i - window):i] or [history[i]]) for i in range(max(window, len(history) - 12), len(history))]
    return f, (statistics.pstdev(errs) if len(errs) > 1 else 0.0)


def usable(stock, shelf):
    """stock: list of [age_in_weeks, qty], oldest first. Units that will still be sellable next week."""
    return sum(q for a, q in stock if a + 1 < shelf)


def run_item(name, demand, z_fn, farm_cap_share=0.9, seed=1):
    mu, _, shelf, cost, price, _ = ITEMS[name]
    cost2 = cost * 1.25                     # second source is dearer
    cap1 = mu * farm_cap_share
    stock, arrivals = [], 0.0
    dem = served = wasted = received = 0
    spend = revenue = lost = 0.0
    for w in range(HISTORY, WEEKS):
        hist = demand[:w]
        # 1. last week's order arrives
        if arrivals:
            stock.append([0, arrivals]); received += arrivals
        # 2. serve demand, oldest stock first
        d = demand[w]; need = d
        for b in stock:
            take = min(b[1], need); b[1] -= take; need -= take
        s = d - need
        dem += d; served += s; revenue += s * price; lost += (d - s) * price
        # 3. age stock, throw away what has expired
        for b in stock:
            b[0] += 1
        wasted += sum(q for a, q in stock if a >= shelf)
        stock = [b for b in stock if b[0] < shelf and b[1] > 0]
        # 4. decide next week's order
        f, sd = forecast(hist + [d])
        target = f + z_fn(price, cost, shelf) * sd
        order = max(0.0, target - usable(stock, shelf))
        q1 = min(order, cap1); q2 = order - q1
        spend += q1 * cost + q2 * cost2
        arrivals = order
    return {"demand": dem, "served": served, "wasted": wasted, "received": received, "spend": spend, "revenue": revenue, "lost": lost}


POLICIES = {"no safety stock (z=0)": lambda p, c, s: 0.0,
            "same safety stock for all (z=1.65)": lambda p, c, s: 1.65,
            "margin and shelf-life aware (newsvendor)": newsvendor_z}


def run_all(seed=8):
    demand = make_demand(seed)
    res = {}
    for pname, fn in POLICIES.items():
        per = {name: run_item(name, demand[name], fn) for name in ITEMS}
        tot = {k: sum(v[k] for v in per.values()) for k in ("demand", "served", "wasted", "received", "spend", "revenue", "lost")}
        tot["fill"] = tot["served"] / tot["demand"]
        tot["waste_rate"] = tot["wasted"] / tot["received"]
        tot["margin"] = tot["revenue"] - tot["spend"]
        res[pname] = {"total": tot, "items": per}
    return res


def margin_with_goodwill(total, g):
    """Gross margin minus g x the sales value of unserved demand (g = how much a missed sale costs beyond the lost margin)."""
    return total["margin"] - g * total["lost"]
