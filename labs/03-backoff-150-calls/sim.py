"""150 callers, one API that accepts 15 calls a second. Which retry rule finishes with the least waste?

Model: a token bucket (15 a second, burst of 15). Every caller starts at time 0 and retries until accepted.
Synthetic: no real service, employer code or employer data. Run: python3 sim.py
"""
import csv, heapq, random, statistics as st

CALLERS, RATE, BURST, BASE, CAP, RUNS = 150, 15.0, 15.0, 0.5, 20.0, 200


def wait(rule, tries, rng):
    top = min(CAP, BASE * 2 ** tries)
    return {"fixed 1 s": 1.0, "exponential": top, "exponential + full jitter": rng.uniform(0, top)}[rule]


def run(rule, seed):
    rng = random.Random(seed)
    # up to 20 ms of network noise, so callers do not arrive at exactly the same instant
    q = [(i / RATE if rule == "paced, no retries needed" else rng.uniform(0, .02), i, 0) for i in range(CALLERS)]
    heapq.heapify(q)
    tokens, last, refused, end = BURST, 0.0, 0, 0.0
    while q:
        t, i, tries = heapq.heappop(q)
        tokens, last = min(BURST, tokens + (t - last) * RATE), t
        if tokens >= 1 - 1e-9:
            tokens, end = tokens - 1, t
        else:
            refused += 1
            heapq.heappush(q, (t + wait(rule, tries, rng) + rng.uniform(0, .02), i, tries + 1))
    return end, refused


if __name__ == "__main__":
    rows = []
    for rule in ("fixed 1 s", "exponential", "exponential + full jitter", "paced, no retries needed"):
        r = [run(rule, s) for s in range(RUNS)]
        rows.append([rule, round(st.median(x[0] for x in r), 1), round(max(x[0] for x in r), 1), round(st.median(x[1] for x in r))])
    head = ["rule", "median_finish_s", "worst_finish_s", "median_refused_calls"]
    with open("results.csv", "w", newline="") as f:
        csv.writer(f).writerows([head] + rows)
    for x in [head] + rows:
        print(x)
