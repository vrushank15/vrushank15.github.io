"""Nifty 50: direction of 09:15-09:30 (vs the day's OPEN) -> long or short at 09:30?
Run: python nifty_open_930_study.py      (delete data/nifty_1min.csv to re-download)"""
import math, os, time
import pandas as pd, requests

# ---- settings ----
START, END = "2025-12-12", "2026-12-11"
TARGET, STOP = 100, 50
EXIT_BEFORE_CAS = "15:15"   # time exit if neither target nor stop is hit
EXIT_AFTER_CAS = "15:00"    # same, for days on/after CAS_START
CAS_START = "2026-08-03"    # NSE Closing Auction Session start
COST = 5                    # assumed round-trip cost, in points

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "data", "nifty_1min.csv")
OUT = os.path.join(HERE, "nifty_open_930_daily.csv")
URL = "https://api.upstox.com/v3/historical-candle/NSE_INDEX%7CNifty%2050/minutes/1/{}/{}"


def load():
    if not os.path.exists(CACHE):
        rows, a, end = [], pd.Timestamp(START), pd.Timestamp(END)
        while a <= end:
            b = min(a + pd.Timedelta(days=24), end)
            r = requests.get(URL.format(b.date(), a.date()), timeout=60,
                             headers={"Accept": "application/json"})
            r.raise_for_status()
            rows += r.json()["data"]["candles"]
            a = b + pd.Timedelta(days=1)
            time.sleep(0.4)
        d = pd.DataFrame([x[:5] for x in rows], columns=["ts", "open", "high", "low", "close"])
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        d.sort_values("ts").to_csv(CACHE, index=False)
    d = pd.read_csv(CACHE)
    d["date"], d["time"] = d.ts.str[:10], d.ts.str[11:16]
    return d


def trade(bars, entry, side, exit_time):
    """side +1 long / -1 short. Returns result, exit time, points, both-hit flag."""
    for t, o, h, l in zip(bars.time, bars.open, bars.high, bars.low):
        if t >= exit_time:
            return "TIME", t, side * (o - entry), False
        best, worst = (h - entry, l - entry) if side == 1 else (entry - l, entry - h)
        if worst <= -STOP:                       # stop first if both hit
            return "STOP", t, -STOP, best >= TARGET
        if best >= TARGET:
            return "TARGET", t, TARGET, False
    raise ValueError("no exit bar")


def backtest(d):
    out, skipped = [], []
    for date, g in d.groupby("date"):
        g = g.set_index("time", drop=False)
        ex = EXIT_AFTER_CAS if date >= CAS_START else EXIT_BEFORE_CAS
        need = ["09:15", "09:29", "09:30", ex]
        n = len(g[(g.time >= "09:15") & (g.time <= ex)])
        full = (int(ex[:2]) * 60 + int(ex[3:])) - 555 + 1
        if any(t not in g.index for t in need) or n < full - 5:
            skipped.append((date, n)); continue
        op, c930, entry = g.open["09:15"], g.close["09:29"], g.open["09:30"]
        mv = round(c930 - op, 2)
        row = dict(date=date, open=op, close_930=c930, move=mv,
                   signal="POSITIVE" if mv > 0 else "NEGATIVE" if mv < 0 else "FLAT", entry=entry)
        for name, s in (("long", 1), ("short", -1)):
            r, t, p, both = trade(g[g.time >= "09:30"], entry, s, ex)
            row |= {f"{name}_result": r, f"{name}_exit": t, f"{name}_points": round(p, 2), f"{name}_both": both}
        out.append(row)
    return pd.DataFrame(out), skipped


def wilson(k, n, z=1.96):
    p, q = k / n, 1 + z * z / n
    m, h = (p + z * z / 2 / n) / q, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / q
    return f"{100*(m-h):.0f}-{100*(m+h):.0f}%"


def table(groups):
    rows = []
    for label, g in groups:
        for s in ("long", "short"):
            if not len(g): continue
            r, p, n = g[f"{s}_result"], g[f"{s}_points"], len(g)
            k = (r == "TARGET").sum()
            se = p.std() / math.sqrt(n)
            rows.append({"group": label, "trade": s.upper(), "days": n, "target": k,
                         "stop": (r == "STOP").sum(), "time": (r == "TIME").sum(),
                         "target%": round(100 * k / n, 1), "95%range": wilson(k, n),
                         "stop%": round(100 * (r == "STOP").mean(), 1),
                         "avg": round(p.mean(), 1), "avg_95%": f"{p.mean()-1.96*se:+.1f}..{p.mean()+1.96*se:+.1f}",
                         "total": round(p.sum()), "total_net": round(p.sum() - COST * n)})
    print(pd.DataFrame(rows).to_string(index=False), "\n")


def profit_table(sets):
    """Profit = points after COST above zero, so profitable time exits count as wins too."""
    rows = []
    for label, p in sets:
        net, n = p - COST, len(p)
        w = (net > 0).sum()
        cum = net.cumsum()
        dd = (cum.cummax().clip(lower=0) - cum).max()
        rows.append({"rule": label, "trades": n, "profitable": w, "prob_profit%": round(100 * w / n, 1),
                     "95%range": wilson(w, n), "avg_win": round(net[net > 0].mean(), 1),
                     "avg_loss": round(net[net <= 0].mean(), 1), "avg_gross": round(p.mean(), 2),
                     "avg_net": round(net.mean(), 2), "total_gross": round(p.sum()),
                     "total_net": round(net.sum()), "max_drawdown": round(dd)})
    print(pd.DataFrame(rows).to_string(index=False), "\n")


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    d = load()
    t, skipped = backtest(d)
    t.to_csv(OUT, index=False)
    print(f"{len(t)} days, {t.date.min()} to {t.date.max()}; skipped {skipped}")
    print("signals:", t.signal.value_counts().to_dict(), "| both-hit candles:", int(t.long_both.sum() + t.short_both.sum()))
    print("move 9:15-9:30 (abs) median:", t.move.abs().median(), "\n")
    P, N = t[t.signal == "POSITIVE"], t[t.signal == "NEGATIVE"]
    sig = [("POSITIVE", P), ("NEGATIVE", N)]
    print("== MAIN =="); table(sig + [("ALL DAYS", t)])
    S = t[t.signal != "FLAT"]
    follow = S.long_points.where(S.signal == "POSITIVE", S.short_points)
    fade = S.short_points.where(S.signal == "POSITIVE", S.long_points)
    print(f"== PROBABILITY AND SIZE OF PROFIT (net of {COST} pts cost) ==")
    profit_table([("POSITIVE -> LONG", P.long_points), ("POSITIVE -> SHORT", P.short_points),
                  ("NEGATIVE -> LONG", N.long_points), ("NEGATIVE -> SHORT", N.short_points),
                  ("FOLLOW opening", follow), ("FADE opening", fade)])
    mid = t.date.iloc[len(t) // 2]
    print(f"== HALVES (split {mid}) ==")
    table([(f"{a} {h}", g[(g.date < mid) if h == "H1" else (g.date >= mid)]) for a, g in sig for h in ("H1", "H2")])
    med = t.move.abs().median()
    print(f"== SIZE OF OPENING MOVE (median {med}) ==")
    table([(f"{a} {z}", g[(g.move.abs() <= med) if z == "small" else (g.move.abs() > med)]) for a, g in sig for z in ("small", "big")])
