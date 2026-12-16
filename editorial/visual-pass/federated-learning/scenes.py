import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('federated-learning')
np_mod = ns['np']
fedavg = ns['fedavg']
iid = ns['iid']
noniid = ns['noniid']
CLIENTS = ns['CLIENTS']
w_star = ns['w_star']

ks = [1, 5, 50]
rounds_noniid = [fedavg(noniid, k, CLIENTS, 600, 1)[1] for k in ks]
drift_iid = [round(float(np_mod.linalg.norm(fedavg(iid, k, CLIENTS, 4000 // k, 1)[0] - w_star)), 3) for k in ks]
drift_noniid = [round(float(np_mod.linalg.norm(fedavg(noniid, k, CLIENTS, 4000 // k, 1)[0] - w_star)), 3) for k in ks]

OUT = R / 'public' / 'anim' / 'federated-learning'
dims = {}


def scene_rounds_vs_client_drift():
    sc = Scene(bi('Fewer rounds, but uneven data pulls off',
                  '轮次变少，但数据不均会拉偏模型'), h=256)

    yb = 206
    r_scale = 132.0 / rounds_noniid[0]
    d_scale = 132.0 / drift_noniid[-1]

    sc.text('hdr-l', 100, 28, bi('Rounds to target', '达标所需轮次'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('hdr-r', 300, 28, bi('Drift from best w*', '偏离最优模型的距离'),
            size=13, fill=RED, weight=700, o=0)
    sc.line('base-l', 20, yb, 184, yb, stroke=GREY, width=1.4, o=0)
    sc.line('base-r', 216, yb, 380, yb, stroke=GREY, width=1.4, o=0)

    l_cxs = [48, 102, 156]
    r_cxs = [244, 298, 352]
    bw = 26

    for i, (lcx, rcx, k, r, dn) in enumerate(zip(l_cxs, r_cxs, ks, rounds_noniid, drift_noniid)):
        sc.rect(f'rbar-{i}', lcx - bw / 2, yb, bw, 0, fill=BLUE, rx=3, o=0)
        sc.text(f'rval-{i}', lcx, yb - r * r_scale - 9, f'{r}',
                size=13, fill=BLUE, weight=700, o=0)
        sc.text(f'rlbl-{i}', lcx, yb + 22, bi(f'{k} step' if k == 1 else f'{k} steps', f'{k} 步'),
                size=13, fill=GREY, o=0)

        sc.rect(f'dbar-{i}', rcx - bw / 2, yb, bw, 0, fill=RED, rx=3, o=0)
        sc.text(f'dval-{i}', rcx, yb - dn * d_scale - 9, f'{dn:.3f}',
                size=13, fill=RED, weight=700, o=0)
        sc.text(f'dlbl-{i}', rcx, yb + 22, bi(f'{k} step' if k == 1 else f'{k} steps', f'{k} 步'),
                size=13, fill=GREY, o=0)

    # IID reference marker at K=50 on right panel
    y_iid50 = yb - drift_iid[2] * d_scale
    sc.line('iid-line', 324, y_iid50, 380, y_iid50, stroke=TEAL, width=1.6, dash='4 3', o=0)
    sc.text('iid-lbl', 298, y_iid50 - 9,
            bi(f'Shuffled: {drift_iid[2]:.3f}', f'均匀数据：{drift_iid[2]:.3f}'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: 1 local step (FedSGD) -> 181 rounds, 0.000 drift
    hr0 = rounds_noniid[0] * r_scale
    sc.change(bi(f'Synthetic example with uneven data. One local step per round takes {rounds_noniid[0]} rounds of sharing; the model ends {drift_noniid[0]:.3f} from the best one.',
                 f'合成数据的例子，各客户端数据不均。每轮只走 1 个本地步，要 {rounds_noniid[0]} 轮通信；最终模型离最优模型 {drift_noniid[0]:.3f}。'), {
        'hdr-l': {'o': 1}, 'hdr-r': {'o': 1},
        'base-l': {'o': 1}, 'base-r': {'o': 1},
        'rbar-0': {'o': 1, 'y': yb - hr0, 'height': hr0, 'fill': YELLOW},
        'rval-0': {'o': 1, 'fill': YELLOW}, 'rlbl-0': {'o': 1},
        'dbar-0': {'o': 1, 'y': yb - 2, 'height': 2, 'fill': YELLOW},
        'dval-0': {'o': 1, 'fill': YELLOW}, 'dlbl-0': {'o': 1},
    })

    # Step 2: 5 local steps -> rounds plunge to 37/38, uneven drift begins (0.017)
    hr1 = rounds_noniid[1] * r_scale
    hd1 = max(3.0, drift_noniid[1] * d_scale)
    sc.change(bi(f'With 5 local steps per round, only {rounds_noniid[1]} rounds are needed. But each client’s own data pulls the model {drift_noniid[1]:.3f} off the best one.',
                 f'每轮走 5 个本地步，只要 {rounds_noniid[1]} 轮。但各客户端自己的数据把模型从最优处拉偏了 {drift_noniid[1]:.3f}。'), {
        'rbar-0': {'fill': BLUE}, 'rval-0': {'fill': BLUE},
        'dbar-0': {'fill': TEAL}, 'dval-0': {'fill': TEAL},
        'rbar-1': {'o': 1, 'y': yb - hr1, 'height': hr1, 'fill': YELLOW},
        'rval-1': {'o': 1, 'fill': YELLOW}, 'rlbl-1': {'o': 1},
        'dbar-1': {'o': 1, 'y': yb - hd1, 'height': hd1, 'fill': YELLOW},
        'dval-1': {'o': 1, 'fill': YELLOW}, 'dlbl-1': {'o': 1},
    })

    # Step 3: 50 local steps -> rounds drop to 6, uneven drift climbs to 0.101
    hr2 = max(4.0, rounds_noniid[2] * r_scale)
    hd2 = drift_noniid[2] * d_scale
    sc.change(bi(f'At 50 local steps, {rounds_noniid[2]} rounds are enough, but the pull grows: the model ends {drift_noniid[2]:.3f} off. This is client drift.',
                 f'走 50 个本地步，{rounds_noniid[2]} 轮就够了，但被拉偏得更多：离最优模型 {drift_noniid[2]:.3f}。这就是客户端漂移。'), {
        'rbar-1': {'fill': BLUE}, 'rval-1': {'fill': BLUE},
        'dbar-1': {'fill': RED}, 'dval-1': {'fill': RED},
        'rbar-2': {'o': 1, 'y': yb - hr2, 'height': hr2, 'fill': YELLOW},
        'rval-2': {'o': 1, 'fill': YELLOW}, 'rlbl-2': {'o': 1},
        'dbar-2': {'o': 1, 'y': yb - hd2, 'height': hd2, 'fill': YELLOW},
        'dval-2': {'o': 1, 'fill': YELLOW}, 'dlbl-2': {'o': 1},
    })

    # Step 4: Compare shuffled IID drift at 50 steps (0.027 vs 0.101)
    sc.change(bi(f'With evenly shuffled data, 50 local steps end only {drift_iid[2]:.3f} away, nearly four times closer than with uneven data ({drift_noniid[2]:.3f}).',
                 f'如果数据均匀打乱，走 50 步只偏离 {drift_iid[2]:.3f}，比数据不均时（{drift_noniid[2]:.3f}）近了将近四倍。'), {
        'rbar-2': {'fill': BLUE}, 'rval-2': {'fill': BLUE},
        'dbar-2': {'fill': RED}, 'dval-2': {'fill': RED},
        'iid-line': {'o': 1, 'stroke': YELLOW},
        'iid-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small run, more local steps meant fewer rounds of sharing, but more drift when clients’ data differ.',
                 '在这个小例子里，本地步越多，通信轮次越少；但客户端数据不一样时，漂移也越大。'), {
        'iid-line': {'stroke': TEAL},
        'iid-lbl': {'fill': TEAL},
    })

    return sc


dims['rounds-vs-client-drift'] = scene_rounds_vs_client_drift().write(OUT, 'rounds-vs-client-drift')
print(json.dumps(dims))
