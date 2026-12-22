import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'vision-language-models'
ns = article_ns('vision-language-models')
d = ns['demo']()
bound, acc, w = d['mean_pool_information_bound'], d['token_accuracy'], d['attention_weights'][0]
assert bound == 0.75 and acc == 1.0 and round(w[0], 2) == 0.98
LX, RX = 100, 300


def scene():
    sc = Scene(bi('A picture’s “what is where” can get lost', '图里“什么在哪边”可能丢掉'), h=310)
    for key, x, name in (('l', LX, bi('left side', '左边')), ('r', RX, bi('right side', '右边'))):
        sc.rect(f'box-{key}', x - 70, 10, 140, 104, fill='#172136', stroke=DIM, sw=1.3, rx=9)
        sc.text(f'side-{key}', x, 30, name, size=13, fill=GREY)
    sc.circle('a', LX, 66, 24, fill=RED)
    sc.circle('b', RX, 66, 13, fill=BLUE)
    sc.text('la', LX, 106, bi('big, red', '大、红'), size=13)
    sc.text('lb', RX, 106, bi('small, blue', '小、蓝'), size=13)
    sc.text('mix-h', 200, 138, bi('The two, averaged into one:', '两样东西平均成一个：'), size=13, fill=GREY, o=0)
    sc.circle('mix', 200, 170, 18.5, fill=PURPLE, o=0)
    sc.text('mix-l', 200, 206, bi('medium, purple', '中等、紫色'), size=13, o=0)
    sc.text('q', 200, 234, bi('Question: what is on the left?', '问题：左边是什么？'), size=14, weight=700, o=0)
    sc.text('wl', LX, 132, bi(f'takes {100 * w[0]:.0f}%', f'取 {100 * w[0]:.0f}%'), size=14, weight=700, o=0)
    sc.text('wr', RX, 132, bi(f'takes {100 * w[1]:.0f}%', f'取 {100 * w[1]:.0f}%'), size=14, weight=700, o=0)
    sc.text('score', 200, 262, bi(f'Averaged: at best {100 * bound:.0f} in 100 right', f'平均之后：100 个最多对 {100 * bound:.0f} 个'),
            size=14, weight=700, o=0)
    sc.text('end', 200, 292, bi('What gets thrown away cannot be guessed back.', '丢掉的信息，后面猜不回来。'),
            size=13, fill=YELLOW, weight=700, o=0)

    sc.change(bi('A made-up picture with two things. A model that answers questions about it first turns it into numbers.',
                 '虚构的图里有两样东西。看图答题的模型要先把图变成数字，再回答。'),
              {'box-l': {'stroke': YELLOW}, 'box-r': {'stroke': YELLOW}})
    sc.change(bi('One shortcut: average the two into one. The result is a bit of each: medium-sized and purple.',
                 '一种偷懒办法：把两样平均成一个。结果各沾一点：中等大小、紫色。'),
              {'box-l': {'stroke': DIM}, 'box-r': {'stroke': DIM}, 'mix-h': {'o': 1, 'fill': YELLOW},
               'mix': {'o': 1}, 'mix-l': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Now swap left and right. The average does not change at all, so it cannot say what was on the left.',
                 '把左右对调，平均结果一点没变。只看平均，说不出左边原来是什么。'),
              {'mix-h': {'fill': GREY}, 'mix-l': {'fill': WHITE}, 'a': {'cx': RX}, 'b': {'cx': LX},
               'la': {'x': RX, 'fill': YELLOW}, 'lb': {'x': LX, 'fill': YELLOW}})
    sc.change(bi(f'In this small test, a model fed only the average gets at most {100 * bound:.0f} in 100 details right.',
                 f'在这个小测试里，只拿到平均值的模型，100 个细节最多答对 {100 * bound:.0f} 个。'),
              {'la': {'fill': WHITE}, 'lb': {'fill': WHITE}, 'score': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Better: keep each thing’s place. Asked about the left, the model takes {100 * w[0]:.0f}% from the left one.',
                 f'更好的办法：记住各自的位置。问左边时，{100 * w[0]:.0f}% 取自左边那个。'),
              {'a': {'cx': LX}, 'b': {'cx': RX}, 'la': {'x': LX}, 'lb': {'x': RX}, 'mix-h': {'o': 0}, 'mix': {'o': 0},
               'mix-l': {'o': 0}, 'q': {'o': 1, 'fill': YELLOW}, 'box-l': {'stroke': YELLOW},
               'wl': {'o': 1, 'fill': YELLOW}, 'wr': {'o': 1, 'fill': GREY}, 'score': {'fill': GREY}})
    sc.change(bi(f'Then it answers {100 * acc:.0f} in 100 right here. Keeping “which side” is what made the difference.',
                 f'这样它在这里 100 个全答对。差别就在于有没有留住“在哪边”。'),
              {'q': {'fill': WHITE}, 'wl': {'fill': WHITE}, 'box-l': {'stroke': TEAL},
               'score': {'text': bi(f'Place kept: {100 * acc:.0f} in 100 right', f'记住位置：100 个对 {100 * acc:.0f} 个'), 'fill': TEAL},
               'end': {'o': 1}})
    return sc


print(json.dumps({'swap-sides-same-average': scene().write(OUT, 'swap-sides-same-average')}))
