"""Original offline ReAct-protocol demo: fictional pages, scripted policies, no language model."""
import json
import re

PAGES = {
    'Marrow Bridge': ['Marrow Bridge is a footbridge in Elsk.', 'It crosses the Pell river.',
                      'It was designed by Ivo Prand.', 'It opened in 1931.'],
    'Ivo Prand': ['Ivo Prand was a civil engineer.', 'He was born in Tavel.'],
    'Corran Library': ['Corran Library is a public library in Udo.', 'It has three reading rooms.',
                       'Its architect was Lena Vos.'],
    'Lena Vos': ['Lena Vos is an architect.', 'She has worked in Udo and Brask.', 'She was born in Merrin.'],
    'Halden Observatory': ['Halden Observatory was founded by Oda Kell.', 'It stands on a hill.'],
    'Oda Kell-Marsh': ['Oda Kell-Marsh was an astronomer.', 'She was born in Sorr.'],
    'Tarn Mill': ['Tarn Mill was founded by Rus Edo.', 'It closed in 1970.'],
    'Vell Tower': ['Vell Tower is a clock tower.', 'Its base was designed by committee.',
                   'Its spire was designed by several firms.', 'Its clock was designed by students.',
                   'Its stair was designed by hand.', 'Its roof was designed by Aster Quine.'],
    'Aster Quine': ['Aster Quine was a builder.', 'Aster Quine was born in Lisk.'],
    'Pell Ferry Terminal': ['Pell Ferry Terminal was designed by Ivo Prand.', 'It serves Elsk.'],
    'Udo Press': ['Udo Press is a publisher.', 'It prints maps.', 'It was founded by Mira Holt.'],
    'Mira Holt': ['Mira Holt was a printer.', 'She lived in Udo.', 'She trained in Brask.',
                  'She was born in Kesh.'],
    'Brask Station': ['Brask Station is a rail station.', 'It has two platforms.', 'It opened in 1960.'],
}
KEYWORDS = {'designer': ['designed by', 'architect was', 'design was by'],
            'founder': ['founded by'], 'birthplace': ['born in'], 'opened': ['opened in']}
QUESTIONS = [  # (id, topic, hop relation or None, final relation, gold answer)
    ('q1', 'Marrow Bridge', 'designer', 'birthplace', 'Tavel'),
    ('q2', 'Corran Library', 'designer', 'birthplace', 'Merrin'),
    ('q3', 'Halden Observatory', 'founder', 'birthplace', 'Sorr'),
    ('q4', 'Tarn Mill', 'founder', 'birthplace', 'unknown'),
    ('q5', 'Marrow Bridge', None, 'opened', '1931'),
    ('q6', 'Vell Tower', 'designer', 'birthplace', 'Lisk'),
    ('q7', 'Pell Ferry Terminal', None, 'designer', 'Ivo Prand'),
    ('q8', 'Udo Press', 'founder', 'birthplace', 'Kesh'),
    ('q9', 'Brask Station', None, 'opened', '1962'),
]
MEMORY = {'q1': 'Tavel', 'q2': 'Udo', 'q3': 'Brask', 'q4': 'Elsk', 'q5': '1929',
          'q6': 'Lisk', 'q7': 'Ivo Prand', 'q9': '1962'}
BUDGET = 7


class OfflineWiki:
    """search/lookup/finish over fixed fictional pages; thoughts never reach this object."""

    def __init__(self):
        self.page, self.keyword, self.hits, self.cursor, self.actions = None, None, [], 0, 0

    def act(self, action):
        self.actions += 1
        kind, arg = re.fullmatch(r'(search|lookup|finish)\[(.*)\]', action).groups()
        if kind == 'search':
            title = next((t for t in PAGES if t.lower() == arg.lower()), None)
            if title is None:
                words = set(arg.lower().split())
                similar = [t for t in PAGES if words & set(t.lower().replace('-', ' ').split())][:3]
                return 'Could not find %s. Similar: %s.' % (arg, similar)
            self.page, self.keyword = PAGES[title], None
            return ' '.join(self.page[:2])
        if kind == 'lookup':
            if self.page is None:
                return 'No page is open.'
            if arg != self.keyword:
                self.keyword, self.cursor = arg, 0
                self.hits = [s for s in self.page if arg.lower() in s.lower()]
            if self.cursor >= len(self.hits):
                return 'No more results.'
            self.cursor += 1
            return '(Result %d / %d) %s' % (self.cursor, len(self.hits), self.hits[self.cursor - 1])
        return 'Episode finished.'


def extract(text, keywords):
    for key in keywords:
        match = re.search(re.escape(key) + r' ((?:[A-Z][\w-]*|\d+)(?: [A-Z][\w-]*)*)', text)
        if match:
            return match.group(1)
    return None


class OutOfBudget(Exception):
    pass


def fixed_script(question):
    """Act-only baseline: one fixed action template, no reaction to failed observations."""
    _, topic, hop, final, _ = question
    env, trace, entity = OfflineWiki(), [], topic

    def do(action):
        trace.append(('action', action))
        trace.append(('observation', env.act(action)))
        return trace[-1][1]

    for relation in ([hop] if hop else []) + [final]:
        obs = do('search[%s]' % entity)
        value = extract(obs, KEYWORDS[relation][:1]) or extract(do('lookup[%s]' % KEYWORDS[relation][0]),
                                                                KEYWORDS[relation][:1])
        entity = value or entity
    do('finish[%s]' % entity)
    return entity, trace, env.actions


def react(question):
    """Scripted ReAct-style controller: a template thought precedes each action choice."""
    _, topic, hop, final, _ = question
    env, trace, entity = OfflineWiki(), [], topic

    def do(action):
        if env.actions >= BUDGET:
            raise OutOfBudget
        trace.append(('action', action))
        trace.append(('observation', env.act(action)))
        return trace[-1][1]

    def finish(answer, why):
        trace.append(('thought', why))
        do('finish[%s]' % answer)
        return answer, trace, env.actions

    try:
        for relation in ([hop] if hop else []) + [final]:
            trace.append(('thought', 'Need the %s of %s.' % (relation, entity)))
            obs = do('search[%s]' % entity)
            if obs.startswith('Could not find'):
                similar = re.findall(r"'([^']+)'", obs)
                if not similar:
                    return finish('unknown', 'No page or close title exists; abstain.')
                trace.append(('thought', 'Exact title missing; try %s.' % similar[0]))
                obs = do('search[%s]' % similar[0])
            value = extract(obs, KEYWORDS[relation])
            for key in KEYWORDS[relation]:
                while value is None:
                    obs = do('lookup[%s]' % key)
                    if obs == 'No more results.':
                        break
                    value = extract(obs, [key])
            if value is None:
                return finish('unknown', 'The page never states the %s.' % relation)
            trace.append(('thought', 'Observed %s = %s.' % (relation, value)))
            entity = value
        return finish(entity, 'Answer with the last observed value.')
    except OutOfBudget:
        trace.append(('thought', 'Budget exhausted before finish.'))
        return None, trace, env.actions


def evaluate():
    rows, totals = [], {'closed_book': 0, 'fixed_script': 0, 'react': 0, 'react_then_memory': 0}
    for question in QUESTIONS:
        qid, gold = question[0], question[-1]
        closed = MEMORY.get(qid, 'unknown')
        fixed, _, fixed_actions = fixed_script(question)
        answer, trace, actions = react(question)
        backed = answer if answer is not None else closed
        answers = {'closed_book': closed, 'fixed_script': fixed, 'react': answer, 'react_then_memory': backed}
        for name, value in answers.items():
            totals[name] += value == gold
        rows.append(dict(id=qid, gold=gold, answers=answers, fixed_actions=fixed_actions,
                         react_actions=actions, react_thoughts=sum(kind == 'thought' for kind, _ in trace)))
    return rows, totals


if __name__ == '__main__':
    rows, totals = evaluate()
    _, example_trace, _ = react(QUESTIONS[2])
    print(json.dumps({'synthetic': True, 'budget': BUDGET, 'questions': len(QUESTIONS), 'exact_match': totals,
                      'rows': rows, 'q3_trace': example_trace}, indent=1))
