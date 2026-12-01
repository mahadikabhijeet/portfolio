#!/usr/bin/env python3
"""Lab 01 - What does one AI request really cost?

Runs a fixed workload against local Ollama models and records real token counts,
latency and throughput. Paid-API cost is computed from the same token counts and a
price table you fill in from the provider's public pricing page (prices.json).

Usage: python3 bench.py [model ...]
"""
import json, sys, time, csv, urllib.request, pathlib, datetime, platform

HERE = pathlib.Path(__file__).parent
WORKLOAD = json.loads((HERE / "workload.json").read_text())
OLLAMA = "http://localhost:11434/api/generate"

def run(model, prompt):
    body = json.dumps({"model": model, "prompt": prompt, "stream": False,
                       "options": {"temperature": 0, "num_predict": 256}}).encode()
    t0 = time.time()
    with urllib.request.urlopen(urllib.request.Request(OLLAMA, body,
            {"Content-Type": "application/json"}), timeout=600) as r:
        d = json.load(r)
    wall = time.time() - t0
    return {
        "in_tokens": d.get("prompt_eval_count", 0),
        "out_tokens": d.get("eval_count", 0),
        "wall_s": round(wall, 2),
        "out_tok_per_s": round(d["eval_count"] / (d["eval_duration"] / 1e9), 1)
                         if d.get("eval_duration") else None,
    }

def main():
    models = sys.argv[1:] or ["llama3.2:3b", "qwen2.5:7b-instruct"]
    stamp = datetime.datetime.now().strftime("%Y-%m-%dT%H%M")
    out = HERE / "results" / f"local-{stamp}.csv"
    rows = []
    for m in models:
        run(m, "hi")  # warm-up so model load time is not counted
        for task in WORKLOAD:
            r = run(m, task["prompt"])
            rows.append({"model": m, "task": task["id"], **r})
            print(m, task["id"], r, flush=True)
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(f"\nmachine: {platform.machine()} {platform.platform()}\nwrote {out}")

if __name__ == "__main__":
    main()
