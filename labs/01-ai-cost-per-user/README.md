# Lab 01: What does one AI request really cost?

**Track:** LLMOps · **Type:** Research · **Status:** in progress

## Question
Startups here run AI features on cloud credits. When the credits end, what does each
request, and each user, actually cost? And when is running a small model yourself cheaper
than paying per token?

## Method
1. A fixed workload of 5 everyday tasks (`workload.json`): support reply, summary,
   classification, JSON extraction, small code.
2. `bench.py` runs it on local models through Ollama, with temperature 0 and a warm-up,
   and records real input/output tokens, wall time and tokens per second.
3. The same token counts are priced against paid APIs using `prices.json`, which is filled
   only from the providers' public pricing pages, with the date and URL.
4. Cost per user = requests per user per month × cost per request.

## First run (2026-12-01, Apple Silicon laptop, local only)

| Model | Avg output tok/s | Avg wall time per task |
|---|---|---|
| llama3.2:3b | ~54 (98 on 2-token replies) | 1.6 s |
| qwen2.5:7b-instruct | ~26 (51 on 2-token replies) | 3.6 s |

The raw data is in `results/`. Doubling model size roughly halved the speed on this machine.

## Still to do
- [ ] Fill in `prices.json` from 2 or 3 paid APIs (source URL and date for each)
- [ ] Add a quality check for each task (pass/fail), because cheap and wrong is not cheap
- [ ] Cost-per-user table at 1k / 10k / 100k monthly users
- [ ] Write-up and a 5-minute video

## Reproduce
```bash
ollama pull llama3.2:3b qwen2.5:7b-instruct
python3 bench.py llama3.2:3b qwen2.5:7b-instruct
```
