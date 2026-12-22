import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'natural-language-inference'
ns = article_ns('natural-language-inference')
one = dict(domain=('Ada',), predicates={'dog': 1, 'animal': 1})
dog, animal = ('atom', 'dog', 'Ada'), ('atom', 'animal', 'Ada')
rule = ('all', 'x', ('implies', ('atom', 'dog', '$x'), ('atom', 'animal', '$x')))
a = ns['infer']([rule, dog], animal, **one)
b = ns['infer']([rule, animal], dog, **one)
c = ns['infer']([rule, dog], ('not', animal), **one)
assert (a['total_worlds'], a['premise_worlds'], a['label']) == (4, 1, 'entailment')
assert (b['premise_worlds'], b['supporting_worlds'], b['label']) == (2, 1, 'neutral')
assert c['label'] == 'contradiction'
CARDS = [(bi('a dog', '是狗'), bi('an animal', '是动物')), (bi('a dog', '是狗'), bi('not an animal', '不是动物')),
         (bi('not a dog', '不是狗'), bi('an animal', '是动物')), (bi('not a dog', '不是狗'), bi('not an animal', '不是动物'))]
XY = [(30, 62), (210, 62), (30, 136), (210, 136)]


def scene():
    sc = Scene(bi('Cross out cases to test a sentence', '划掉情况，检验一句话'), h=280)
    sc.text('told', 200, 22, bi('told: nothing yet', '已知：暂无'), size=14, weight=700, o=0)
    sc.text('ask', 200, 46, ' ', size=14, fill=GREY, weight=700, o=0)
    for i, ((u, v), (x, y)) in enumerate(zip(CARDS, XY)):
        sc.rect(f'c{i}', x, y, 160, 62, fill='#172136', stroke=DIM, sw=1.6, rx=9, o=0)
        sc.text(f'u{i}', x + 80, y + 26, u, size=14, weight=700, o=0)
        sc.text(f'v{i}', x + 80, y + 48, v, size=14, weight=700, o=0)
        sc.text(f'x{i}', x + 16, y + 39, '✕', size=22, fill=RED, weight=700, o=0)
    sc.rect('ans', 60, 220, 280, 44, fill='#172136', stroke=TEAL, sw=1.6, rx=8, o=0)
    sc.text('anst', 200, 248, bi('follows', '能推出'), size=16, fill=TEAL, weight=700, o=0)

    def cards(left, color=YELLOW, gone=()):
        out = {}
        for i in range(4):
            alive = i in left
            out[f'c{i}'] = {'stroke': color if alive else DIM, 'o': 1 if alive else 0.45}
            out[f'u{i}'] = {'o': 1 if alive else 0.45}
            out[f'v{i}'] = {'o': 1 if alive else 0.45}
            out[f'x{i}'] = {'o': 0 if alive else 1, 'fill': YELLOW if i in gone else RED}
        return out

    def say(t, q, ans=None, color=TEAL):
        out = {'told': {'o': 1, 'text': t}, 'ask': {'o': 1, 'text': q}}
        out.update({'ans': {'o': 1 if ans else 0, 'stroke': color}, 'anst': {'o': 1 if ans else 0, 'fill': color}})
        if ans:
            out['anst']['text'] = ans
        return out

    sc.change(bi('A made-up puzzle about Ada. She may be a dog or not, an animal or not: that gives 4 possible cases.',
                 '关于 Ada 的虚构小题：她可能是狗也可能不是，可能是动物也可能不是，共 4 种情况。'),
              {**cards(range(4)), 'told': {'o': 1}})
    sc.change(bi('We are told: every dog is an animal. So cross out “a dog, but not an animal”.',
                 '已知：所有的狗都是动物。于是划掉“是狗、却不是动物”。'),
              {**cards((0, 2, 3), TEAL, gone=(1,)), 'x1': {'o': 1, 'fill': YELLOW},
               **say(bi('told: every dog is an animal', '已知：狗都是动物'), ' ')})
    sc.change(bi('Also told: Ada is a dog. One case is left, and there she is an animal. So “Ada is an animal” follows.',
                 '又知道：Ada 是狗。只剩 1 种情况，其中她是动物。所以能推出“Ada 是动物”。'),
              {**cards((0,), gone=(2, 3)), **say(bi('told: that rule + Ada is a dog', '已知：这条规则 + Ada 是狗'),
                                                  bi('is Ada an animal?', 'Ada 是动物吗？'), bi('follows: yes', '能推出：是'))})
    sc.change(bi('Now instead we are told only that Ada is an animal. Two cases are left: a dog, or not. We can’t tell.',
                 '换一下：只知道 Ada 是动物。剩下 2 种情况：是狗，或不是狗。所以无法判断。'),
              {**cards((0, 2)), **say(bi('told: that rule + Ada is an animal', '已知：这条规则 + Ada 是动物'),
                                     bi('is Ada a dog?', 'Ada 是狗吗？'), bi('can’t tell', '无法判断'), YELLOW)})
    sc.change(bi('Back to “Ada is a dog”, and claim “Ada is not an animal”. The one case left says otherwise: a clash.',
                 '回到“Ada 是狗”，再说“Ada 不是动物”。剩下的那种情况恰好相反：矛盾。'),
              {**cards((0,)), **say(bi('told: that rule + Ada is a dog', '已知：这条规则 + Ada 是狗'),
                                   bi('claim: Ada is not an animal', '说法：Ada 不是动物'), bi('it clashes', '矛盾'), RED)})
    sc.change(bi('Follows, clashes or can’t tell: check the sentence in every case that what you know still allows.',
                 '能推出、矛盾，还是无法判断？就看已知条件还允许的每一种情况。'),
              {**cards((0,), TEAL), **say(bi('three possible answers', '三种可能的答案'), ' ',
                                         bi('follows · clashes · can’t tell', '能推出 · 矛盾 · 无法判断'))})
    return sc


print(json.dumps({'cross-out-cases': scene().write(OUT, 'cross-out-cases')}))
