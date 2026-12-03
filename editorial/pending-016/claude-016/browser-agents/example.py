"""Original synthetic browser-agent simulation. No model, browser or website is used:
a tiny shop is a Python state machine and both agents are hand-written rules."""
import json

PRODUCTS = [
    dict(pid='P1', title='folding desk walnut', kind='desk', text='folding desk, walnut top, needs assembly',
         attrs={'folding', 'walnut'}, options={'color': ['walnut', 'black']}, price=89.0),
    dict(pid='P2', title='small folding desk portable', kind='desk', text='small portable folding desk, fully assembled',
         attrs={'folding', 'portable', 'assembled'}, options={'color': ['black', 'white']}, price=59.0),
    dict(pid='P3', title='folding desk lamp', kind='lamp', text='folding desk lamp, portable, usb',
         attrs={'folding', 'portable'}, options={'color': ['white']}, price=19.0),
    dict(pid='P4', title='portable folding desk assembled', kind='desk', text='portable folding desk, assembled, steel legs',
         attrs={'folding', 'portable', 'assembled'}, options={'color': ['white', 'grey']}, price=72.0),
    dict(pid='P5', title='waterproof running shoes', kind='shoes', text='waterproof running shoes, soft sole',
         attrs={'waterproof', 'soft sole'}, options={'size': ['8', '9', '10'], 'color': ['blue', 'red']}, price=64.0),
    dict(pid='P6', title='running shoes mesh', kind='shoes', text='breathable mesh running shoes',
         attrs={'breathable'}, options={'size': ['9', '10'], 'color': ['red']}, price=45.0),
    dict(pid='P7', title='shoes waterproof hiking soft sole', kind='shoes', text='waterproof hiking shoes, soft sole',
         attrs={'waterproof', 'soft sole'}, options={'size': ['9', '11'], 'color': ['brown', 'blue']}, price=95.0),
    dict(pid='P8', title='green tea organic 2 pack', kind='tea', text='organic green tea, pack of 2',
         attrs={'organic'}, options={'size': ['pack of 2']}, price=12.0),
    dict(pid='P9', title='green tea bags', kind='tea', text='green tea bags, caffeine free, organic',
         attrs={'organic', 'caffeine free'}, options={'size': ['pack of 1', 'pack of 3']}, price=9.0),
    dict(pid='P10', title='decaf green tea', kind='tea', text='decaf green tea, organic',
         attrs={'organic', 'caffeine free'}, options={'size': ['pack of 2']}, price=9.5),
]
BY_ID = {p['pid']: p for p in PRODUCTS}

INSTRUCTIONS = [
    dict(query='small folding desk portable assembled', kind='desk', attrs={'portable', 'assembled'},
         options={'color': 'white'}, budget=80.0),
    dict(query='waterproof running shoes soft sole', kind='shoes', attrs={'waterproof', 'soft sole'},
         options={'size': '9', 'color': 'blue'}, budget=70.0),
    dict(query='green tea organic caffeine free', kind='tea', attrs={'organic', 'caffeine free'},
         options={'size': 'pack of 3'}, budget=15.0),
    dict(query='folding desk walnut', kind='desk', attrs={'folding', 'walnut'},
         options={'color': 'black'}, budget=100.0),
    dict(query='caffeine free organic tea under 10', kind='tea', attrs={'organic', 'caffeine free'},
         options={'size': 'pack of 2'}, budget=10.0),
]


def reward(instr, pid, chosen):
    """WebShop-style reward: type gate times the matched fraction of attributes, options and price."""
    p = BY_ID[pid]
    r_type = 1.0 if p['kind'] == instr['kind'] else 0.0
    att = len(instr['attrs'] & p['attrs'])
    opt = sum(chosen.get(k) == v for k, v in instr['options'].items())
    price_ok = int(p['price'] <= instr['budget'])
    return r_type * (att + opt + price_ok) / (len(instr['attrs']) + len(instr['options']) + 1)


def search(query, top=3):
    words = query.split()
    scored = [(-sum(w in p['title'].split() for w in words), p['pid']) for p in PRODUCTS]
    return [pid for _, pid in sorted(scored)[:top]]


def first_result_agent(instr):
    """Rule baseline: search the instruction text, buy the first result with default options."""
    results = search(instr['query'])
    pid = results[0]
    chosen = {k: v[0] for k, v in BY_ID[pid]['options'].items()}
    actions = [f"search[{instr['query']}]", f'click[{pid}]', 'click[buy]']
    return pid, chosen, actions


def reading_agent(instr):
    """Opens every result, reads visible text and price, picks the best match and sets options."""
    results = search(instr['query'])
    actions = [f"search[{instr['query']}]"]
    best = None
    for pid in results:
        p = BY_ID[pid]
        actions += [f'click[{pid}]', 'click[back]']
        seen = sum(a in p['text'] for a in instr['attrs'])
        offered = sum(v in p['options'].get(k, []) for k, v in instr['options'].items())
        key = (seen + offered + (p['price'] <= instr['budget']), -p['price'])
        if best is None or key > best[0]:
            best = (key, pid)
    pid = best[1]
    chosen = {}
    actions.append(f'click[{pid}]')
    for k, values in BY_ID[pid]['options'].items():
        want = instr['options'].get(k)
        chosen[k] = want if want in values else values[0]
        actions.append(f'click[{chosen[k]}]')
    actions.append('click[buy]')
    return pid, chosen, actions


def offline_step_eval(reference, predict):
    """Mind2Web-style: each step is scored given the reference history; a task succeeds only if every step does."""
    hits = [predict(reference[:t]) == reference[t] for t in range(len(reference))]
    return sum(hits) / len(hits), all(hits)


if __name__ == '__main__':
    table, summary = [], {}
    for name, agent in (('first_result', first_result_agent), ('reading', reading_agent)):
        rewards, steps = [], []
        for i, instr in enumerate(INSTRUCTIONS):
            pid, chosen, actions = agent(instr)
            r = reward(instr, pid, chosen)
            rewards.append(r)
            steps.append(len(actions))
            table.append(dict(agent=name, task=i, results=search(instr['query']), bought=pid,
                              options=chosen, reward=round(r, 4), actions=len(actions)))
        summary[name] = dict(score=round(100 * sum(rewards) / len(rewards), 2),
                             success_rate=sum(r == 1.0 for r in rewards) / len(rewards),
                             mean_actions=sum(steps) / len(steps))

    instr = INSTRUCTIONS[0]
    reference = [f"search[{instr['query']}]", 'click[P4]', 'click[white]', 'click[buy]']
    alternative = [f"search[{instr['query']}]", 'click[P2]', 'click[white]', 'click[buy]']
    predict = lambda history: alternative[len(history)]
    step_sr, task_ok = offline_step_eval(reference, predict)
    compounding = {f'p={p}': {f'L={L}': round(p ** L, 4) for L in (4, 7, 14)} for p in (0.9, 0.52)}
    print(json.dumps(dict(
        per_task=table, summary=summary,
        offline_vs_online=dict(reference_item='P4', agent_item='P2',
                               online_reward_reference=round(reward(instr, 'P4', {'color': 'white'}), 4),
                               online_reward_agent=round(reward(instr, 'P2', {'color': 'white'}), 4),
                               offline_step_success=round(step_sr, 4), offline_task_success=task_ok),
        all_steps_right_if_independent=compounding,
    ), indent=1))
