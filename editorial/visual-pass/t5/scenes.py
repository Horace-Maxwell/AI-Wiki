import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('t5')
d = ns['demo']()

n_orig = len(d['original'])                      # 8
n_src = int(d['lengths']['source'])              # 6
n_tgt = int(d['lengths']['target'])              # 7
p_src = int(d['paper_example_lengths']['source']) # 450
p_tgt = int(d['paper_example_lengths']['target']) # 101

OUT = R / 'public' / 'anim' / 't5'


def scene_sentinel_span_corruption():
    sc = Scene(bi('Hide some words, write back only those',
                  '遮住几个词，只写回这几个词'), h=304)

    # Row 1: Encoder input (y=26..60)
    sc.text('e-hdr', 18, 22, bi('What the model reads', '模型读到的'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)
    sc.rect('e-box', 18, 30, 364, 38, fill='#172136', stroke=BLUE, sw=1.4, rx=6, o=0)
    sc.text('e-txt', 200, 54, bi('a small robot carries two blue boxes home',
                                 '一个 小 机器人 搬着 两个 蓝色 盒子 回家'),
            size=13, fill=WHITE, weight=700, o=0)

    # Row 2: Decoder target (y=96..134)
    sc.text('d-hdr', 18, 88, bi('What it must write', '模型要写的'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)
    sc.rect('d-box', 18, 96, 364, 38, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('d-txt', 200, 120, bi('S₀  small robot  S₁  blue boxes  S₂',
                                  'S₀  小 机器人  S₁  蓝色 盒子  S₂'),
            size=13, fill=TEAL, weight=700, o=0)

    # Row 3: Live decoder-target length comparison (500 full vs 101 sentinel!)
    BX, BW = 114, 196
    sc.text('b-hdr', 18, 160, bi('To write for a text of 500 pieces', '一段 500 个片段的文本，要写多少'),
            size=13, fill=GREY, anchor='start', o=0)

    sc.text('l-full', 18, 186, bi('Whole text', '重写全文'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('t-full', BX, 170, BW, 20, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-full', BX, 170, BW, 20, fill=BLUE, rx=4, o=0)
    sc.text('v-full', BX + BW + 10, 185, '500', size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.text('l-t5', 18, 218, bi('Only gaps', '只写缺口'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('t-t5', BX, 202, BW, 20, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-t5', BX, 202, BW, 20, fill=TEAL, rx=4, o=0)
    sc.text('v-t5', BX + BW + 10, 217, '500', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Much less to write, and nothing is lost',
               '要写的少得多，一个词也没丢'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Original 8-word sentence with two spans selected
    sc.change(
        bi(f'A made-up sentence of {n_orig} words. We will hide two parts of it: “small robot” and “blue boxes”.',
           f'一句虚构的话，共 {n_orig} 个词。我们要遮住其中两处：“小 机器人”和“蓝色 盒子”。'),
        {
            'e-hdr': {'o': 1}, 'e-box': {'o': 1, 'stroke': YELLOW}, 'e-txt': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 2: Replace the two spans in place with sentinels S0 and S1 -> 6 encoder tokens!
    sc.change(
        bi(f'Put one marker in place of each hidden part: S₀ and S₁. The model now reads {n_src} pieces instead of {n_orig}.',
           f'每处用一个记号代替：S₀ 和 S₁。模型要读的从 {n_orig} 个片段变成 {n_src} 个。'),
        {
            'e-box': {'stroke': YELLOW},
            'e-txt': {'text': bi('a   S₀   carries   two   S₁   home',
                                 '一个  S₀  搬着  两个  S₁  回家'), 'fill': YELLOW},
        },
    )

    # Step 3: Put hidden spans into ordered sentinel target -> 7 tokens (with closing S2)
    sc.change(
        bi(f'Its task: after each marker, write what was hidden there. S₂ says “done”. That is {n_tgt} pieces, enough to rebuild the sentence.',
           f'它的任务是在每个记号后写出被遮住的词，S₂ 表示写完了。一共 {n_tgt} 个片段，足够拼回原句。'),
        {
            'e-box': {'stroke': BLUE}, 'e-txt': {'fill': WHITE},
            'd-hdr': {'o': 1}, 'd-box': {'o': 1, 'stroke': YELLOW}, 'd-txt': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 4: Scale to paper's 500-token budget (75 hidden in 25 spans): decoder target shrinks from 500 to 101!
    sc.change(
        bi(f'In the paper’s example, 25 short parts of a 500-piece text are hidden. The model writes only {p_tgt} pieces.',
           f'论文举的例子：在 500 个片段的文本里遮住 25 处。模型只要写 {p_tgt} 个片段。'),
        {
            'd-box': {'stroke': TEAL}, 'd-txt': {'fill': TEAL},
            'b-hdr': {'o': 1},
            'l-full': {'o': 1}, 't-full': {'o': 1}, 'b-full': {'o': 1}, 'v-full': {'o': 1},
            'l-t5': {'o': 1}, 't-t5': {'o': 1},
            'b-t5': {'o': 1, 'width': BW * (p_tgt / 500.0), 'fill': YELLOW},
            'v-t5': {'o': 1, 'text': str(p_tgt), 'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi(f'T5 learned from filling gaps like these. Here it reads {p_src} pieces and writes {p_tgt}, and both together hold the whole text.',
           f'T5 就是靠这样填空来学习的。这里它读 {p_src} 个片段、写 {p_tgt} 个，两者合起来就是全文。'),
        {
            'b-t5': {'fill': TEAL}, 'v-t5': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'sentinel-span-corruption': scene_sentinel_span_corruption().write(OUT, 'sentinel-span-corruption')}
print(json.dumps(dims))
