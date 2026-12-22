import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('speech-metrics')
d = ns['demo']()

sa = d['corpus']['summary']['a']
sb = d['corpus']['summary']['b']

p_a, p_b = float(sa['pooled_wer']), float(sb['pooled_wer'])
m_a, m_b = float(sa['macro_wer']), float(sb['macro_wer'])
s_a, s_b = float(sa['sentence_error_rate']), float(sb['sentence_error_rate'])

OUT = R / 'public' / 'anim' / 'speech-metrics'


def scene_wer_winner_flips():
    sc = Scene(bi('Same transcripts, a different winner',
                  '转写没变，冠军却换了'), h=304)

    # Top fixed transcript summary box (never changes!)
    sc.rect('fix-box', 18, 14, 364, 58, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('f-row1', 30, 36,
            bi('Short (1 word):  A 1 wrong  ·  B 0 wrong',
               '短句（1 词）：A 错 1 词 · B 错 0 词'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)
    sc.text('f-row2', 30, 58,
            bi('Long (9 words):  A 0 wrong  ·  B 3 wrong',
               '长句（9 词）：A 错 0 词 · B 错 3 词'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Current metric header
    sc.text('met-t', 200, 98,
            bi('All 10 words together → A wins',
               '10 个词合起来算 → A 胜'),
            size=13, fill=TEAL, weight=700, o=0)

    # Two live error-rate bars (scale 0..0.6, lower is better!)
    BX, BW, MAX_E = 104, 214, 0.6

    sc.text('l-a', 18, 138, bi('System A', '系统 A'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('t-a', BX, 122, BW, 24, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-a', BX, 122, BW * (p_a / MAX_E), 24, fill=TEAL, rx=4, o=0)
    sc.text('v-a', BX + BW + 10, 139, f'{p_a:.2f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('l-b', 18, 178, bi('System B', '系统 B'), size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.rect('t-b', BX, 162, BW, 24, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-b', BX, 162, BW * (p_b / MAX_E), 24, fill=RED, rx=4, o=0)
    sc.text('v-b', BX + BW + 10, 179, f'{p_b:.2f}', size=13, fill=RED, anchor='start', weight=700, o=0)

    sc.text('cue', 200, 216, bi('Error rate: shorter bar is better', '错误率：条越短越好'), size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 244, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 267,
            bi('Here, the way of counting picks the winner',
               '本例中，算法不同，冠军就不同'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Show the fixed 2-sentence test set
    sc.change(
        bi("Made-up test with two sentences: A gets 1 word wrong in the short one, and B gets 3 words wrong in the long one.",
           "虚构的两句测试：A 在短句错了 1 个词，B 在长句错了 3 个词。"),
        {
            'fix-box': {'o': 1, 'stroke': YELLOW}, 'f-row1': {'o': 1, 'fill': YELLOW}, 'f-row2': {'o': 1, 'fill': YELLOW},
            'l-a': {'o': 1}, 't-a': {'o': 1},
            'l-b': {'o': 1}, 't-b': {'o': 1}, 'cue': {'o': 1},
        },
    )

    # Step 2: Pooled WER -> A = 0.10, B = 0.30 -> A wins!
    sc.change(
        bi(f"Count wrong words out of all 10: A scores {p_a:.2f} and B scores {p_b:.2f}, so A wins.",
           f"错词数除以全部 10 个词：A 为 {p_a:.2f}，B 为 {p_b:.2f}，A 胜。"),
        {
            'fix-box': {'stroke': DIM}, 'f-row1': {'fill': WHITE}, 'f-row2': {'fill': WHITE},
            'met-t': {'o': 1, 'fill': YELLOW},
            'b-a': {'o': 1, 'width': BW * (p_a / MAX_E), 'fill': YELLOW}, 'v-a': {'o': 1, 'text': f'{p_a:.2f}', 'fill': YELLOW},
            'b-b': {'o': 1, 'width': BW * (p_b / MAX_E), 'fill': RED}, 'v-b': {'o': 1, 'text': f'{p_b:.2f}', 'fill': RED},
        },
    )

    # Step 3: Macro WER -> A jumps to 0.50, B shrinks to 0.17 -> B wins!
    sc.change(
        bi(f"Instead, work out each sentence's error rate and average the two: A rises to {m_a:.2f}, B falls to {m_b:.2f}, so B wins.",
           f"改为先算每句的错误率再取平均：A 升到 {m_a:.2f}，B 降到 {m_b:.2f}，B 胜。"),
        {
            'met-t': {'text': bi('Average of the two sentences → B wins',
                                 '两句错误率取平均 → B 胜'), 'fill': YELLOW},
            'b-a': {'width': BW * (m_a / MAX_E), 'fill': RED}, 'v-a': {'text': f'{m_a:.2f}', 'fill': RED},
            'b-b': {'width': BW * (m_b / MAX_E), 'fill': YELLOW}, 'v-b': {'text': f'{m_b:.2f}', 'fill': YELLOW},
        },
    )

    # Step 4: Sentence Error Rate -> both tie at 0.50
    sc.change(
        bi(f"Now just count the share of sentences with any mistake: both get {s_a:.2f}, a tie, though B got more words wrong.",
           f"再改为只看有错句子占几成：两者都是 {s_a:.2f}，打平，尽管 B 错的词更多。"),
        {
            'met-t': {'text': bi('Share of sentences with a mistake → tie',
                                 '有错句子所占比例 → 打平'), 'fill': YELLOW},
            'b-a': {'width': BW * (s_a / MAX_E), 'fill': YELLOW}, 'v-a': {'text': f'{s_a:.2f}', 'fill': YELLOW},
            'b-b': {'width': BW * (s_b / MAX_E), 'fill': YELLOW}, 'v-b': {'text': f'{s_b:.2f}', 'fill': YELLOW},
        },
    )

    # Step 5: Takeaway (show Macro WER reversal? Keep final frame showing SER or return to Macro — actually keeping SER tie at 0.50 is fine, or let's end on Macro WER? Wait: in Step 4 we showed SER 0.50; let's settle colors cleanly!)
    sc.change(
        bi("In this example, one way of counting picks A, another picks B and a third calls it a tie. Always say how you counted.",
           "在这个例子里，一种算法选 A，一种选 B，第三种判平手。报分数时要说明算法。"),
        {
            'met-t': {'fill': PURPLE},
            'b-a': {'fill': BLUE}, 'v-a': {'fill': BLUE},
            'b-b': {'fill': PURPLE}, 'v-b': {'fill': PURPLE},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'wer-winner-flips': scene_wer_winner_flips().write(OUT, 'wer-winner-flips')}
print(json.dumps(dims))
