import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
import numpy as np

OUT = R / 'public' / 'anim' / 'visual-data-augmentation'
ns = article_ns('visual-data-augmentation')
res = ns['demo']()['results']
pct = lambda m, k: f'{100 * res[m][k]["accuracy"]:.0f}'
assert pct('none', 'shifted') == '54' and pct('shift', 'shifted') == '100'
assert pct('wrong90', 'rotated_with_correct_labels') == '0' and pct('right90', 'rotated_with_correct_labels') == '100'
assert pct('none', 'rotated_with_correct_labels') == '100'
x, y = ns['dataset'](2, 11)
base = x[int(np.argmax(y == 0))][:, :, 0]          # label 0: the upright bar
moved = ns['translate'](base[None, :, :, None], 0, 2)[0, :, :, 0]
turned = np.rot90(base)
assert (base > .5).sum(axis=0).max() >= 5 and (turned > .5).sum(axis=1).max() >= 5
S = 15


def grey(v):
    c = int(round(20 + 225 * float(v)))
    return f'#{c:02x}{c:02x}{c:02x}'


def scene():
    sc = Scene(bi('Turn the picture? Turn its label too', '图转了，标签也要跟着改'), h=296)
    sc.text('h-l', 90, 22, bi('Original', '原图'), size=13, fill=GREY)
    sc.text('h-r', 310, 22, bi('New copy', '新做的图'), size=13, fill=GREY, o=0)
    for key, x0 in (('o', 30), ('n', 250)):
        for r in range(8):
            for c in range(8):
                sc.rect(f'{key}-{r}-{c}', x0 + c * S, 34 + r * S, S - 1, S - 1, fill=grey(base[r, c]), rx=1, o=1 if key == 'o' else 0)
    sc.text('how', 200, 98, bi('move', '挪一挪'), size=14, weight=700, o=0)
    sc.arrow('arr', 162, 112, 238, 112, color=GREY, o=0)
    sc.text('l-o', 90, 176, bi('label: upright', '标签：竖条'), size=14, weight=700)
    sc.text('l-n', 310, 176, bi('label: upright', '标签：竖条'), size=14, weight=700, o=0)
    sc.text('t1', 200, 214, bi('Test with bars in new places:', '用换了位置的条纹来考：'), size=13, fill=GREY, o=0)
    sc.text('r1', 200, 236, bi(f'without copies {pct("none", "shifted")}, with moved copies {pct("shift", "shifted")} (of 100)',
                               f'100 张对几张：不加 {pct("none", "shifted")}，加挪动图 {pct("shift", "shifted")}'), size=14, weight=700, o=0)
    sc.text('t2', 200, 262, bi('Test with turned bars:', '用转过的条纹来考：'), size=13, fill=GREY, o=0)
    sc.text('r2', 200, 284, bi(f'right answers: {pct("wrong90", "rotated_with_correct_labels")} of 100',
                               f'100 张对 {pct("wrong90", "rotated_with_correct_labels")} 张'), size=15, weight=700, o=0)

    def new(img):
        return {f'n-{r}-{c}': {'fill': grey(img[r, c]), 'o': 1} for r in range(8) for c in range(8)}

    sc.change(bi('A made-up task: say if a bar is upright or flat. The model learns from only a few pictures.',
                 '虚构的小任务：判断条纹是竖的还是横的。用来学习的图很少。'),
              {'l-o': {'fill': YELLOW}})
    sc.change(bi('Make extra pictures by moving the bar. It is still upright, so the copy keeps the same label.',
                 '把条纹挪一挪，做出新图。它还是竖的，所以标签照旧。'),
              {'l-o': {'fill': WHITE}, 'h-r': {'o': 1}, 'how': {'o': 1, 'fill': YELLOW}, 'arr': {'o': 1},
               **new(moved), 'l-n': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('This helps: on bars in new places, right answers rise from 54 to 100 out of 100.',
                 '这很有用：遇到换了位置的条纹，100 张里从对 54 张升到全对。'),
              {'how': {'fill': WHITE}, 'l-n': {'fill': WHITE}, 't1': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Now turn the picture a quarter turn. The bar is flat, but suppose the label still says “upright”.',
                 '再把图转四分之一圈。条纹横过来了，标签却还写着“竖条”。'),
              {'r1': {'fill': WHITE}, 'how': {'text': bi('turn', '转 90°'), 'fill': YELLOW}, **new(turned),
               'l-n': {'text': bi('label: upright ✗', '标签：竖条 ✗'), 'fill': RED}})
    sc.change(bi('Trained on such wrong labels, the model gets every turned test picture wrong.',
                 '用这种错标签训练后，转过的考题一张也答不对。'),
              {'how': {'fill': WHITE}, 't2': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Change the label along with the picture: it now says “flat”. Every turned test picture comes out right.',
                 '标签跟着图一起改成“横条”。转过的考题 100 张全对了。'),
              {'l-n': {'text': bi('label: flat ✓', '标签：横条 ✓'), 'fill': TEAL},
               'r2': {'text': bi(f'right answers: {pct("right90", "rotated_with_correct_labels")} of 100', f'100 张对 {pct("right90", "rotated_with_correct_labels")} 张'), 'fill': TEAL}})
    return sc


print(json.dumps({'change-picture-change-label': scene().write(OUT, 'change-picture-change-label')}))
