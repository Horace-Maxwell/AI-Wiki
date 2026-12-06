import numpy as np

# Illustrative only: an invented web of 4,000 sites, invented adoption rates,
# invented crawler names. Nothing here is calibrated to a real crawl.


def parse_robots(text):
    """Split a robots.txt file into groups: (set of agent tokens, list of rules)."""
    groups, agents, rules, in_rules = [], [], [], False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            if in_rules:
                groups.append((agents, rules))
                agents, rules, in_rules = [], [], False
            agents.append(value.lower())
        elif key in ("allow", "disallow") and agents:
            in_rules = True
            if value:
                rules.append((key, value))
    if agents:
        groups.append((agents, rules))
    return groups


def allowed(robots, status, agent, path="/"):
    """Decide one fetch, following the main rules of RFC 9309 (no wildcards in paths)."""
    if 400 <= status < 500:
        return True   # "unavailable": the crawler may access anything
    if status >= 500:
        return False  # "unreachable": assume complete disallow
    groups = parse_robots(robots)
    chosen = [r for a, r in groups if agent.lower() in a]
    if not chosen:
        chosen = [r for a, r in groups if "*" in a]
    rules = [rule for group in chosen for rule in group]
    best_len, verdict = -1, True
    for kind, pattern in rules:
        if path.startswith(pattern):
            longer = len(pattern) > best_len
            tie_allow = len(pattern) == best_len and kind == "allow"
            if longer or tie_allow:
                best_len, verdict = len(pattern), kind == "allow"
    return verdict


print("1. Robots.txt decisions for crawler 'BotA' (rules of RFC 9309)")
cases = [
    ("no file (HTTP 404)", "", 404, "/"),
    ("server error (HTTP 503)", "", 503, "/"),
    ("names BotA, disallow all", "User-agent: BotA\nDisallow: /", 200, "/"),
    ("names botb only", "User-agent: botb\nDisallow: /", 200, "/"),
    ("wildcard disallow all", "User-agent: *\nDisallow: /", 200, "/"),
    ("misspelled name BotA-AI", "User-agent: BotA-AI\nDisallow: /", 200, "/"),
    ("disallow /news, allow /news/open", "User-agent: *\nDisallow: /news\nAllow: /news/open", 200, "/news/open/1"),
]
for label, text, status, path in cases:
    verdict = "allowed" if allowed(text, status, "BotA", path) else "blocked"
    print(f"   {label:34s} {path:13s} -> {verdict}")

rng = np.random.default_rng(7)
n_sites = 4000
tokens = rng.lognormal(mean=0.0, sigma=2.0, size=n_sites)
tokens = tokens / tokens.sum()
order = np.argsort(-tokens)
head = np.zeros(n_sites, dtype=bool)
head[order[:200]] = True

months = np.arange(0, 25, 3)
announce = 12
# Monthly chance that a site starts restricting AI crawlers.
hazard_before = np.where(head, 0.002, 0.0005)
hazard_after = np.where(head, 0.04, 0.004)
start = np.full(n_sites, 10**6)
for m in range(25):
    h = hazard_before if m < announce else hazard_after
    new = (start == 10**6) & (rng.random(n_sites) < h)
    start[new] = m

styles = [
    "User-agent: BotA\nDisallow: /",
    "User-agent: BotA\nUser-agent: BotB\nDisallow: /",
    "User-agent: *\nDisallow: /\n\nUser-agent: SearchBot\nAllow: /",
    "User-agent: BotA-AI\nDisallow: /",
]
style = rng.choice(4, size=n_sites, p=[0.5, 0.2, 0.2, 0.1])
# Terms of service: some restricting sites also forbid AI use in their terms,
# and some sites forbid it only in their terms. Terms bind AI use, so the
# "robots+terms" policy applies them to the AI crawlers BotA and BotB only.
tos_with_robots = rng.random(n_sites) < 0.6
tos_only = (start == 10**6) & (rng.random(n_sites) < np.where(head, 0.30, 0.05))


def usable_share(month, agent, policy, mask):
    restricted = start <= month
    ok = np.ones(n_sites, dtype=bool)
    if policy in ("robots", "robots+terms"):
        for s in range(4):
            if not allowed(styles[s], 200, agent):
                ok &= ~(restricted & (style == s))
    if policy == "robots+terms" and agent in ("BotA", "BotB"):
        ok &= ~(restricted & tos_with_robots)
        ok &= ~(tos_only & (month >= announce))
    return tokens[mask & ok].sum() / tokens[mask].sum()


everyone = np.ones(n_sites, dtype=bool)
print()
print("2. Share of tokens BotA may use if it obeys robots.txt (announcement at month 12)")
print("   month   all sites   top-200 sites")
for m in months:
    print(f"   {m:5d}   {usable_share(m, 'BotA', 'robots', everyone):9.3f}   {usable_share(m, 'BotA', 'robots', head):13.3f}")

print()
print("3. Month 24: usable token share by crawler and policy (all sites / top-200)")
print("   crawler     ignore        robots        robots+terms")
for agent in ["BotA", "BotB", "ArchiveBot", "SearchBot"]:
    row = []
    for policy in ["ignore", "robots", "robots+terms"]:
        a = usable_share(24, agent, policy, everyone)
        b = usable_share(24, agent, policy, head)
        row.append(f"{a:.3f}/{b:.3f}")
    print(f"   {agent:10s}  " + "   ".join(row))

restricted24 = start <= 24
print()
print("4. Month 24 signal problems")
print(f"   sites restricting in robots.txt:   {restricted24.sum()} of {n_sites} ({restricted24[head].sum()} of 200 in the top)")
print(f"   ... misspelled crawler name:       {(restricted24 & (style == 3)).sum()} sites, {tokens[restricted24 & (style == 3)].sum():.3f} of all tokens")
print(f"   ... wildcard, also blocks archive: {(restricted24 & (style == 2)).sum()} sites, {tokens[restricted24 & (style == 2)].sum():.3f} of all tokens")
print(f"   terms ban AI, robots.txt silent:   {tos_only.sum()} sites, {tokens[tos_only].sum():.3f} of all tokens")
print(f"   top-200 share of all tokens:       {tokens[head].sum():.3f}")
