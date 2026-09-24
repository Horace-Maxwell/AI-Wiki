"""Original deterministic maze: Dyna-Q, not a reproduction of a book figure."""
import json
import random

WIDTH, HEIGHT = 5, 4
START, GOAL = (0, 0), (4, 0)
WALLS = frozenset({(2, 0), (2, 1), (2, 2)})
MOVES = ((1, 0), (0, 1), (-1, 0), (0, -1))


def transition(state, action, walls=WALLS):
    if state == GOAL:
        return 0.0, GOAL, True
    dx, dy = MOVES[action]
    candidate = (state[0] + dx, state[1] + dy)
    if (not 0 <= candidate[0] < WIDTH or not 0 <= candidate[1] < HEIGHT
            or candidate in walls):
        candidate = state
    terminal = candidate == GOAL
    return float(terminal), candidate, terminal


def update(q, state, action, reward, next_state, terminal, alpha=0.5, gamma=0.95):
    q.setdefault(state, [0.0] * 4)
    continuation = 0.0 if terminal else max(q.setdefault(next_state, [0.0] * 4))
    target = reward + gamma * continuation
    q[state][action] += alpha * (target - q[state][action])
    return target


def choose(q, state, rng, epsilon):
    row = q.setdefault(state, [0.0] * 4)
    if rng.random() < epsilon:
        return rng.randrange(4)
    best = max(row)
    return rng.choice([a for a in range(4) if row[a] == best])


def simulated_pair(model, rng):
    # State-uniform, then action-uniform: not uniform over all stored pairs.
    state = rng.choice(tuple(model))
    action = rng.choice(tuple(model[state]))
    return state, action, model[state][action]


def greedy_route(q, limit=100, walls=WALLS):
    state = START
    route = [state]
    for _ in range(limit):
        row = q.get(state, [0.0] * 4)
        action = max(range(4), key=row.__getitem__)  # deterministic evaluation ties
        _, state, done = transition(state, action, walls)
        route.append(state)
        if done:
            return dict(success=True, steps=len(route)-1, route=route)
        if state in route[:-1]:
            return dict(success=False, steps=None, route=route)
    return dict(success=False, steps=None, route=route)


def train(planning_steps, seed, real_budget=3000, epsilon=0.2, episode_limit=200):
    if (not isinstance(planning_steps, int) or planning_steps < 0
            or not isinstance(real_budget, int) or real_budget < 0
            or not 0 <= epsilon <= 1 or episode_limit < 1):
        raise ValueError("Invalid budget, exploration rate or episode limit.")
    exploration = random.Random(seed)
    planning = random.Random(seed + 1000003)
    q, model = {}, {}
    state, length = START, 0
    completions, truncations = [], 0
    snapshots = []
    for real_step in range(1, real_budget + 1):
        action = choose(q, state, exploration, epsilon)
        reward, next_state, done = transition(state, action)
        update(q, state, action, reward, next_state, done)
        model.setdefault(state, {})[action] = (reward, next_state, done)
        for _ in range(planning_steps):
            simulated_state, simulated_action, outcome = simulated_pair(model, planning)
            update(q, simulated_state, simulated_action, *outcome)
        state, length = next_state, length + 1
        if done:
            completions.append(dict(real_step=real_step, length=length))
        if done or length == episode_limit:
            truncations += int(not done)
            state, length = START, 0
        if real_step % 500 == 0:
            route = greedy_route(q)
            snapshots.append(dict(real_steps=real_step, model_backups=real_step*planning_steps,
                                  successes=len(completions), greedy_success=route['success'],
                                  greedy_steps=route['steps']))
    return dict(seed=seed, planning_steps=planning_steps, real_steps=real_budget,
                real_backups=real_budget, model_backups=real_budget*planning_steps,
                observed_pairs=sum(map(len, model.values())),
                successes=len(completions), truncations=truncations,
                first_success_step=completions[0]['real_step'] if completions else None,
                last_completed_length=completions[-1]['length'] if completions else None,
                snapshots=snapshots, final_route=greedy_route(q))


def experiment():
    return [train(n, seed) for n in (0, 5, 20) for seed in range(8)]


if __name__ == '__main__':
    print(json.dumps(experiment(), indent=2))
