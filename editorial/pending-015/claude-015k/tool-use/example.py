"""Original Toolformer-style filtering arithmetic with a hand-specified toy model; no LM is trained."""
import json
import math

COPY = 0.7
WEIGHTS = [1.0, 0.5, 0.25]
# Each synthetic case: candidate call, its returned text, continuation tokens after the call position,
# and the toy model's no-tool probability for each continuation token.
CASES = [
    dict(name='calculator-sum', api='Calculator', arg='17 + 25', result='42',
         tokens=['42', 'points'], base=[0.01, 0.5]),
    dict(name='qa-new-fact', api='QA', arg='Which country has Elsk as capital ?', result='Varnia',
         tokens=['Varnia', '.'], base=[0.002, 0.9]),
    dict(name='input-leaks-answer', api='QA', arg='Did Ivo Prand design it ?', result='Yes',
         tokens=['Ivo', 'Prand', '.'], base=[0.01, 0.05, 0.9]),
    dict(name='wrong-tool-result', api='QA', arg='When did Tarn Mill close ?', result='1968',
         tokens=['1970', '.'], base=[0.002, 0.9]),
    dict(name='tool-agrees-with-stale-text', api='QA', arg='When did Brask Station open ?', result='1960',
         tokens=['1960', '.'], base=[0.002, 0.9]),
    dict(name='already-predictable', api='QA', arg='At what Celsius temperature does water boil ?',
         result='100', tokens=['100', 'degrees'], base=[0.6, 0.8]),
]
THRESHOLDS = [0.25, 0.5, 1.0, 2.0]


def prefix(case, with_result):
    tokens = [case['api'], '('] + case['arg'].split() + [')']
    return tokens + ['->'] + case['result'].split() if with_result else tokens


def prob(token, base, context):
    """Copy mass is split over distinct context tokens; the rest follows the no-tool model."""
    if not context:
        return base
    distinct = set(context)
    return COPY * (token in distinct) / len(distinct) + (1 - COPY) * base


def loss(case, context):
    return -sum(w * math.log(prob(x, b, context))
                for w, x, b in zip(WEIGHTS, case['tokens'], case['base']))


def score(case):
    plain = loss(case, [])
    call_only = loss(case, prefix(case, False))
    with_result = loss(case, prefix(case, True))
    minus = min(plain, call_only)
    return dict(name=case['name'], L_none=round(plain, 4), L_call_only=round(call_only, 4),
                L_plus=round(with_result, 4), L_minus=round(minus, 4),
                reduction=round(minus - with_result, 4),
                kept={str(t): minus - with_result >= t for t in THRESHOLDS})


def augmented_text(case):
    """Text used for finetuning keeps the original tokens and inserts the call at position i."""
    return ' '.join(['...', '[' + case['api'] + '(' + case['arg'] + ')', '->', case['result'] + ']']
                    + case['tokens'])


if __name__ == '__main__':
    rows = [score(case) for case in CASES]
    kept = {str(t): [r['name'] for r in rows if r['kept'][str(t)]] for t in THRESHOLDS}
    print(json.dumps({'synthetic': True, 'copy_mass': COPY, 'weights': WEIGHTS, 'rows': rows,
                      'kept_by_threshold': kept,
                      'example_augmented_text': augmented_text(CASES[0])}, indent=1))
