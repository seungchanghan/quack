#!/usr/bin/env python3
"""Recompute a claimed improvement from the author's own per-task numbers.

Headline numbers often hide which average they use. This prints all of them side by side.

  python3 -I stats.py change B1,T1 B2,T2 ...   # per-task baseline,treatment (lower = better, e.g. LOC, $)
  python3 -I stats.py rate K N                 # "100% safe" style claims: K successes of N trials
  python3 -I stats.py --selftest
"""
import math
import random
import statistics
import sys


def change(pairs, boot=10000, seed=0):
    """Percent change treatment vs baseline, four ways, plus a bootstrap 95% CI over tasks."""
    per = [100 * (t - b) / b for b, t in pairs]
    pooled = lambda ps: 100 * (sum(t for _, t in ps) - sum(b for b, _ in ps)) / sum(b for b, _ in ps)
    rng = random.Random(seed)
    # Limit: resamples tasks only; run-level noise inside each task is invisible from per-task means
    bs = sorted(pooled([rng.choice(pairs) for _ in pairs]) for _ in range(boot))
    return {
        "pooled (sum T / sum B)": pooled(pairs),
        "mean of per-task %": statistics.mean(per),
        "median per-task %": statistics.median(per),
        "best task": min(per),
        "worst task": max(per),
        "pooled 95% CI (task bootstrap)": (bs[int(0.025 * boot)], bs[int(0.975 * boot)]),
        "share of total saving from top 2 tasks": 100 * sum(sorted((b - t for b, t in pairs), reverse=True)[:2])
                                                  / max(sum(b - t for b, t in pairs), 1e-12),
        "baseline mean": statistics.mean(b for b, _ in pairs),
    }


def rate(k, n, z=1.96):
    """Observed rate and Wilson 95% interval."""
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return {"rate %": 100 * p, "95% CI %": (100 * (c - h), 100 * (c + h))}


def show(d):
    for k, v in d.items():
        v = f"{v[0]:+.1f} .. {v[1]:+.1f}" if isinstance(v, tuple) else f"{v:+.1f}"
        print(f"{k:42s} {v}")


def selftest():
    d = change([(100, 50), (100, 100)])
    assert d["pooled (sum T / sum B)"] == -25 and d["median per-task %"] == -25
    d = change([(1000, 100), (10, 10), (10, 10)])  # one huge task dominates the pooled number
    assert round(d["pooled (sum T / sum B)"]) == -88 and d["median per-task %"] == 0
    assert d["share of total saving from top 2 tasks"] == 100
    r = rate(20, 20)
    assert r["rate %"] == 100 and 83 < r["95% CI %"][0] < 84
    print("selftest ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selftest"]:
        selftest()
    elif a[:1] == ["change"] and len(a) > 2:
        show(change([tuple(map(float, x.split(","))) for x in a[1:]]))
    elif a[:1] == ["rate"] and len(a) == 3:
        show(rate(int(a[1]), int(a[2])))
    else:
        sys.exit(__doc__)
