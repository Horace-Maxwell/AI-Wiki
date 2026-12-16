import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'feifei-li'
dims = {}


def scene_annotation_policies():
    yr_imagenet = 2009

    sc = Scene(bi('How label rules change what a score means',
                  '标签规则怎样改变分数的含义'), h=242)

    # Left: framed image scene (wall poster + foreground animal)
    sc.rect('b-frame', 18, 28, 162, 148, fill='none', stroke=GREY, sw=1.6, rx=8, o=0)

    sc.rect('b-post', 58, 40, 110, 44, fill='#172136', stroke=YELLOW, sw=1.4, dash='4 3', rx=5, o=0)
    sc.text('t-post', 113, 67, bi('Poster: dog', '海报：狗'),
            size=13, color=YELLOW, weight=600, o=0)

    sc.rect('b-fg', 28, 114, 114, 46, fill='#172136', stroke=YELLOW, sw=1.6, rx=6, o=0)
    sc.text('t-fg', 85, 142, bi('Real: cat', '前景：真猫'),
            size=13, color=YELLOW, weight=700, o=0)

    # Right: Policy A vs Policy B outputs
    sc.rect('b-pa', 200, 36, 184, 56, fill='#172136', stroke=YELLOW, sw=1.5, rx=7, o=0)
    sc.text('h-pa', 292, 56, bi('Policy A (with posters)', '规则 A（含海报）'),
            size=13, color=GREY, weight=600, o=0)
    sc.text('v-pa', 292, 80, bi('Label: Cat, Dog', '标签：猫、狗'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.rect('b-pb', 200, 112, 184, 56, fill='#172136', stroke=YELLOW, sw=1.5, rx=7, o=0)
    sc.text('h-pb', 292, 132, bi('Policy B (real only)', '规则 B（仅前景动物）'),
            size=13, color=GREY, weight=600, o=0)
    sc.text('v-pb', 292, 156, bi('Label: Cat', '标签：猫'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway
    sc.text('t-end', 200, 224,
            bi('Label rules define what a benchmark score means',
               '标签规则决定了基准分数究竟在测量什么'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Scene 1 (real cat + dog on poster)
    sc.step(bi('An invented scene: a real cat stands in front, and a poster on the wall shows a dog.',
               '一个虚构的场景：前面站着一只真猫，墙上的海报画着一只狗。'),
            b__frame={'o': 1},
            b__post={'o': 1, 'stroke': YELLOW}, t__post={'o': 1, 'fill': YELLOW},
            b__fg={'o': 1, 'stroke': YELLOW}, t__fg={'o': 1, 'fill': YELLOW})

    # Step 2: Policy A vs Policy B give different valid labels on the exact same image
    sc.step(bi('Two invented rules: A counts posters too (“Cat, Dog”), B counts only the animal in front (“Cat”). Both follow their rule.',
               '两条虚构的规则：A 把海报也算上（“猫、狗”），B 只算前面的动物（“猫”）。两者都遵守了自己的规则。'),
            b__post={'stroke': PURPLE}, t__post={'fill': PURPLE},
            b__fg={'stroke': BLUE}, t__fg={'fill': BLUE},
            b__pa={'o': 1, 'stroke': YELLOW}, h__pa={'o': 1}, v__pa={'o': 1, 'fill': YELLOW},
            b__pb={'o': 1, 'stroke': YELLOW}, h__pb={'o': 1}, v__pb={'o': 1, 'fill': YELLOW})

    # Step 3: Swap roles (real dog + cat poster) -> Policy A unchanged, Policy B flips to Dog
    sc.step(bi('Swap to a real dog in front of a cat poster: A still says “Cat, Dog,” while B now says “Dog.”',
               '换成前景真狗加猫海报：规则 A 仍是“猫、狗”，规则 B 则随之切换为“狗”。'),
            b__pa={'stroke': PURPLE}, v__pa={'fill': PURPLE},
            t__post={'fill': YELLOW, 'text': bi('Poster: cat', '海报：猫')},
            t__fg={'fill': YELLOW, 'text': bi('Real: dog', '前景：真狗')},
            b__pb={'stroke': YELLOW},
            v__pb={'fill': YELLOW, 'text': bi('Label: Dog', '标签：狗')})

    # Step 4: Poster only (no foreground animal) -> Policy A says Cat, Policy B says None
    sc.step(bi('With only the cat poster left, A says “Cat” and B says “None”. Mixing the two rules would be confusing.',
               '若只剩墙上的猫海报，规则 A 标“猫”，规则 B 标“无”。把两条规则混在一起会让人困惑。'),
            t__post={'fill': PURPLE},
            b__fg={'stroke': GREY, 'dash': '3 3', 'o': 0.55},
            t__fg={'fill': GREY, 'o': 0.7, 'text': bi('(No animal)', '（前景为空）')},
            b__pa={'stroke': YELLOW},
            v__pa={'fill': YELLOW, 'text': bi('Label: Cat', '标签：猫')},
            b__pb={'stroke': YELLOW},
            v__pb={'fill': YELLOW, 'text': bi('Label: None', '标签：无')})

    # Step 5: Takeaway (connecting to 2009 dataset work)
    sc.step(bi('The labelling rule decides what a label means, so check it before comparing scores.',
               '标注规则决定了标签的含义，比较分数之前先看清规则。'),
            b__pa={'stroke': PURPLE}, v__pa={'fill': PURPLE},
            b__pb={'stroke': TEAL}, v__pb={'fill': TEAL},
            t__end={'o': 1})

    return sc


dims['annotation-policies'] = scene_annotation_policies().write(OUT, 'annotation-policies')
print(json.dumps(dims))
