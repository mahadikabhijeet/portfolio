# Lab 03: 150 callers, one rate limit

**Track:** DevOps · **Type:** Research · **Status:** first result, 2026-12-31

## Question
150 release jobs call an API that accepts 15 calls a second. Which retry rule finishes with the least waste?

## Method
`sim.py` models a token bucket (15 a second, burst of 15) and four rules, 200 runs each with fixed random seeds.
It is synthetic: no real service, no employer code or data.

## Result
| Rule | Median finish | Worst finish | Median refused calls |
|---|---|---|---|
| Fixed 1 s | 9.1 s | 9.2 s | 675 |
| Exponential | 111.7 s | 111.7 s | 738 |
| Exponential + full jitter | 19.5 s | 26.2 s | 542 |
| Paced, no retries needed | 9.9 s | 9.9 s | 0 |

## Other settings
`sweep.py` changes the number of callers, the limit or the burst and writes `sweep.csv`. In a long queue full
jitter beat plain backoff; with 50 callers, or 50 calls a second, it did not. Pacing refused no calls in all six cases.

Write-up: https://abhijeetmahadik.com/work/release-pipeline-rate-limits/

## Reproduce
```bash
python3 sim.py
python3 sweep.py
python3 tries.py   # how many callers give up with only N tries: 8 lost one in 2 of 200 runs, 10 in none
```
