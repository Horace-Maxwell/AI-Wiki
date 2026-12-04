import numpy as np

# Synthetic token-level simulation of one LLM server, written for teaching.
# No model runs: every step time comes from the made-up cost model below.

T_W = 10.0        # ms to read the weights once; the floor of every step
C_TOK = 0.025     # ms of compute per token processed in a step
C_KV = 0.0001     # ms per cached token that attention reads
CAPACITY = 16384  # KV-cache slots (one slot = one token)
BLOCK = 16        # tokens per block for the paged policies
MAX_NEW = 512     # output limit each client asks for; real outputs are shorter


def step_ms(n_tokens, cached):
    return max(T_W, C_TOK * n_tokens) + C_KV * cached


def make_requests(n, rate, seed):
    rng = np.random.default_rng(seed)
    arrive = np.cumsum(rng.exponential(1000.0 / rate, n))
    long_doc = rng.random(n) < 0.2
    prompt = np.where(long_doc, rng.integers(1024, 3073, n), rng.integers(32, 513, n))
    out = rng.integers(8, 257, n)
    return arrive, prompt, out


def blocks(tokens):
    return -(-tokens // BLOCK)


def run_static(arrive, prompt, out, max_batch=16):
    # Request-level batching: the batch is fixed until its longest request ends.
    n = len(arrive)
    times = [[] for _ in range(n)]
    t, i, acc = 0.0, 0, np.zeros(4)
    while i < n:
        t = max(t, arrive[i])
        batch = []
        while i < n and arrive[i] <= t and len(batch) < max_batch:
            longest = max([prompt[j] for j in batch] + [prompt[i]])
            if (len(batch) + 1) * (longest + MAX_NEW) > CAPACITY:
                break
            batch.append(i)
            i += 1
        b, L = len(batch), max(prompt[j] for j in batch)
        G = max(out[j] for j in batch)
        for k in range(G):
            dt = step_ms(b * L, 0) if k == 0 else step_ms(b, b * (L + k))
            t += dt
            real = sum(prompt[j] + min(k, out[j]) for j in batch)
            acc += dt * np.array([real, b * (L + MAX_NEW), b, 1])
            for j in batch:
                if k < out[j]:
                    times[j].append(t)
    return times, acc, 0


def run_iteration(arrive, prompt, out, mode, max_running=64, budget=512):
    # Iteration-level scheduling. mode: "reserve" (Orca-style slots for
    # prompt + MAX_NEW), "paged" (vLLM-style blocks, prefill first, preempt by
    # recomputation), "chunked" (paged + token budget per step, decodes first).
    n = len(arrive)
    times = [[] for _ in range(n)]
    gen = np.zeros(n, int)
    cache = np.zeros(n, int)
    need = prompt.copy()
    done = np.zeros(n, int)
    waiting, running = [], []
    t, nxt, preempted, reserved = 0.0, 0, 0, 0
    acc = np.zeros(4)
    total_blocks = CAPACITY // BLOCK
    while nxt < n or waiting or running:
        while nxt < n and arrive[nxt] <= t:
            waiting.append(nxt)
            nxt += 1
        waiting.sort()
        if not waiting and not running:
            t = arrive[nxt]
            continue
        used = sum(blocks(cache[j]) for j in running)
        fed = {}
        if mode == "reserve":
            for j in running:
                fed[j] = 1
            while waiting and len(running) < max_running:
                j = waiting[0]
                if reserved + prompt[j] + MAX_NEW > CAPACITY:
                    break
                reserved += prompt[j] + MAX_NEW
                running.append(waiting.pop(0))
                fed[j] = prompt[j]
        else:
            decoding = [j for j in running if done[j] == need[j]]
            admit_now = mode == "paged" and waiting and len(running) < max_running \
                and used + blocks(need[waiting[0]]) <= total_blocks
            if not admit_now:
                while used + sum(1 for j in decoding if cache[j] % BLOCK == 0) > total_blocks:
                    victim = max(running)
                    running.remove(victim)
                    used -= blocks(cache[victim])
                    if victim in decoding:
                        decoding.remove(victim)
                    cache[victim], done[victim] = 0, 0
                    need[victim] = prompt[victim] + gen[victim]
                    waiting.append(victim)
                    waiting.sort()
                    preempted += 1
                for j in decoding:
                    fed[j] = 1
                    used += cache[j] % BLOCK == 0
            room = budget - len(fed) if mode == "chunked" else 10**9
            partial = [j for j in running if done[j] < need[j]] if mode == "chunked" else []
            queue = partial + list(waiting)
            for j in queue:
                if room <= 0 or (j in waiting and len(running) >= max_running):
                    break
                if mode == "paged" and not admit_now:
                    break
                chunk = min(need[j] - done[j], room)
                extra = blocks(cache[j] + chunk) - blocks(cache[j])
                if used + extra > total_blocks:
                    break
                used += extra
                if j in waiting:
                    waiting.remove(j)
                    running.append(j)
                fed[j] = chunk
                room -= chunk
        cached = sum(cache[j] for j in running)
        dt = step_ms(sum(fed.values()), cached)
        t += dt
        for j, k in fed.items():
            cache[j] += k
            if mode != "reserve" and done[j] < need[j]:
                done[j] += k
            if mode == "reserve" or done[j] == need[j]:
                gen[j] += 1
                times[j].append(t)
        committed = reserved if mode == "reserve" else BLOCK * sum(blocks(cache[j]) for j in running)
        acc += dt * np.array([sum(cache[j] for j in running), committed, len(running), 1])
        for j in [j for j in running if gen[j] == out[j]]:
            running.remove(j)
            if mode == "reserve":
                reserved -= prompt[j] + MAX_NEW
    return times, acc, preempted


def report(name, arrive, out, result):
    times, acc, preempted = result
    assert all(len(ts) == o for ts, o in zip(times, out))
    first = np.array([ts[0] for ts in times]) - arrive
    gaps = np.concatenate([np.diff(ts) for ts in times])
    span = max(ts[-1] for ts in times) - arrive[0]
    print(f"  {name:8s} {1000 * len(times) / span:6.2f} {1000 * out.sum() / span:6.0f}"
          f" {np.percentile(first, 50) / 1000:6.2f} {np.percentile(first, 99) / 1000:6.2f}"
          f" {np.percentile(gaps, 50):6.1f} {np.percentile(gaps, 99):6.1f} {gaps.max():6.0f}"
          f" {acc[2] / acc[3]:6.1f} {100 * acc[0] / acc[1]:5.0f}% {preempted:5d}")


print("Synthetic LLM server: step = max(10 ms, 0.025 ms x tokens) + 0.0001 ms x cached tokens")
print(f"KV cache {CAPACITY} token slots; 20% of prompts are 1024-3072 tokens, the rest 32-512;")
print("outputs 8-256 tokens; clients ask for up to 512. 600 requests, Poisson arrivals.")
for rate in (2.0, 8.0):
    arrive, prompt, out = make_requests(600, rate, seed=18)
    print(f"\nArrival rate {rate:.0f} req/s")
    print("  policy    req/s  tok/s  TTFT50 TTFT99  TBT50  TBT99 TBTmax  batch  KVuse  preempt")
    print("                           (s)    (s)    (ms)   (ms)   (ms)          real/held")
    report("static", arrive, out, run_static(arrive, prompt, out))
    for mode in ("reserve", "paged", "chunked"):
        report(mode, arrive, out, run_iteration(arrive, prompt, out, mode))
