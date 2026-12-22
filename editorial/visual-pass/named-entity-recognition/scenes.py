import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'named-entity-recognition'
ns = article_ns('named-entity-recognition')
words = ['Ada', 'joins', 'Acme', 'Labs']
right = ['B-PER', 'O', 'B-ORG', 'I-ORG']
assert ns['spans'](right) == [(0, 1, 'PER'), (2, 4, 'ORG')]
assert ns['spans'](['B-PER', 'O', 'B-ORG', 'B-ORG']) == [(0, 1, 'PER'), (2, 3, 'ORG'), (3, 4, 'ORG')]
assert ns['spans'](['B-PER', 'O', 'B-ORG', 'O']) == [(0, 1, 'PER'), (2, 3, 'ORG')]
X = [8, 106, 204, 302]
ZH = ['艾达', '加入', '顶峰', '实验室']


def scene():
    sc = Scene(bi('One tag per word, then names appear', '每个词贴一个标签'), h=280)
    for i, w in enumerate(words):
        sc.rect(f'w{i}', X[i], 24, 92, 40, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
        sc.text(f'wt{i}', X[i] + 46, 50, bi(w, ZH[i]), size=15, weight=700, o=0)
    tags = [bi('name starts', '名字开头'), bi('not a name', '不是名字'), bi('name starts', '名字开头'), bi('same name', '名字继续')]
    for i, t in enumerate(tags):
        sc.rect(f't{i}', X[i], 80, 92, 34, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
        sc.text(f'tt{i}', X[i] + 46, 102, t, size=13, weight=700, o=0)
    groups = [('p', 8, 92, bi('person', '人')), ('o', 204, 190, bi('organisation', '机构')),
              ('o1', 204, 92, bi('organisation', '机构')), ('o2', 302, 92, bi('organisation', '机构'))]
    for k, x, w, label in groups:
        sc.rect(f'{k}-g', x, 142, w, 40, fill='#1d3344', stroke=TEAL, sw=1.6, rx=8, o=0)
        sc.text(f'{k}-l', x + w / 2, 167, label, size=13, fill=TEAL, weight=700, o=0)
    sc.text('count', 200, 232, bi('names found: 2', '找到的名字：2 个'), size=15, weight=700, o=0)

    sc.change(bi('A made-up sentence. The job: find the names in it, and say where each one begins and ends.',
                 '一个虚构的句子。任务：找出里面的名字，并说清每个名字从哪开始、到哪结束。'),
              {**{f'w{i}': {'o': 1, 'stroke': YELLOW} for i in range(4)}, **{f'wt{i}': {'o': 1} for i in range(4)}})

    def tag(i, c):
        return {f't{i}': {'o': 1, 'stroke': c}, f'tt{i}': {'o': 1, 'fill': c}, f'w{i}': {'stroke': c}}

    sc.change(bi('The computer gives every word one tag. “Ada” starts a person’s name; “joins” is not part of any name.',
                 '电脑给每个词贴一个标签。“艾达”是一个人名的开头；“加入”不属于任何名字。'),
              {**{f'w{i}': {'stroke': DIM} for i in range(4)}, **tag(0, YELLOW), **tag(1, YELLOW)})
    sc.change(bi('“Acme” starts the name of an organisation, and “Labs” carries the same name on.',
                 '“顶峰”是一个机构名的开头，“实验室”接着同一个名字。'),
              {**tag(0, WHITE), **tag(1, WHITE), **tag(2, YELLOW), **tag(3, YELLOW)})

    def grp(k, c=YELLOW):
        return {f'{k}-g': {'o': 1, 'stroke': c}, f'{k}-l': {'o': 1, 'fill': c}}

    sc.change(bi('Now read the tags from left to right and join them up: 2 names, “Ada” and “Acme Labs”.',
                 '从左到右读标签，把它们连起来：得到 2 个名字，“艾达”和“顶峰实验室”。'),
              {**tag(2, WHITE), **tag(3, WHITE), **grp('p'), **grp('o'), 'count': {'o': 1, 'fill': YELLOW}})
    off = {'o-g': {'o': 0}, 'o-l': {'o': 0}}
    sc.change(bi('Change just one tag: say “Labs” starts a name. Now “Acme” and “Labs” count as two separate organisations.',
                 '只改一个标签：让“实验室”变成“名字开头”。于是“顶峰”和“实验室”成了两个不同的机构。'),
              {**tag(3, YELLOW), 'tt3': {'o': 1, 'fill': YELLOW, 'text': bi('name starts', '名字开头')}, **off,
               **grp('p', TEAL), **grp('o1'), **grp('o2'),
               'count': {'o': 1, 'fill': YELLOW, 'text': bi('names found: 3', '找到的名字：3 个')}})
    sc.change(bi('So one wrong tag can break a whole name. A name counts only if it starts and ends in the right place.',
                 '所以贴错一个标签，整个名字就错了。开头和结尾都对，这个名字才算找对。'),
              {**tag(3, RED), **grp('o1', RED), **grp('o2', RED), 'count': {'fill': RED}})
    return sc


print(json.dumps({'tags-become-names': scene().write(OUT, 'tags-become-names')}))
