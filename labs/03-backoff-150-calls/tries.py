"""How many of 150 callers give up if the retry rule (full jitter) allows only N tries?

Same model as sim.py. Run: python3 tries.py
"""
import heapq
import random
import statistics as st


def gave_up(seed, tries_allowed, callers=150, rate=15.0, burst=15.0, base=0.5, cap=20.0):
    rng = random.Random(seed)
    q = [(rng.uniform(0, .02), i, 0) for i in range(callers)]
    heapq.heapify(q)
    tokens, last, lost = burst, 0.0, 0
    while q:
        t, i, n = heapq.heappop(q)
        tokens, last = min(burst, tokens + (t - last) * rate), t
        if tokens >= 1 - 1e-9:
            tokens -= 1
        elif n == tries_allowed - 1:
            lost += 1
        else:
            heapq.heappush(q, (t + rng.uniform(0, min(cap, base * 2 ** n)) + rng.uniform(0, .02), i, n + 1))
    return lost


if __name__ == "__main__":
    for tries in (3, 5, 8, 10, 12, 15):
        r = [gave_up(s, tries) for s in range(200)]
        print(f"tries={tries}: median gave up {st.median(r)}, worst {max(r)}, "
              f"runs with any failure {sum(x > 0 for x in r)}/200")
