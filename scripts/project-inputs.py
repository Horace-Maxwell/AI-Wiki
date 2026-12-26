"""Read the course's own literals and freeze short random tapes for TS replay.

No downloaded code is executed. Recreate via python3 scripts/project-inputs.py --write.
"""
import ast
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'src/data'
DEST = DATA / 'project-inputs.json'


def literal(project, lang, name):
    for step in project['steps']:
        for stmt in ast.parse('\n'.join(step['code'][lang])).body:
            if (isinstance(stmt, ast.Assign) and isinstance(stmt.targets[0], ast.Name)
                    and stmt.targets[0].id == name):
                return ast.literal_eval(stmt.value)
    raise ValueError(name)


def roll_faces():
    rolls = []
    for seed in range(1, 13):
        cells = random.Random(seed)
        rolls.append([cells.random() for _ in range(49)])
    return rolls


def row_tapes(faces):
    selections = []
    for seed in range(1, 13):
        rng = random.Random(seed)
        prev = ''
        tape = []
        for r in range(7):
            options = [face[r] for face in faces if not r or face[r-1] == prev]
            i = rng.randrange(len(options))
            tape.append(i)
            prev = options[i]
        selections.append(tape)
    return selections


def maze_tape(plan):
    """At every step election of a random move occurs with probability .2.
    Record only exploration choices. TS recomputes the policy and state.
    """
    rng = random.Random(1)
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    table = [[0.]*4 for _ in range(20)]
    tape = []
    previews = []
    for episode in range(300):
        pos = 5
        for step in range(1, 201):
            pick = rng.randrange(4) if rng.random() < .2 else 4
            tape.append(str(pick))
            d = pick if pick < 4 else table[pos].index(max(table[pos]))
            dr, dc = directions[d]
            r, c = pos//5 + dr, pos%5 + dc
            nxt = r*5+c if 0 <= r < 4 and 0 <= c < 5 and plan[r][c] != '#' else pos
            token = plan[nxt//5][nxt%5]
            reward = 10 if token == 'E' else -10 if token == 'H' else -1
            table[pos][d] += .2*(reward+.9*max(table[nxt])-table[pos][d])
            pos = nxt
            if token == 'E':
                break
        if episode+1 in (1, 10, 50, 300):
            previews.append(step)
    assert previews == [72, 31, 7, 7]
    # Cover the sandbox's longest legal counterfactual, even if no walk exits.
    while len(tape) < 300 * 200:
        tape.append(str(rng.randrange(4) if rng.random() < .2 else 4))
    return ''.join(tape)


def school(n):
    """Sufficient statistics to vary the simulated effect without sampling again."""
    rng = random.Random(1)
    stats = []
    for i in range(n):
        sport = int(rng.random() < .5)
        chance = rng.random()
        time = 18 - 3*sport + rng.uniform(-1.5, 1.5)
        stats.append([sport, chance, time])
    result = []
    for coin in (False, True):
        groups = [[[0, 0.] for _ in range(2)] for _ in range(2)]
        for sport, chance, time in stats:
            treatment = int(chance < (.5 if coin else .8 if sport else .2))
            g = groups[sport][treatment]
            g[0] += 1
            g[1] += time
        result.append(groups)
    return result


def inputs(project, lang):
    key = project['id']
    read = lambda name: literal(project, lang, name)
    if key == 'text-classification':
        return {name:read(name) for name in ('junk','normal','test')}
    if key == 'time-series':
        return {name:read(name) for name in ('days','sales','week5')}
    if key == 'recommendation':
        return dict(ratings=read('ratings'))
    if key == 'image-classification':
        first = random.Random(1).sample(range(35), 6)
        remaining = sorted(set(range(35))-set(first))
        random.Random(1).shuffle(remaining)
        return dict(digits=read('digits'),flips=first+remaining)
    if key == 'small-language-model':
        rng = random.Random(1)
        return dict(names=read('names'), tape=[rng.random() for _ in range(160)])
    if key == 'retrieval':
        return dict(notes=read('notes'), queries=read('tests'))
    if key == 'reinforcement-learning':
        plan=read('plan')
        return dict(plan=plan, tape=maze_tape(plan))
    if key == 'tabular':
        return dict(mangoes=read('mangoes'),test=read('test'))
    if key == 'causal':
        return dict(school=[school(n) for n in (40,2000)])
    if key == 'generative':
        faces=read('faces')
        return dict(faces=faces,cellTape=roll_faces(),rowTape=row_tapes(faces))
    if key == 'reproduction':
        rng = random.Random(1)
        scores = [[]]
        for _ in range(10):
            scores.append([sum(rng.random()<p for _ in range(20)) for p in (.60,.65)])
        rng = random.Random(4)
        scores[0] = [sum(rng.random()<p for _ in range(20)) for p in (.60,.65)]
        return dict(scores=scores)
    if key == 'model-service':
        return dict(cases=read('cases'), days=[read('day1'),read('day2')])
    raise KeyError(key)


def source():
    data = {}
    for file in sorted((DATA/'projects').glob('*.json')):
        project = json.loads(file.read_text(encoding='utf-8'))
        data[file.stem]={lang: inputs(project,lang) for lang in ('en','zh')}
    return json.dumps(data, ensure_ascii=False, separators=(',',':')) + '\n'


if __name__=='__main__':
    result=source()
    if '--write' in sys.argv:
        DEST.write_text(result,encoding='utf-8')
    if result != DEST.read_text(encoding='utf-8'):
        sys.exit('Project inputs have changed. Recheck the programs before updating the tapes.')
    print('12 project input pairs and local Python draws verified')
