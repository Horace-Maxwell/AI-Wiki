import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
attention = article_ns('transformer')['attention']

x = [[1., 0.], [0., 1.], [1., 1.]]          # three made-up words, two numbers each
changed = x[:2] + [[8., -3.]]


def first_word(words, causal):
    out, w = attention(words, words, words, causal=causal)
    return float(out[0][0]), [round(100 * float(v)) for v in w[0]]


before, p_before = first_word(x, False)
peek, p_peek = first_word(changed, False)
masked, p_mask = first_word(x, True)
again, p_again = first_word(changed, True)
assert p_mask == p_again == [100, 0, 0] and masked == again

OUT = R / 'public' / 'anim' / 'transformer'
XS, BW = [30, 150, 270], 100
BASE, MAXH = 204, 76


def scene():
    sc = Scene(bi('Why a text writer must not peek ahead', '写文章的模型为什么不能偷看后文'), h=306)
    for i in range(3):
        cx = XS[i] + BW / 2
        sc.rect(f'w-{i}', XS[i], 14, BW, 50, fill='#172136', stroke=DIM, sw=1.4, rx=7)
        sc.text(f'wn-{i}', cx, 34, bi(f'word {i + 1}', f'词 {i + 1}'), size=14, weight=700)
        sc.text(f'wv-{i}', cx, 55, f'({x[i][0]:.0f}, {x[i][1]:.0f})', size=14, fill=GREY)
        sc.rect(f'bar-{i}', XS[i] + 28, BASE, BW - 56, 0, fill=BLUE, rx=3, o=0)
        sc.text(f'pc-{i}', cx, BASE - 6, '0%', size=14, weight=700, o=0)
    sc.line('base', 24, BASE, 376, BASE, stroke=DIM, width=1.5, o=0)
    sc.text('ask', 200, 98, bi('How much word 1 takes from each word', '词 1 从每个词里取多少'), size=13, fill=GREY, o=0)
    sc.rect('out-box', 40, 222, 320, 36, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('out', 200, 245, bi(f'new word 1, first number: {before:.2f}', f'词 1 的新版本，第一个数：{before:.2f}'),
            size=14, weight=700, o=0)
    sc.text('verdict', 200, 286, bi('look back: yes · look ahead: no', '可以回头看，不可往后看'),
            size=15, fill=YELLOW, weight=700, o=0)

    def bars(p, hot=()):
        u = {}
        for i in range(3):
            h = MAXH * p[i] / 100
            u[f'bar-{i}'] = {'o': 1, 'y': BASE - h, 'height': h, 'fill': YELLOW if i in hot else BLUE}
            u[f'pc-{i}'] = {'o': 1, 'y': BASE - h - 6, 'text': f'{p[i]}%', 'fill': YELLOW if i in hot else WHITE}
        return u

    def result(v, color):
        return {'o': 1, 'fill': color,
                'text': bi(f'new word 1, first number: {v:.2f}', f'词 1 的新版本，第一个数：{v:.2f}')}

    sc.step(bi('A made-up text of three words. Inside the model, each word is a few numbers, here two.',
               '虚构例子：三个词。在模型里，每个词是几个数，这里每词两个。'),
            w__0={'stroke': YELLOW}, w__1={'stroke': YELLOW}, w__2={'stroke': YELLOW})
    s2 = bars(p_before, (0, 1, 2))
    s2.update({f'w-{i}': {'stroke': DIM} for i in range(3)})
    s2.update({'w-0': {'stroke': YELLOW}, 'base': {'o': 1}, 'ask': {'o': 1}, 'out-box': {'o': 1}, 'out': result(before, YELLOW)})
    sc.change(bi('A Transformer rebuilds word 1 as a mix of words. The bars show how much it takes from each.',
                 'Transformer 把几个词掺在一起，重做词 1。柱子表示从每个词里取多少。'), s2)
    s3 = bars(p_peek, (2,))
    s3.update({'w-0': {'stroke': DIM}, 'w-2': {'stroke': YELLOW, 'fill': '#1d3344'},
               'wv-2': {'text': '(8, −3)', 'fill': YELLOW}, 'out': result(peek, RED)})
    sc.change(bi(f'Now change only word 3, a later word. Word 1’s result jumps to {peek:.2f}: it saw the future.',
                 f'现在只改后面的词 3。词 1 的结果跳到 {peek:.2f}：它看到了后文。'), s3)
    s4 = bars(p_mask, (0,))
    s4.update({'w-2': {'stroke': DIM, 'fill': '#172136'}, 'wv-2': {'text': '(1, 1)', 'fill': GREY},
               'w-0': {'stroke': YELLOW}, 'out': result(masked, YELLOW)})
    sc.change(bi('Rule: no taking from later words. Put word 3 back. Word 1 now takes 100% from itself.',
                 '立规矩：不许从后面的词里取。把词 3 改回去，词 1 现在 100% 取自自己。'), s4)
    sc.change(bi(f'Change word 3 again. This time word 1 stays at {again:.2f}: nothing flows backwards to it.',
                 f'再改一次词 3。这回词 1 仍是 {again:.2f}：后面的改动传不到它。'),
              {'w-0': {'stroke': DIM}, 'w-2': {'stroke': YELLOW, 'fill': '#1d3344'},
               'wv-2': {'text': '(8, −3)', 'fill': YELLOW}, 'out': result(again, TEAL)})
    sc.change(bi('While predicting the next word, seeing it early is cheating. So each word looks back only.',
                 '学着猜下一个词时，提前看到就是作弊。所以每个词只能回头看。'),
              {'w-2': {'stroke': DIM}, 'wv-2': {'fill': GREY}, 'verdict': {'o': 1}})
    return sc


name = 'causal-mask-blocks-future-leak'
print(json.dumps({name: scene().write(OUT, name)}))
