import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'semantic-segmentation'
N = 6
# a made-up 6 x 6 picture: a road that widens toward the camera
ROAD = {(r, c) for r, (lo, hi) in enumerate([(2, 2), (2, 3), (2, 3), (1, 3), (1, 4), (0, 4)]) for c in range(lo, hi + 1)}
GUESS = (ROAD - {(0, 2), (5, 0)}) | {(1, 4), (2, 4)}
box = {(r, c) for r in range(min(r for r, _ in ROAD), max(r for r, _ in ROAD) + 1)
       for c in range(min(c for _, c in ROAD), max(c for _, c in ROAD) + 1)}
in_box_not_road = len(box - ROAD)
shared, either = len(GUESS & ROAD), len(GUESS | ROAD)
score = shared / either
S, X0, Y0 = 34, 98, 36


def scene():
    sc = Scene(bi('Naming every little square of a picture', '给图上每个小格子起名字'), h=304)
    sc.text('h', 200, 24, '', size=14, fill=GREY, o=0)
    for r in range(N):
        for c in range(N):
            sc.rect(f'p{r}{c}', X0 + c * S, Y0 + r * S, S - 2, S - 2, fill='#5b6478' if (r, c) in ROAD else '#1f5a3d', rx=3, o=0)
    sc.rect('box', X0 - 3, Y0 - 3, N * S - S + 4, N * S + 4, fill=BG, stroke=YELLOW, sw=3.5, rx=4, o=0, fill_opacity=0)
    sc.text('f', 200, 262, '', size=15, weight=700, o=0)
    sc.text('g', 200, 290, '', size=14, o=0)
    cells = [(r, c) for r in range(N) for c in range(N)]

    def paint(f, stroke_off=True):
        return {f'p{r}{c}': {'o': 1, 'fill': f(r, c)} for r, c in cells}

    photo = lambda r, c: '#5b6478' if (r, c) in ROAD else '#1f5a3d'
    truth = lambda r, c: BLUE if (r, c) in ROAD else '#2a344d'
    guess = lambda r, c: BLUE if (r, c) in GUESS else '#2a344d'

    def check(r, c):
        if (r, c) in GUESS & ROAD:
            return TEAL
        if (r, c) in GUESS - ROAD:
            return RED
        if (r, c) in ROAD - GUESS:
            return YELLOW
        return '#2a344d'

    sc.change(bi('A made-up tiny picture of a road, cut into small squares. Grey is road, green is grass.',
                 '虚构的一张小图：一条路，切成许多小格。灰色是路，绿色是草。'),
              {**paint(photo), 'h': {'o': 1, 'text': bi('the picture', '原图'), 'fill': YELLOW}})
    sc.change(bi(f'A box around the road also takes in {in_box_not_road} squares of grass. A box cannot follow the edge.',
                 f'用方框框住路，会连 {in_box_not_road} 格草地一起框进去。方框贴不住边缘。'),
              {'h': {'fill': GREY, 'text': bi('one box', '一个方框')}, 'box': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('Segmentation instead gives every square its own name: road, or not road.',
                 '语义分割的做法是给每一格单独起名：是路，还是不是路。'),
              {'box': {'o': 0}, **paint(truth), 'h': {'text': bi('the correct names (blue = road)', '正确答案（蓝色 = 路）'), 'fill': YELLOW}})
    sc.change(bi('A program makes its own guess. It looks close, but a few squares are not the same.',
                 '程序给出自己的猜测。看着很像，但有几格不一样。'),
              {**paint(guess), 'h': {'fill': YELLOW, 'text': bi('the program’s guess', '程序的猜测')}})
    sc.change(bi(f'Compare them. Both say road on {shared} squares. At least one says road on {either}.',
                 f'对比一下：两边都说是路的有 {shared} 格，至少一边说是路的有 {either} 格。'),
              {**paint(check), 'h': {'text': bi('comparison', '对照'), 'fill': GREY},
               'f': {'o': 1, 'fill': YELLOW, 'text': bi(f'overlap score: {shared} ÷ {either} = {score:.2f}', f'重叠得分：{shared} ÷ {either} = {score:.2f}')},
               'g': {'o': 1, 'text': bi('green: both · red: extra · yellow: missed', '绿：都算路 · 红：多认 · 黄：漏掉')}})
    sc.change(bi('So the score drops for every missed or extra square. A score of 1 would mean a perfect outline.',
                 '所以漏一格、多认一格都会扣分。得分为 1 才表示轮廓完全一致。'),
              {'f': {'fill': TEAL}})
    return sc


print(json.dumps({'image-vs-dataset-miou': scene().write(OUT, 'image-vs-dataset-miou')}))
