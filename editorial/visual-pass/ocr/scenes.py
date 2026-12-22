import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'ocr'
WORDS = [('a', 60, 100, bi('Apples', '苹果')), ('p', 60, 150, bi('Pears', '梨')), ('n3', 270, 100, bi('3', '3')), ('n5', 270, 150, bi('5', '5'))]


def scene():
    sc = Scene(bi('All words read right, page still wrong', '字全认对了，页面还是读错'), h=300)
    sc.rect('page', 30, 20, 340, 165, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
    sc.text('h1', 60, 54, bi('item', '货物'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('h2', 270, 54, bi('price', '价钱'), size=13, fill=GREY, anchor='start', o=0)
    for k, x, y, t in WORDS:
        sc.rect(f'{k}', x - 10, y - 23, 90, 34, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(f'{k}-t', x + 35, y, t, size=15, weight=700, o=0)
    sc.text('out-h', 30, 214, bi('what the computer hands over', '电脑交出的结果'), size=13, fill=GREY, anchor='start', o=0)
    sc.rect('out', 30, 226, 340, 56, fill=BG, stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('out-t', 200, 260, ' ', size=15, weight=700, o=0)

    on = lambda *k: {i: {'o': 1} for i in k}

    def mark(keys, c=YELLOW):
        out = {}
        for k, *_ in WORDS:
            out[k] = {'o': 1, 'stroke': c if k in keys else DIM}
            out[f'{k}-t'] = {'o': 1, 'fill': c if k in keys else WHITE}
        return out

    say = lambda t, c=YELLOW: {'out': {'o': 1, 'stroke': c}, 'out-t': {'o': 1, 'text': t, 'fill': c}}
    sc.change(bi('A made-up shop bill: items on the left, prices on the right. To the computer it starts as just a picture.',
                 '一张虚构的账单：左边是货物，右边是价钱。对电脑来说，它起初只是一张图。'),
              {**on('page', 'h1', 'h2'), 'page': {'o': 1, 'stroke': YELLOW}, **mark(())})
    sc.change(bi('First it finds each piece of writing and reads it. Say it gets all four exactly right.',
                 '它先找出每一处文字，再认出来。假设四处全都认对了。'),
              {'page': {'stroke': DIM}, **mark(('a', 'p', 'n3', 'n5')), **on('out-h')})
    sc.change(bi('But if it lists the words column by column, nothing says which price belongs to which item.',
                 '可是如果一列一列地抄下来，就看不出哪个价钱属于哪样货物了。'),
              {**mark(('a', 'p')), **say(bi('Apples, Pears, 3, 5', '苹果、梨、3、5'))})
    sc.change(bi('It must also use where the words sit. Words on the same line belong together: apples with 3.',
                 '还得用上文字的位置。同一行的字是一组：苹果配 3。'),
              {**mark(('a', 'n3'), TEAL), 'a': {'o': 1, 'stroke': YELLOW}, 'n3': {'o': 1, 'stroke': YELLOW},
               **say(bi('Apples → 3', '苹果 → 3'))})
    sc.change(bi('The same for the next line: pears with 5. Now the result says what the page says.',
                 '下一行也一样：梨配 5。这下结果和纸上的意思一致了。'),
              {**mark(('p', 'n5')), **say(bi('Apples → 3 · Pears → 5', '苹果 → 3 · 梨 → 5'))})
    sc.change(bi('So reading letters is only part of the job. The layout of the page carries meaning too.',
                 '所以认字只是一部分工作。文字在页面上怎么摆，也带着意思。'),
              {**mark(('a', 'p', 'n3', 'n5'), TEAL), 'out': {'stroke': TEAL}, 'out-t': {'fill': TEAL}})
    return sc


print(json.dumps({'where-the-words-sit': scene().write(OUT, 'where-the-words-sit')}))
