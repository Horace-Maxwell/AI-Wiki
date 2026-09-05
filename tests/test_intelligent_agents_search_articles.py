"""Costed-agent checks from closed-form policies and independent action replay."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import contextlib
import io
import re
import unittest


def example():
    from test_sample_articles import example as published
    return published('intelligent-agents')


class IntelligentAgentsChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = example()

    def test_nominal_memory_and_blind_against_closed_form_work(self):
        run = self.ns['run']
        for dirt, start, price in product(product((False, True), repeat=2),
                                          (0, 1), (F(1, 4), F(1), F(2))):
            result = run('memory', dirt, start=start, sensor_cost=price)
            self.assertEqual(result['status'], 'stopped')
            self.assertEqual(result['dirt'], (False, False))
            self.assertEqual(result['spent'], 2*price+1+2*sum(dirt))
            self.assertEqual(result['senses'], 2)
            self.assertEqual(result['actions'].count('clean'), sum(dirt))
            self.assertEqual(result['actions'].count('move'), 1)
            self.assertEqual(result['score'], 20-result['spent'])
            blind = run('blind', dirt, start=start, sensor_cost=price)
            self.assertEqual((blind['status'], blind['dirt'], blind['spent'], blind['senses']),
                             ('stopped', (False, False), 5, 0))
            self.assertEqual(blind['actions'], ('clean', 'move', 'clean'))

    def test_same_current_percept_requires_different_memory_actions(self):
        make = self.ns['make_agent']
        just_started = make('memory')
        self.assertEqual(just_started((0, None)), 'sense')
        self.assertEqual(just_started((0, False)), 'move')
        other_room_done = make('memory')
        for percept, action in [((1, None), 'sense'), ((1, True), 'clean'),
                                ((1, None), 'move'), ((0, None), 'sense')]:
            self.assertEqual(other_room_done(percept), action)
        self.assertEqual(other_room_done((0, False)), 'stop')
        self.assertEqual(make('reflex')((0, False)), 'move')
        # Fresh policies do not inherit the preceding run's world memory.
        self.assertEqual(make('memory')((0, None)), 'sense')

    def test_all_two_read_fault_masks_against_observation_formula(self):
        run = self.ns['run']
        for initial, start, flips in product(product((False, True), repeat=2),
                                             (0, 1), product((False, True), repeat=2)):
            result = run('memory', initial, start=start, faults=flips)
            room_flip = {start: flips[0], 1-start: flips[1]}
            reports = [initial[i] != room_flip[i] for i in (0, 1)]
            expected_dirt = tuple(initial[i] and room_flip[i] for i in (0, 1))
            expected_cost = F(3, 2)+2*sum(reports)
            self.assertEqual(result['status'], 'stopped')
            self.assertEqual(result['dirt'], expected_dirt)
            self.assertEqual(result['spent'], expected_cost)
            self.assertEqual(result['score'], 10*(2-sum(expected_dirt))-expected_cost)
            self.assertEqual(result['senses'], 2)
        missed = run('memory', (True, True), faults=(True, False))
        self.assertEqual((missed['status'], missed['dirt'], missed['score']),
                         ('stopped', (True, False), F(13, 2)))
        for flips in product((False, True), repeat=2):
            self.assertEqual(run('blind', (True, True), faults=flips)['score'], 15)

    def test_independent_replay_of_every_executed_action_and_percept(self):
        run = self.ns['run']
        for mode, initial, start, limit, budget in product(
                ('reflex', 'memory', 'blind', 'repeat'),
                product((False, True), repeat=2), (0, 1), (0, 1, 5, 12), (0, 1, 4, 12)):
            price, flips = F(1, 4), (True, False, True)
            result = run(mode, initial, start=start, max_decisions=limit,
                         budget=budget, sensor_cost=price, faults=flips)
            clean_rooms = {i for i in (0, 1) if not initial[i]}
            location, observation, sense_index, paid = start, None, 0, F(0)
            executed = []
            expected_status = 'limit'
            for room, reading, action in result['trace']:
                self.assertEqual((room, reading), (location, observation))
                if action == 'stop':
                    expected_status = 'stopped'
                    break
                charge = {'sense': price, 'move': F(1), 'clean': F(2)}[action]
                if charge > budget-paid:
                    expected_status = 'budget'
                    break
                paid += charge
                executed.append(action)
                observation = None
                if action == 'move':
                    location = {0: 1, 1: 0}[location]
                elif action == 'clean':
                    clean_rooms.add(location)
                else:
                    observation = location not in clean_rooms
                    if sense_index < len(flips) and flips[sense_index]:
                        observation = not observation
                    sense_index += 1
            self.assertEqual(tuple(executed), result['actions'])
            self.assertEqual(tuple(i not in clean_rooms for i in (0, 1)), result['dirt'])
            self.assertEqual((paid, sense_index, expected_status),
                             (result['spent'], result['senses'], result['status']))
            self.assertEqual(result['score'], 10*len(clean_rooms)-paid)
            self.assertLessEqual(len(result['trace']), limit)
            self.assertLessEqual(paid, budget)

    def test_exact_eight_scenario_means_and_cost_threshold(self):
        mean = self.ns['mean_score']
        for price, expected in [(F(1, 4), (F(23, 2), F(33, 2), F(15))),
                                (F(2), (F(33, 4), F(13), F(15)))]:
            self.assertEqual(tuple(mean(mode, price) for mode in ('reflex', 'memory', 'blind')),
                             expected)
            for mode, dirt, start in product(('reflex', 'memory', 'blind'),
                                               product((False, True), repeat=2), (0, 1)):
                result = self.ns['run'](mode, dirt, start=start, sensor_cost=price)
                self.assertEqual(result['dirt'], (False, False))
        self.assertEqual(mean('memory', F(1)), mean('blind', F(1)))
        self.assertGreater(mean('memory', F(1, 4)), mean('blind', F(1, 4)))
        self.assertLess(mean('memory', F(2)), mean('blind', F(2)))

    def test_budget_denial_decision_limit_and_stop_are_distinct(self):
        run = self.ns['run']
        denied = run('memory', (True, True), budget=4)
        self.assertEqual((denied['status'], denied['dirt'], denied['spent']),
                         ('budget', (False, True), F(7, 2)))
        self.assertEqual(denied['trace'][-1][2], 'clean')
        self.assertEqual(denied['actions'], ('sense', 'clean', 'move', 'sense'))
        complete_but_limited = run('memory', (True, True), max_decisions=5)
        self.assertEqual((complete_but_limited['status'], complete_but_limited['dirt']),
                         ('limit', (False, False)))
        explicit_stop = run('memory', (True, True), max_decisions=6)
        self.assertEqual(explicit_stop['status'], 'stopped')
        self.assertEqual(explicit_stop['spent'], complete_but_limited['spent'])
        # Stopping is free even when no paid action can be afforded.
        self.assertEqual(run('memory', (True, True), sensor_cost=F(1, 2), budget=6)['status'], 'stopped')
        no_decisions = run('memory', (True, False), max_decisions=0)
        self.assertEqual((no_decisions['status'], no_decisions['actions'], no_decisions['spent']),
                         ('limit', (), 0))

    def test_clean_command_proxy_and_state_preservation(self):
        run = self.ns['run']
        repeat, blind = [run(mode, (True, True)) for mode in ('repeat', 'blind')]
        self.assertEqual((repeat['actions'].count('clean'), repeat['score']), (6, -2))
        self.assertEqual(sum(action == 'clean' for _, _, action in repeat['trace']), 7)
        self.assertEqual(repeat['status'], 'budget')
        self.assertEqual((blind['actions'].count('clean'), blind['score']), (2, 15))
        initial = [True, False]
        first = run('memory', initial)
        self.assertEqual(initial, [True, False])
        self.assertEqual(first, run('memory', initial))

    def test_input_contract(self):
        run = self.ns['run']
        for initial in [(), (True,), (True, False, True), (1, 0), ('dirty', False)]:
            with self.assertRaises(ValueError):
                run('memory', initial)
        for params in [dict(start=True), dict(start=2), dict(sensor_cost=0),
                       dict(sensor_cost=True), dict(sensor_cost=.25), dict(budget=-1),
                       dict(budget=True), dict(max_decisions=True), dict(max_decisions=-1),
                       dict(faults=(1,)), dict(faults=('flip',))]:
            with self.assertRaises(ValueError):
                run('memory', (True, False), **params)
        with self.assertRaises(ValueError):
            run('unknown', (True, False))

    def test_bilingual_code_equations_and_anchors(self):
        root = Path(__file__).resolve().parents[1]
        paths = [root/f'src/content/articles/{locale}/intelligent-agents.mdx' for locale in ('en','zh')]
        texts = [p.read_text() for p in paths]
        for pattern in (r'```python\n([\s\S]*?)```', r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(re.findall(pattern, texts[0]), re.findall(pattern, texts[1]))
        for text in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"', text),
                             ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])


if __name__ == '__main__':
    unittest.main()
