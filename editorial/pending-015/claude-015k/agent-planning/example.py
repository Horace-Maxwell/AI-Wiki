"""Original synthetic Blocksworld study. No language model or network is called.

A scripted proposer stands in for an LLM that writes plausible plans; an exact
validator plays the role of a plan checker; breadth-first search is the sound planner.
"""
import random
from collections import deque

BLOCKS = 'ABCD'


def random_state(rng):
    order = list(BLOCKS)
    rng.shuffle(order)
    towers, i = [], 0
    while i < len(order):
        size = rng.randint(1, len(order) - i)
        towers.append(order[i:i + size])
        i += size
    facts = {('armempty',)}
    for tower in towers:
        facts.add(('ontable', tower[0]))
        for low, high in zip(tower, tower[1:]):
            facts.add(('on', high, low))
        facts.add(('clear', tower[-1]))
    return frozenset(facts)


def support(state, x):
    for f in state:
        if f[0] == 'on' and f[1] == x:
            return f[2]
    return 'table' if ('ontable', x) in state else None


def apply(state, action):
    """Return (next_state, None) or (None, reason) using STRIPS-style rules."""
    name, x, y = action[0], action[1], (action[2] if len(action) > 2 else None)
    s = set(state)
    if name in ('pickup', 'unstack'):
        if ('armempty',) not in s:
            return None, ('arm-busy', x)
        if ('clear', x) not in s:
            top = next(f[1] for f in s if f[0] == 'on' and f[2] == x)
            return None, ('not-clear', x, top)
        place = ('ontable', x) if name == 'pickup' else ('on', x, y)
        if place not in s:
            return None, ('wrong-support', x, support(state, x))
        s -= {place, ('clear', x), ('armempty',)}
        s.add(('holding', x))
        if name == 'unstack':
            s.add(('clear', y))
    else:
        if ('holding', x) not in s:
            return None, ('not-holding', x)
        if name == 'stack' and ('clear', y) not in s:
            top = next(f[1] for f in s if f[0] == 'on' and f[2] == y)
            return None, ('not-clear', y, top)
        s -= {('holding', x)}
        s |= {('clear', x), ('armempty',)}
        if name == 'stack':
            s.discard(('clear', y))
            s.add(('on', x, y))
        else:
            s.add(('ontable', x))
    return frozenset(s), None


def validate(state, plan, goal):
    for i, action in enumerate(plan):
        nxt, reason = apply(state, action)
        if reason:
            return False, i, reason, state
        state = nxt
    return goal <= state, len(plan), None if goal <= state else ('goal-unmet',), state


def successors(state):
    held = [f[1] for f in state if f[0] == 'holding']
    if held:
        x = held[0]
        acts = [('putdown', x)] + [('stack', x, y) for y in BLOCKS if y != x]
    else:
        acts = [('pickup', x) for x in BLOCKS] + [('unstack', x, y) for x in BLOCKS for y in BLOCKS if x != y]
    for a in acts:
        nxt, reason = apply(state, a)
        if not reason:
            yield a, nxt


def bfs(init, goal):
    frontier, parent = deque([init]), {init: None}
    expanded = 0
    while frontier:
        s = frontier.popleft()
        expanded += 1
        if goal <= s:
            plan = []
            while parent[s]:
                s, a = parent[s]
                plan.append(a)
            return plan[::-1], expanded
        for a, nxt in successors(s):
            if nxt not in parent:
                parent[nxt] = (s, a)
                frontier.append(nxt)
    return None, expanded


def grab(state, x):
    below = support(state, x)
    return ('pickup', x) if below == 'table' else ('unstack', x, below)


def bottom_up(goal_atoms):
    pending, ordered = list(goal_atoms), []
    while pending:
        for atom in pending:
            if not any(other[1] == atom[2] for other in pending):
                ordered.append(atom)
                pending.remove(atom)
                break
    return ordered


def propose(init, goal_atoms):
    """Scripted 'plausible' plan: one grab+stack per goal atom, written from the initial state only."""
    plan = []
    for _, x, y in goal_atoms:
        plan += [grab(init, x), ('stack', x, y)]
    return plan


def repair(plan, index, reason, state, goal_atoms):
    """Local edit driven only by the validator's first error message."""
    prefix, rest = plan[:index], plan[index:]
    kind = reason[0]
    if kind == 'not-clear':
        blocker, under = reason[2], reason[1]
        return prefix + [('unstack', blocker, under), ('putdown', blocker)] + rest
    if kind == 'wrong-support':
        return prefix + [grab(state, reason[1])] + rest[1:]
    if kind == 'arm-busy':
        held = next(f[1] for f in state if f[0] == 'holding')
        return prefix + [('putdown', held)] + rest
    if kind == 'not-holding':
        return prefix + [grab(state, reason[1])] + rest
    unmet = [a for a in goal_atoms if a not in state]
    extra = []
    for _, x, y in bottom_up(unmet):
        extra += [('grab-later', x), ('stack', x, y)]
    return prefix + extra


def materialize(plan, state):
    out = []
    for a in plan:
        if a[0] == 'grab-later':
            a = grab(state, a[1])
        out.append(a)
        nxt, reason = apply(state, a)
        if reason:
            out.extend(plan[len(out):])
            return out
        state = nxt
    return out


def backprompt(init, goal, goal_atoms, rounds):
    plan = propose(init, goal_atoms)
    for r in range(rounds + 1):
        plan = materialize(plan, init)
        ok, index, reason, state = validate(init, plan, goal)
        if ok:
            return plan, r
        if r == rounds:
            return None, r
        plan = repair(plan, index, reason, state, goal_atoms)


def mistranslate(init, rng):
    stacked = sorted(f for f in init if f[0] == 'on')
    if not stacked:
        return init, False
    _, x, y = rng.choice(stacked)
    wrong = set(init) - {('on', x, y)}
    wrong |= {('ontable', x), ('clear', y)}
    return frozenset(wrong), True


def main(seed=0, n=200, rounds=15):
    rng = random.Random(seed)
    stats = dict(proposer_valid=0, repaired_valid=0, repair_rounds=[], excess=[], optimal=[],
                 expanded=[], translated=0, translated_fail=0)
    for _ in range(n):
        init = random_state(rng)
        goal_atoms = []
        while not goal_atoms or set(goal_atoms) <= init:
            goal_atoms = sorted(f for f in random_state(rng) if f[0] == 'on')
        rng.shuffle(goal_atoms)
        goal = frozenset(goal_atoms)
        best, expanded = bfs(init, goal)
        stats['optimal'].append(len(best))
        stats['expanded'].append(expanded)
        if validate(init, propose(init, goal_atoms), goal)[0]:
            stats['proposer_valid'] += 1
        plan, used = backprompt(init, goal, goal_atoms, rounds)
        if plan is not None:
            stats['repaired_valid'] += 1
            stats['repair_rounds'].append(used)
            stats['excess'].append(len(plan) - len(best))
        wrong, changed = mistranslate(init, rng)
        if changed:
            stats['translated'] += 1
            wrong_plan, _ = bfs(wrong, goal)
            if not validate(init, wrong_plan, goal)[0]:
                stats['translated_fail'] += 1
    mean = lambda xs: round(sum(xs) / len(xs), 3)
    print('instances', n, 'blocks', len(BLOCKS), 'seed', seed)
    print('bfs_valid', n, 'mean_optimal_length', mean(stats['optimal']), 'mean_expanded', mean(stats['expanded']))
    print('proposer_valid', stats['proposer_valid'])
    print('backprompt_valid', stats['repaired_valid'], 'round_budget', rounds)
    print('mean_rounds_when_valid', mean(stats['repair_rounds']), 'max_rounds', max(stats['repair_rounds']))
    print('valid_within_budget', {b: sum(r <= b for r in stats['repair_rounds']) for b in (0, 1, 2, 4, 8)})
    print('mean_excess_steps', mean(stats['excess']), 'max_excess_steps', max(stats['excess']))
    print('optimal_after_repair', sum(e == 0 for e in stats['excess']))
    print('mistranslated', stats['translated'], 'plan_fails_in_true_world', stats['translated_fail'])


if __name__ == '__main__':
    main()
