import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('tree-of-thoughts')
d = ns['demo']()
runs = {r['width']: r for r in d['runs']}
one, wide = runs[1], runs[100]
assert d['cards'] == [1, 3, 4, 6] and not one['success'] and wide['success']
assert wide['solution'] == '(6/(1-(3/4)))'
assert ns['reachable']([1, 3, 24])['solution'] is None        # the greedy branch really is dead

OUT = R / 'public' / 'anim' / 'tree-of-thoughts'


def scene():
    sc = Scene(bi('Trying ideas as branches: make 24', '把想法分成几条路：凑出 24'), h=318)

    def node(i, x, y, w, text, h=34):
        sc.rect(f'{i}-b', x, y, w, h, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
        sc.text(f'{i}-t', x + w / 2, y + h / 2 + 5, text, size=14, weight=700, o=0)

    sc.line('e1', 160, 46, 100, 84, stroke=DIM, o=0)
    sc.line('e2', 240, 46, 300, 84, stroke=DIM, o=0)
    sc.line('e3', 300, 140, 300, 162, stroke=DIM, o=0)
    sc.line('e4', 300, 196, 300, 218, stroke=DIM, o=0)
    node('root', 120, 12, 160, '1 · 3 · 4 · 6')
    node('a', 30, 84, 150, '6 × 4 = 24')
    sc.text('a-s', 105, 136, bi('24 on the table: looks great', '桌上有 24：看着很好'), size=13, fill=GREY, o=0)
    node('b', 230, 84, 140, '3 ÷ 4 = 3/4')
    sc.text('b-s', 300, 136, bi('no 24 yet: looks poor', '还没有 24：看着很差'), size=13, fill=GREY, o=0, anchor='middle')
    sc.text('a-x', 105, 172, bi('✗ 24, 1, 3 cannot make 24', '✗ 24、1、3 凑不出 24'), size=13, fill=RED, weight=700, o=0)
    node('c', 230, 162, 140, '1 − 3/4 = 1/4')
    node('e', 230, 218, 140, '6 ÷ 1/4 = 24 ✓')
    sc.text('n1', 200, 282, bi(f'keep 1 idea: {one["generated"]} positions, no answer',
                               f'只留 1 个想法：{one["generated"]} 个局面，无解'), size=14, fill=RED, weight=700, o=0)
    sc.text('n2', 200, 306, bi(f'keep 100 ideas: {wide["generated"]:,} positions, solved',
                               f'留 100 个想法：{wide["generated"]:,} 个局面，解出'), size=14, fill=TEAL, weight=700, o=0)

    on = lambda *ids, **kw: {f'{i}-{k}': {'o': 1, **({'stroke': YELLOW} if k == 'b' else {})} for i in ids for k in 'bt'}
    off = lambda *ids: {f'{i}-b': {'stroke': DIM} for i in ids}

    sc.change(bi('A card game: use each of the four cards once, with + − × ÷, to get exactly 24.',
                 '一个牌局游戏：四张牌各用一次，用加减乘除凑出正好 24。'), on('root'))
    sc.change(bi('Tree of Thoughts writes several possible first moves as branches and scores how promising each looks.',
                 '“思维树”把几种可能的第一步写成分支，再给每条分支打分：看着有多大希望。'),
              {**off('root'), **on('a', 'b'), 'e1': {'o': 1}, 'e2': {'o': 1}, 'a-s': {'o': 1, 'fill': YELLOW}, 'b-s': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Follow only the best-looking branch and you get stuck: the other cards can no longer be used.',
                 '只跟着看起来最好的那条走，会卡住：剩下的牌没法用了。'),
              {**off('a', 'b'), 'a-b': {'stroke': RED}, 'a-x': {'o': 1, 'fill': YELLOW}, 'a-s': {'fill': GREY}, 'b-s': {'fill': GREY}})
    sc.change(bi('A wider search also keeps the odd branch 3 ÷ 4, and grows it one more move.',
                 '搜索放宽一些，看着古怪的 3 ÷ 4 也留下，再往下走一步。'),
              {'a-x': {'fill': RED}, 'b-b': {'stroke': YELLOW}, **on('c'), 'e3': {'o': 1}})
    sc.change(bi('One move later, 6 ÷ 1/4 is exactly 24. The poor-looking start was the way through.',
                 '再走一步，6 ÷ 1/4 正好是 24。开头看着差的那条路，才走得通。'),
              {**off('b', 'c'), **on('e'), 'e4': {'o': 1}})
    sc.change(bi('In this run, keeping more ideas cost far more work but found the answer. Here fixed rules scored, not an AI.',
                 '这个例子里，多留想法要多干很多活，但找到了答案。这里打分靠固定规则，不是 AI。'),
              {**off('e'), 'e-b': {'stroke': TEAL}, 'n1': {'o': 1}, 'n2': {'o': 1}})
    return sc


name = 'beam-width-prunes-the-solution'
print(json.dumps({name: scene().write(OUT, name)}))
