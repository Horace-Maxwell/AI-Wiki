"""Exact VCG computations on small synthetic environments (stdlib only)."""
from itertools import product


def best_outcome(outcomes, reports, agents):
    """Welfare-maximizing outcome for `agents`; ties broken by outcome order."""
    return max(outcomes, key=lambda o: (sum(reports[i][o] for i in agents), -outcomes.index(o)))


def welfare(o, reports, agents):
    return sum(reports[i][o] for i in agents)


def vcg(outcomes, reports, h='clarke'):
    """Groves mechanism. h='clarke' gives VCG; h='zero' sets h_i = 0."""
    everyone = list(range(len(reports)))
    chosen = best_outcome(outcomes, reports, everyone)
    pay = []
    for i in everyone:
        others = [j for j in everyone if j != i]
        others_now = welfare(chosen, reports, others)
        if h == 'clarke':
            without_i = best_outcome(outcomes, reports, others)
            pay.append(welfare(without_i, reports, others) - others_now)
        else:
            pay.append(-others_now)
    return chosen, pay


def utilities(values, chosen, pay):
    return [values[i][chosen] - pay[i] for i in range(len(values))]


def best_misreport_gain(outcomes, values, i, grid):
    """Largest utility gain agent i can get from any report on the grid (others truthful)."""
    chosen, pay = vcg(outcomes, values)
    truthful = values[i][chosen] - pay[i]
    best = (0, None)
    for vec in grid:
        reports = list(values)
        reports[i] = dict(zip(outcomes, vec))
        c, p = vcg(outcomes, reports)
        gain = values[i][c] - p[i] - truthful
        if gain > best[0]:
            best = (gain, vec)
    return best


# 1) Public project: build or not, no construction cost, synthetic values.
proj = ['build', 'skip']
values = [{'build': 120, 'skip': 0}, {'build': 70, 'skip': 0}, {'build': 0, 'skip': 160}]
chosen, pay = vcg(proj, values)
print('Public project, truthful reports')
print('  outcome:', chosen, '| VCG payments:', pay, '| utilities:', utilities(values, chosen, pay),
      '| revenue:', sum(pay))
grid = [(b, s) for b in range(0, 301, 5) for s in range(0, 301, 5)]
for i in range(3):
    print(f'  agent {i + 1}: best gain from any report on a 61x61 grid =',
          best_misreport_gain(proj, values, i, grid)[0])
_, zero_pay = vcg(proj, values, h='zero')
print('  Groves with h_i = 0: payments', zero_pay, '| revenue', sum(zero_pay))

collude = [{'build': 220, 'skip': 0}, {'build': 170, 'skip': 0}, values[2]]
c2, p2 = vcg(proj, collude)
print('  agents 1 and 2 both overstate by 100: outcome', c2, '| payments', p2,
      '| true utilities', utilities(values, c2, p2))

# 2) Two items A, B; outcome = (owner of A, owner of B); 0 means unsold.
items = list(product(range(4), repeat=2))
bundle = [{'A': 10, 'B': 0, 'AB': 10}, {'A': 0, 'B': 10, 'AB': 10}, {'A': 0, 'B': 0, 'AB': 12}]


def table(bundle_values):
    out = []
    for k, v in enumerate(bundle_values, start=1):
        row = {}
        for o in items:
            got = ('A' if o[0] == k else '') + ('B' if o[1] == k else '')
            row[o] = v.get(got, 0)
        out.append(row)
    return out


vals = table(bundle)
chosen, pay = vcg(items, vals)
print('Two-item allocation, truthful reports')
print('  owners (A, B):', chosen, '| payments:', pay, '| utilities:', utilities(vals, chosen, pay),
      '| revenue:', sum(pay))
grid3 = list(product(range(0, 16), repeat=3))
for i in range(3):
    reports = []
    for vec in grid3:
        rows = table([bundle[j] if j != i else {'A': vec[0], 'B': vec[1], 'AB': vec[2]}
                      for j in range(3)])
        reports.append(tuple(rows[i][o] for o in items))
    print(f'  bidder {i + 1}: best gain over {len(grid3)} bundle reports =',
          best_misreport_gain(items, vals, i, reports)[0])
solo = table([bundle[0], {'A': 0, 'B': 0, 'AB': 0}, bundle[2]])
c3, p3 = vcg(items, solo)
print('  bidder 2 absent (values zeroed): owners', c3, '| payments', p3, '| revenue', sum(p3))
shill = table([bundle[0], {'A': 0, 'B': 10, 'AB': 10}, bundle[2]])
c4, p4 = vcg(items, shill)
print('  bidder 2 absent, bidder 1 adds a fake B-bidder: owners', c4, '| payments', p4,
      '| bidder 1 true utility', bundle[0]['A'] - p4[0] - p4[1])
