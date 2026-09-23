

def train(seed=0, steps=3000, period=40):
    steps, period = integer(steps, 1), integer(period, 1)
    online = network(seed)
    target = copy_network(online)
    rng = random.Random(seed + 1009)
    initial_policy, initial_return = evaluate(online)
    memory, cursor, updates, state = [], 0, 0, 0
    snapshots = []
    for step in range(steps):
        action = rng.randrange(2) if rng.random() < .25 else int(forward(online, encode([state]))[0].argmax())
        reward, next_state, done = transition(state, action)
        row = (state, action, reward, next_state, done)
        if len(memory) < 64:
            memory.append(row)
        else:
            memory[cursor] = row
        cursor = (cursor + 1) % 64
        state = 0 if done else next_state
        if len(memory) < 16:
            continue
        batch = [memory[rng.randrange(len(memory))] for _ in range(16)]
        s, a, r, ns, d = zip(*batch)
        y = targets(target, r, encode(ns), d)
        loss, gradients = loss_gradient(online, encode(s), a, y)
        for k in online:
            online[k] -= .03 * gradients[k]
        updates += 1
        if updates % period == 0:
            update_target(target, online)
        if (step + 1) % 500 == 0:
            policy, ret = evaluate(online)
            snapshots.append(dict(step=step + 1, updates=updates, minibatch_loss=loss, policy=policy, greedy_return=ret))
    policy, ret = evaluate(online)
    expected = np.array([[.2, .9 ** 3], [.2, .9 ** 2], [.2, .9], [.2, 1.]])
    q = forward(online, encode(range(4)))[0]
    return dict(seed=seed, steps=steps, updates=updates, target_copies=updates // period,
                initial_policy=initial_policy, initial_return=initial_return,
                policy=policy, greedy_return=ret, optimal_return=.9 ** 3,
                max_q_error=float(np.abs(q - expected).max()), q=q.tolist(), checkpoints=snapshots)


def demo():
    runs = [train(seed) for seed in range(8)]
    return dict(model='Original four-state teaching MDP; 1-8-8-2 tanh Q-network',
                exploration=.25, capacity=64, batch_size=16, learning_rate=.03,
                gamma=.9, hard_copy_every_gradient_updates=40, runs=runs,
                mean_return=float(np.mean([x['greedy_return'] for x in runs])),
                maximum_q_error=max(x['max_q_error'] for x in runs))
