"""Does the result of sim.py hold with other numbers? Change one setting at a time.

Run: python3 sweep.py   (writes sweep.csv)
"""
import csv, statistics as st

import sim

RULES = ["fixed 1 s", "exponential", "exponential + full jitter", "paced, no retries needed"]
CASES = [
    ("as above", {}),
    ("50 callers", {"CALLERS": 50}),
    ("500 callers", {"CALLERS": 500}),
    ("5 calls a second, burst 5", {"RATE": 5.0, "BURST": 5.0}),
    ("50 calls a second, burst 50", {"RATE": 50.0, "BURST": 50.0}),
    ("15 a second, burst only 5", {"BURST": 5.0}),
]

if __name__ == "__main__":
    base = {k: getattr(sim, k) for k in ("CALLERS", "RATE", "BURST")}
    rows = [["case", "rule", "median_finish_s", "median_refused_calls"]]
    for name, change in CASES:
        for k, v in {**base, **change}.items():
            setattr(sim, k, v)
        for rule in RULES:
            r = [sim.run(rule, s) for s in range(sim.RUNS)]
            rows.append([name, rule, round(st.median(x[0] for x in r), 1), round(st.median(x[1] for x in r))])
    with open("sweep.csv", "w", newline="") as f:
        csv.writer(f).writerows(rows)
    for row in rows:
        print(row)
