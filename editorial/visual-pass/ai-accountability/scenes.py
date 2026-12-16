import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ai-accountability')
STAGES = ns['STAGES']
investigate = ns['investigate']
n_wrong = len(ns['wrong'])

f_all, r_all, o_all = investigate(STAGES)
f_nov, r_nov, o_nov = investigate(["developer", "deployer", "operator"])
f_op, r_op, o_op = investigate(["operator"])

p_nov = 100.0 * o_nov / n_wrong
p_op = 100.0 * o_op / n_wrong

OUT = R / 'public' / 'anim' / 'ai-accountability'
dims = {}


def scene_missing_logs_hide_causes():
    sc = Scene(bi('How missing logs hide who caused an error',
                  '缺失日志如何掩盖错误责任方'), h=238)

    # Top row: 4 pipeline stage boxes (vendor -> developer -> deployer -> operator)
    # 4 boxes of width 80, gaps of 14: 18 + 80=98, 112..192, 206..286, 300..380
    xs = [16, 110, 204, 298]
    bw_box, bh_box, y_box = 84, 34, 26
    names = [
        ('ven', bi('✓ vendor', '✓ 供应商')),
        ('dev', bi('✓ developer', '✓ 开发者')),
        ('dep', bi('✓ deployer', '✓ 部署者')),
        ('opr', bi('✓ operator', '✓ 操作员')),
    ]
    for i, ((sid, lab), bx) in enumerate(zip(names, xs)):
        sc.rect(f'bx-{sid}', bx, y_box, bw_box, bh_box, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
        sc.text(f'tx-{sid}', bx + bw_box / 2, y_box + bh_box / 2 + 5, lab, size=13, color=WHITE, weight=700, o=0)
        if i < 3:
            sc.arrow(f'ar-{i}', bx + bw_box + 2, y_box + bh_box / 2, xs[i + 1] - 2, y_box + bh_box / 2,
                     color=GREY, sw=1.5, o=0)

    # Middle: stacked horizontal bar of all 236 wrongful denials
    x0, tw, y_bar, bh_bar = 20, 360, 112, 28

    def w_cnt(cnt):
        return (cnt / float(n_wrong)) * tw

    sc.text('hdr-bar', x0, 96,
            bi(f'{n_wrong} wrongful loan denials', f'{n_wrong} 起错误拒贷的归因结果'),
            size=13, color=WHITE, anchor='start', weight=700, o=0)
    sc.rect('trk-bar', x0, y_bar, tw, bh_bar, fill='#172136', stroke=DIM, sw=1.2, rx=5, o=0)

    # Three contiguous segments: traced fault (BLUE), confirmed fault-free (TEAL), unsolved/open (RED)
    sc.rect('seg-f', x0, y_bar, w_cnt(f_all), bh_bar, fill=BLUE, rx=3, o=0)
    sc.rect('seg-r', x0 + w_cnt(f_all), y_bar, w_cnt(r_all), bh_bar, fill=TEAL, rx=3, o=0)
    sc.rect('seg-o', x0 + tw, y_bar, 0.0, bh_bar, fill=RED, rx=3, o=0)

    # Ghost divider marking the all-4-logs split (189 | 47)
    sc.line('mk-all', x0 + w_cnt(f_all), y_bar - 4, x0 + w_cnt(f_all), y_bar + bh_bar + 4,
            color=GREY, sw=1.5, dash='3 2', o=0)

    # Readout labels below the bar
    sc.text('lbl-f', 20, 168,
            bi(f'✓ traced fault: {f_all}', f'✓ 查明过错：{f_all}'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-r', 20, 194,
            bi(f'✓ fault-free: {r_all}', f'✓ 确认无过错：{r_all}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-o', 202, 168,
            bi(f'unsolved: {o_all} (0.0%)', f'未定悬案：{o_all}（0.0%）'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    # Step 1: Four contributors in the pipeline produce 236 wrongful denials
    s1 = {'hdr-bar': {'o': 1}, 'trk-bar': {'o': 1}}
    for sid, _ in names:
        s1[f'bx-{sid}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'tx-{sid}'] = {'o': 1, 'fill': YELLOW}
    for i in range(3):
        s1[f'ar-{i}'] = {'o': 1}
    sc.change(bi(f'Synthetic example: {n_wrong} eligible applicants are wrongly denied a loan after passing through four parties, each of which can keep a log.',
                 f'合成例子：申请经过四方处理，每方都可以留记录（日志），最后有 {n_wrong} 位合格申请人被错误拒贷。'), s1)

    # Step 2: All four logs kept -> 189 traced, 47 confirmed fault-free, 0 unsolved
    s2 = {
        'seg-f': {'o': 1, 'fill': YELLOW},
        'seg-r': {'o': 1, 'fill': TEAL},
        'seg-o': {'o': 1},
        'lbl-f': {'o': 1, 'fill': YELLOW},
        'lbl-r': {'o': 1, 'fill': YELLOW},
        'lbl-o': {'o': 1},
    }
    for sid, _ in names:
        s2[f'bx-{sid}'] = {'stroke': BLUE}
        s2[f'tx-{sid}'] = {'fill': WHITE}
    sc.change(bi(f'With all four logs, {f_all} denials trace to a fault and {r_all} are confirmed to have no fault anywhere. None is left open.',
                 f'四方日志齐全时，{f_all} 起能查到出错的环节，{r_all} 起确认各环节都没出错。没有悬而未决的。'), s2)

    # Step 3: Drop just the vendor's log -> fault-free vanishes to 0, 90 (38.1%) become unsolved
    sc.change(bi(f'Lose just the vendor\'s log: a fault might hide there, so no case is confirmed fault-free and {o_nov} ({p_nov:.1f}%) stay unsolved.',
                 f'只缺供应商的日志，错误可能藏在那里，没有案例能确认无过错，{o_nov} 起（{p_nov:.1f}%）悬而未决。'), {
        'bx-ven': {'stroke': YELLOW, 'fill': '#121929'},
        'tx-ven': {'fill': YELLOW, 'text': bi('✗ vendor', '✗ 供应商')},
        'mk-all': {'o': 1},
        'seg-f': {'width': w_cnt(f_nov), 'fill': BLUE},
        'seg-r': {'x': x0 + w_cnt(f_nov), 'width': 0.0},
        'seg-o': {'x': x0 + w_cnt(f_nov), 'width': w_cnt(o_nov), 'fill': YELLOW},
        'lbl-f': {'fill': BLUE, 'text': bi(f'✓ traced fault: {f_nov}', f'✓ 查明过错：{f_nov}')},
        'lbl-r': {'fill': GREY, 'text': bi(f'fault-free: {r_nov}', f'确认无过错：{r_nov}')},
        'lbl-o': {'fill': YELLOW,
                  'text': bi(f'✗ unsolved: {o_nov} ({p_nov:.1f}%)', f'✗ 未定悬案：{o_nov}（{p_nov:.1f}%）')},
    })

    # Step 4: Only the human operator is logged -> 162 (68.6%) unsolved
    sc.change(bi(f'If only the human operator is logged, {o_op} denials ({p_op:.1f}%) stay unsolved. Blame could then fall on the one visible party.',
                 f'只有人工操作员留了日志时，{o_op} 起（{p_op:.1f}%）悬而未决。责任可能就推给唯一看得见的一方。'), {
        'bx-ven': {'stroke': DIM}, 'tx-ven': {'fill': GREY},
        'bx-dev': {'stroke': YELLOW, 'fill': '#121929'},
        'tx-dev': {'fill': YELLOW, 'text': bi('✗ developer', '✗ 开发者')},
        'bx-dep': {'stroke': YELLOW, 'fill': '#121929'},
        'tx-dep': {'fill': YELLOW, 'text': bi('✗ deployer', '✗ 部署者')},
        'seg-f': {'width': w_cnt(f_op)},
        'seg-r': {'x': x0 + w_cnt(f_op), 'width': 0.0},
        'seg-o': {'x': x0 + w_cnt(f_op), 'width': w_cnt(o_op), 'fill': YELLOW},
        'lbl-f': {'text': bi(f'✓ traced fault: {f_op}', f'✓ 查明过错：{f_op}')},
        'lbl-o': {'fill': YELLOW,
                  'text': bi(f'✗ unsolved: {o_op} ({p_op:.1f}%)', f'✗ 未定悬案：{o_op}（{p_op:.1f}%）')},
    })

    # Step 5: Takeaway frame
    sc.change(bi('In this small example, logs from every party are needed to trace faults; missing logs hide them and leave room to shift blame.',
                 '在这个小例子里，要查出错的环节，每一方都得有日志；日志缺失会掩盖问题，也给推卸责任留下空间。'), {
        'bx-dev': {'stroke': DIM}, 'tx-dev': {'fill': GREY},
        'bx-dep': {'stroke': DIM}, 'tx-dep': {'fill': GREY},
        'seg-o': {'fill': RED},
        'lbl-o': {'fill': RED},
    })

    return sc


dims['missing-logs-hide-causes'] = scene_missing_logs_hide_causes().write(OUT, 'missing-logs-hide-causes')
print(json.dumps(dims))
