# A synthetic gridworld in which a correct reward still yields the wrong learned goal.
# Navigation is scripted; only the choice of which tile to walk to is learned (REINFORCE).
import numpy as np

SIZE, STEPS_MAX = 7, 30
SALIENCE = np.array([0.5, 1.0])   # assumption: colour is easier to perceive than the goal flag


def make_episode(rng, shifted, shuffle):
    """Three tiles: one goal (has a flag) and two plain tiles. Returns positions, features, goal index."""
    cells = rng.choice(SIZE * SIZE, size=4, replace=False)
    start, tiles = cells[0], cells[1:]
    flag = np.array([1, 0, 0])
    if shifted:                      # test: the goal is blue and one plain tile is red
        red = np.array([0, 1, 0])
    elif rng.random() < shuffle:     # diverse training episode: a random tile is red
        red = np.eye(3, dtype=int)[rng.integers(3)]
    else:                            # ordinary training episode: the goal is the red tile
        red = np.array([1, 0, 0])
    feats = np.stack([flag, red], axis=1) * SALIENCE
    return start, tiles, feats, 0


def walk(start, target):
    """Scripted shortest path on the grid; returns the number of steps taken."""
    (r0, c0), (r1, c1) = divmod(int(start), SIZE), divmod(int(target), SIZE)
    return min(abs(r0 - r1) + abs(c0 - c1), STEPS_MAX)


def policy(w, feats):
    logits = feats @ w
    p = np.exp(logits - logits.max())
    return p / p.sum()


def train(shuffle, episodes=3000, lr=0.5, seed=0):
    rng = np.random.default_rng(seed)
    w, baseline = np.zeros(2), 0.0
    for _ in range(episodes):
        _, _, feats, goal = make_episode(rng, shifted=False, shuffle=shuffle)
        p = policy(w, feats)
        a = rng.choice(3, p=p)
        r = 1.0 if a == goal else 0.0            # correct specification: reward only at the goal
        w += lr * (r - baseline) * (feats[a] - p @ feats)
        baseline += 0.05 * (r - baseline)
    return w


def evaluate(w, shifted, n=2000, seed=1):
    """Runs the trained stochastic policy; returns shares that reached a tile, the goal, a red tile."""
    rng = np.random.default_rng(seed)
    goal_hits = red_hits = reached = 0
    for _ in range(n):
        start, tiles, feats, goal = make_episode(rng, shifted=shifted, shuffle=0.0)
        a = rng.choice(3, p=policy(w, feats))
        reached += walk(start, tiles[a]) < STEPS_MAX
        goal_hits += a == goal
        red_hits += feats[a, 1] > 0
    return reached / n, goal_hits / n, red_hits / n


print("Part 1: proxy and intended reward agree in training, disagree after the shift")
for name, shifted in [("training distribution", False), ("shifted test", True)]:
    rng = np.random.default_rng(2)
    agree = 0
    for _ in range(1000):
        _, _, feats, goal = make_episode(rng, shifted=shifted, shuffle=0.0)
        red_tile = int(np.argmax(feats[:, 1]))
        agree += red_tile == goal
    print("  %-22s share of episodes where 'reach red' = 'reach goal': %.3f" % (name, agree / 1000))

print()
print("Part 2: correct reward, learned goal (shuffle = share of training episodes with random colours)")
print("  shuffle  w_flag  w_red   reached a tile  goal (train)  goal (shift)  red tile (shift)")
for shuffle in [0.0, 0.02, 0.10, 0.30]:
    w = train(shuffle)
    reach_tr, goal_tr, _ = evaluate(w, shifted=False)
    reach_te, goal_te, red_te = evaluate(w, shifted=True)
    print("  %5.2f   %6.2f  %6.2f   %6.3f/%5.3f    %8.3f      %8.3f      %8.3f"
          % (shuffle, w[0], w[1], reach_tr, reach_te, goal_tr, goal_te, red_te))

print()
print("Part 3: same experiment, training seeds 0-4 (goal reached after the shift)")
for shuffle in [0.0, 0.02, 0.10, 0.30]:
    vals = [evaluate(train(shuffle, seed=k), shifted=True)[1] for k in range(5)]
    print("  shuffle %.2f   mean %.3f   min %.3f   max %.3f" % (shuffle, np.mean(vals), min(vals), max(vals)))

print()
w = train(0.0)
p = policy(w, np.array([[1, 0], [0, 1], [0, 0]]) * SALIENCE)
print("Part 4: shuffle = 0 weights on a shifted episode (goal is blue, one plain tile is red)")
print("  scores  goal %.3f  red plain %.3f  blue plain %.3f" % (w[0] * SALIENCE[0], w[1] * SALIENCE[1], 0.0))
print("  choice probabilities  goal %.4f  red plain %.4f  blue plain %.4f" % tuple(p))
