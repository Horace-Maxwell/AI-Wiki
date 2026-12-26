"""Compare a 4-arm rerun with the saved grid experiment. Uses the standard library."""
import json
import math
import sys
from pathlib import Path


def load(path):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if [data[k] for k in ['runs', 'steps', 'block', 'discount']] != [10000, 10000, 100, .95]:
        raise ValueError('Use --full / 请用 --full')
    arms = {(a['power'], a['method']): a for a in data['arms']}
    if len(data['arms']) != 4 or set(arms) != {(p, m) for p in [1., .8] for m in ['q', 'double']}:
        raise ValueError('Expected four methods / 需要四种设置')
    for a in arms.values():
        if len(a['rows']) != 100:
            raise ValueError('Expected 100 intervals / 每组需要一百个区间')
        for i, row in enumerate(a['rows'], 1):
            if (len(row) != 5 or not all(math.isfinite(x) for x in row)
                    or row[0] != i*100 or not -12 <= row[1] <= 10 or min(row[2], row[4]) < 0):
                raise ValueError('Malformed result / 结果格式有误')
    return arms


def main():
    if len(sys.argv) != 2:
        sys.exit('python3 compare_double_q.py rerun.json')
    ref = load(Path(__file__).with_name('double-q-results.json'))
    data = load(sys.argv[1])
    ok = True
    for k, a in data.items():
        delta = [max(abs(v[i]-w[i]) for v, w in zip(a['rows'], ref[k]['rows'])) for i in range(1, 5)]
        same_seed = a['seed'] == ref[k]['seed']
        print(k, 'max differences / 最大差值 [reward, SE, Q, SE]', delta)
        if same_seed and max(delta) > 2e-7:
            print('Same seed, drift detected. Check the runtime. / 同种子结果变化，请核对运行环境。')
            ok = False
    for power in [1., .8]:
        q = data[power, 'q']['rows'][-1]
        d = data[power, 'double']['rows'][-1]
        gap = d[1]-q[1]
        print(power, 'Double Q − Q (reward / 奖励)', gap, 'SE', math.hypot(q[2], d[2]))
        print('Start estimates minus optimum / 起点估值减最优值', q[3]-.36265625, d[3]-.36265625)
        if gap <= 0 or d[3] >= .36265625:
            print('Different final pattern / 末段趋势不同')
    if not ok:
        sys.exit(1)


if __name__ == '__main__':
    main()
