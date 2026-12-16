import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('numpy-arrays')
np = ns['np']
fit_standardizer = ns['fit_standardizer']
transform = ns['transform']

train = np.array([[2, 10, 5], [4, 14, 5], [6, 18, 5]], dtype=np.int16)
query = np.array([[8, 22, 7]])
model = fit_standardizer(train)
z_train = transform(model, train)
z_query = transform(model, query)

mu = model['mean'][0]
sc_vec = model['scale'][0]
mu0, mu1, mu2 = float(mu[0]), float(mu[1]), float(mu[2])
s0, s1, s2 = float(sc_vec[0]), float(sc_vec[1]), float(sc_vec[2])
zt_hi = float(z_train[2, 0])
zq0, zq1, zq2 = float(z_query[0, 0]), float(z_query[0, 1]), float(z_query[0, 2])
q0, q1, q2 = int(query[0, 0]), int(query[0, 1]), int(query[0, 2])

OUT = R / 'public' / 'anim' / 'numpy-arrays'
dims = {}


def scene_axis0_standardize_broadcast():
    sc = Scene(bi('Scale each column once, reuse on new rows',
                  '按列算好均值与尺度，新数据直接复用'), h=304)

    ax = Axes(sc, 'ax', x=36, y=38, w=180, h=170,
              xlim=(-0.5, 2.5), ylim=(-3, 24),
              xticks=[0, 1, 2], yticks=[0, 6, 12, 18, 24],
              xlabel=bi('feature column', '特征列'), ylabel=None, shown=False)

    sc.line('zero', ax.X(-0.42), ax.Y(0), ax.X(2.42), ax.Y(0),
            color=DIM, sw=1.2, dash='3 3', o=0)

    # Column means and scale whiskers (shape (1, 3))
    for j in range(3):
        cx = ax.X(j)
        mj = float(mu[j])
        sj = float(sc_vec[j])
        if not bool(model['constant'][0, j]):
            sc.line(f'sw-{j}', cx, ax.Y(mj - sj), cx, ax.Y(mj + sj),
                    color=PURPLE, sw=2.0, o=0)
        sc.line(f'mu-{j}', cx - 13, ax.Y(mj), cx + 13, ax.Y(mj),
                color=PURPLE, sw=2.8, o=0)

    # 3x3 training observations (slight x-offset in constant col 2 so all 3 rows are visible)
    for i in range(train.shape[0]):
        for j in range(train.shape[1]):
            dx = (i - 1) * 5.5 if j == 2 else 0.0
            sc.circle(f'tr-{i}-{j}', ax.X(j) + dx, ax.Y(float(train[i, j])),
                      3.8, fill=BLUE, o=0)

    # 1x3 new query observation
    for j in range(query.shape[1]):
        sc.circle(f'qr-{j}', ax.X(j), ax.Y(float(query[0, j])),
                  4.8, fill=TEAL, stroke=WHITE, sw=1.3, o=0)

    # Right summary card
    sc.rect('card', 226, 38, 158, 170, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('r1', 305, 64,
            bi(f'{train.shape[0]}×{train.shape[1]} training',
               f'{train.shape[0]}×{train.shape[1]} 训练表'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 305, 94,
            bi(f'mean: {mu0:.0f}, {mu1:.0f}, {mu2:.0f}',
               f'均值: {mu0:.0f}, {mu1:.0f}, {mu2:.0f}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 305, 124,
            bi(f'scale: {s0:.2f}, {s1:.2f}, {s2:.0f}',
               f'尺度: {s0:.2f}, {s1:.2f}, {s2:.0f}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 305, 154,
            bi(f'scaled: ±{zt_hi:.2f}, 0',
               f'缩放后: ±{zt_hi:.2f}, 0'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 305, 184,
            bi(f'new: {zq0:.2f}, {zq1:.2f}, {zq2:.0f}',
               f'新行: {zq0:.2f}, {zq1:.2f}, {zq2:.0f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 250 + 18 + 5,
            bi('Measure each column once; reuse on every new row',
               '每列只算一次均值与尺度，新行直接复用'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show (3, 3) training observations
    st1 = ax.show(1)
    st1.update({'zero': {'o': 1}, 'card': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        for j in range(3):
            st1[f'tr-{i}-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Start with {train.shape[0]} training rows across {train.shape[1]} feature columns. Notice the last column is always {int(train[0, 2])}.',
                 f'先看 {train.shape[0]} 行、{train.shape[1]} 列的训练数据；注意最后一列全是 {int(train[0, 2])}。'), st1)

    # Step 2: Fit (1, 3) column statistics
    st2 = {'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        for j in range(3):
            st2[f'tr-{i}-{j}'] = {'fill': BLUE}
    for j in range(3):
        st2[f'mu-{j}'] = {'o': 1, 'stroke': YELLOW}
        if f'sw-{j}' in sc.ids:
            st2[f'sw-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Find the average and spread of each column (yellow bars). An unchanging column gets scale {s2:.0f} so we never divide by zero.',
                 f'算出每列的均值和波动尺度（黄线）。恒定不变的那一列尺度设为 {s2:.0f}，避免除以零。'), st2)

    # Step 3: Center and rescale across training rows
    st3 = {'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE}, 'r4': {'o': 1, 'fill': YELLOW}}
    for j in range(3):
        st3[f'mu-{j}'] = {'stroke': PURPLE, 'o': 0.25}
        if f'sw-{j}' in sc.ids:
            st3[f'sw-{j}'] = {'stroke': PURPLE, 'o': 0.25}
    for i in range(3):
        for j in range(3):
            st3[f'tr-{i}-{j}'] = {'cy': ax.Y(float(z_train[i, j])), 'fill': YELLOW}
    sc.change(bi(f'Subtract each column average and divide by its scale. Every column is now centered at 0, reaching ±{zt_hi:.2f} in the first two.',
                 f'每列减去均值再除以尺度后，所有列都以 0 为中心，前两列落在 ±{zt_hi:.2f}。'), st3)

    # Step 4: New query row [[8, 22, 7]] arrives
    st4 = {'r4': {'fill': BLUE}}
    for i in range(3):
        for j in range(3):
            st4[f'tr-{i}-{j}'] = {'fill': BLUE}
    for j in range(3):
        st4[f'qr-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Now one new row ({q0}, {q1}, {q2}) arrives. Averaging a single row on its own would treat every column as unchanging.',
                 f'现在来了一行新数据（{q0}, {q1}, {q2}）。如果只拿这一行重算均值，每列都会被误当成常量。'), st4)

    # Step 5: Transform query row with the same fitted (1, 3) statistics
    st5 = {'r5': {'o': 1, 'fill': YELLOW}}
    for j in range(3):
        st5[f'qr-{j}'] = {'cy': ax.Y(float(z_query[0, j])), 'fill': YELLOW}
    sc.change(bi(f'Reuse the training averages and scales instead: the new row lands at ({zq0:.2f}, {zq1:.2f}, {zq2:.0f}), keeping the +{zq2:.0f} jump in the last column.',
                 f'改用刚才算好的训练均值与尺度：新行落在（{zq0:.2f}, {zq1:.2f}, {zq2:.0f}），保留了末列高出均值的 {zq2:.0f}。'), st5)

    # Step 6: Takeaway
    st6 = {'r5': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for j in range(3):
        st6[f'qr-{j}'] = {'fill': TEAL}
    sc.change(bi('Keep one row of column averages and scales from training, so every new row is measured with the exact same yardstick.',
                 '把训练算出的每列均值和尺度留成一行，以后每来一行新数据，都用同一把尺子去量。'), st6)

    return sc


dims['axis0-standardize-broadcast'] = scene_axis0_standardize_broadcast().write(OUT, 'axis0-standardize-broadcast')
print(json.dumps(dims))
