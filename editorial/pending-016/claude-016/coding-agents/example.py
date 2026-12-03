"""Original synthetic coding-agent pipeline. No model is called: the 'sampled' patches are a fixed,
hand-written list, and the repository is three tiny in-memory Python files."""
import ast
import json
import re
from collections import Counter

REPO = {
    'shop/pricing.py': (
        'def apply_discount(total, percent):\n'
        '    return total - total * percent / 100\n'
        '\n'
        'def add_tax(total, rate):\n'
        '    return round(total * (1 + rate), 2)\n'),
    'shop/cart.py': (
        'def cart_total(prices):\n'
        '    return sum(prices)\n'
        '\n'
        'def checkout(prices, percent, rate):\n'
        '    return add_tax(apply_discount(cart_total(prices), percent), rate)\n'),
    'shop/report.py': (
        'def format_money(value):\n'
        '    return f"{value:.2f}"\n'),
}
ISSUE = ('apply_discount gives a negative total when the discount percent is above 100. '
         'A percent outside 0 to 100 should be clamped, so 150 percent gives a total of 0.')

BAD = '    return total - total * percent / 100\n'
CANDIDATES = {
    'c1': (BAD, '    return max(0.0, total - total * percent / 100)\n'),
    'c2': (BAD, '    percent = min(max(percent, 0), 100)\n    return total - total * percent / 100\n'),
    'c3': (BAD, '    percent = min(max(percent,0),100)  # clamp\n\n    return total - total*percent/100\n'),
    'c4': (BAD, '    p = max(0, min(100, percent))\n    return total - total * p / 100\n'),
    'c5': (BAD, '    return max(0.0, total - total * percent / 100\n'),
    'c6': (BAD, '    if percent == 150:\n        return 0.0\n    return total - total * percent / 100\n'),
    'c7': (BAD, '    return 0.0 if percent > 0 else total\n'),
    'c8': (BAD, '    """Clamp percent."""\n    percent = min(max(percent, 0), 100)\n'
                '    return total - total * percent / 100\n'),
    'c9': ('    return total - total * pct / 100\n', '    return max(0.0, total - total * pct / 100)\n'),
}


def localize(repo, issue):
    """Rank files, then functions, by how many issue words match identifiers (a stand-in for LLM/IR localization)."""
    words = set(re.findall(r'[a-z_]+', issue.lower()))
    ranking = []
    for path, src in repo.items():
        names = {n.name for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef)}
        idents = {t for name in names for t in name.split('_')} | names
        ranking.append((-len(words & idents), path, sorted(names & words)))
    return [(path, -score, hits) for score, path, hits in sorted(ranking)]


def apply_search_replace(src, search, replace):
    if src.count(search) != 1:
        return None
    return src.replace(search, replace)


def load(repo):
    namespace = {}
    for path in ('shop/report.py', 'shop/pricing.py', 'shop/cart.py'):
        exec(compile(repo[path], path, 'exec'), namespace)
    return namespace


REGRESSION = {
    'discount_25': lambda ns: ns['apply_discount'](80, 25) == 60.0,
    'checkout': lambda ns: ns['checkout']([30, 20], 10, 0.1) == 49.5,
    'tax': lambda ns: ns['add_tax'](10, 0.05) == 10.5,
}
REPRODUCTION = lambda ns: ns['apply_discount'](100, 150) == 0.0
HIDDEN = {
    'over_100': lambda ns: ns['apply_discount'](100, 150) == 0.0,
    'negative': lambda ns: ns['apply_discount'](50, -10) == 50.0,
    'normal': lambda ns: ns['apply_discount'](80, 25) == 60.0,
    'checkout_over': lambda ns: ns['checkout']([40, 60], 120, 0.1) == 0.0,
}


def run(tests, ns):
    return {name: bool(test(ns)) for name, test in tests.items()}


def normalize(src):
    tree = ast.parse(src)
    for node in ast.walk(tree):
        body = getattr(node, 'body', None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) \
                and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
            node.body = body[1:] or [ast.Pass()]
    return ast.unparse(tree)


if __name__ == '__main__':
    target = 'shop/pricing.py'
    original = load(REPO)
    rows, survivors = {}, []
    for cid, (search, replace) in CANDIDATES.items():
        new_src = apply_search_replace(REPO[target], search, replace)
        if new_src is None:
            rows[cid] = dict(stage='search block not found')
            continue
        try:
            compile(new_src, target, 'exec')
        except SyntaxError:
            rows[cid] = dict(stage='rejected by syntax check')
            continue
        ns = load({**REPO, target: new_src})
        reg = run(REGRESSION, ns)
        rows[cid] = dict(stage='ran', regression_failures=sum(not v for v in reg.values()),
                         reproduction_passes=bool(REPRODUCTION(ns)),
                         hidden_passed=sum(run(HIDDEN, ns).values()), hidden_total=len(HIDDEN))
        rows[cid]['_src'] = new_src
    ran = [c for c in rows if rows[c]['stage'] == 'ran']
    fewest = min(rows[c]['regression_failures'] for c in ran)
    plausible = [c for c in ran if rows[c]['regression_failures'] == fewest and rows[c]['reproduction_passes']]
    groups = Counter(normalize(rows[c]['_src']) for c in plausible)
    group_members = [[c for c in plausible if normalize(rows[c]['_src']) == key] for key, _ in groups.most_common()]
    chosen = group_members[0][0]
    for r in rows.values():
        r.pop('_src', None)
    print(json.dumps(dict(
        localization=localize(REPO, ISSUE),
        original_repo=dict(reproduction_passes=bool(REPRODUCTION(original)),
                           regression=run(REGRESSION, original), hidden=run(HIDDEN, original)),
        candidates=rows,
        plausible=plausible,
        vote_groups=[[members, len(members)] for members in group_members],
        majority_choice=dict(patch=chosen, resolved=rows[chosen]['hidden_passed'] == len(HIDDEN)),
        first_plausible=dict(patch=plausible[0], resolved=rows[plausible[0]]['hidden_passed'] == len(HIDDEN)),
    ), indent=1))
