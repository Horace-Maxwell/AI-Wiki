import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
d = article_ns('tokenizer-bpe')['demo']()
corpus, trace = d['corpus'], d['trace']
END = '</w>'
times = {tuple(t['pair']): t['frequency'] for t in trace}
assert [t['pair'] for t in trace[:5]] == [['e', 's'], ['es', 't'], ['est', END], ['l', 'o'], ['lo', 'w']]
es, est, low = times['e', 's'], times['es', 't'], times['lo', 'w']
assert es == corpus['newest'] + corpus['widest'] and low == corpus['low'] + corpus['lower'] == times['l', 'o']
assert d['heldout']['lowest'] == ['low', 'est' + END]

OUT = R / 'public' / 'anim' / 'tokenizer-bpe'
X0, CW, ROW, H = 112, 40, 40, 30
LETTERS = {'low': 18, 'lower': 18 + ROW, 'newest': 18 + 2 * ROW, 'widest': 18 + 3 * ROW, 'lowest': 200}


def scene():
    sc = Scene(bi('How BPE glues letters into pieces', 'BPE 怎样把字母粘成片段'), h=304)
    for w, y in LETTERS.items():
        label = bi(f'{corpus[w]} times', f'{corpus[w]} 次') if w in corpus else bi('new word', '新词')
        sc.text(f'n-{w}', 18, y + 20, label, size=13, fill=GREY if w in corpus else YELLOW, anchor='start', weight=700, o=0)
        for i, c in enumerate(w):
            sc.rect(f'b-{w}-{i}', X0 + i * CW, y, CW - 4, H, fill='#172136', stroke=DIM, sw=1.3, rx=5, o=0)
        for i, c in enumerate(w):
            sc.text(f't-{w}-{i}', X0 + i * CW + (CW - 4) / 2, y + 20, c, size=15, fill=WHITE, weight=700, o=0)
    sc.rect('take-box', 18, 250, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 273, bi('Known pieces spell words never seen', '认识的片段能拼出没见过的词'),
            size=13, fill=YELLOW, weight=700, o=0)

    def show(w):
        return {f'n-{w}': {'o': 1}, **{f'{k}-{w}-{i}': {'o': 1} for k in 'bt' for i in range(len(w))}}

    def glue(w, piece, color):
        """The first letter's box grows over the whole piece; the other boxes of the piece fade."""
        at = w.index(piece)
        out = {f'b-{w}-{at}': {'width': len(piece) * CW - 4, 'stroke': color, 'fill': '#1d3344'}}
        out.update({f'b-{w}-{at + k}': {'o': 0} for k in range(1, len(piece))})
        out.update({f't-{w}-{at + k}': {'fill': color} for k in range(len(piece))})
        return out

    sc.change(bi('A tiny text of 4 words, cut into letters. “newest” occurs 6 times, “lower” only twice.',
                 '只有 4 个词的小文本，先切成字母。“newest”出现 6 次，“lower”只有 2 次。'),
              {**{k: v for w in corpus for k, v in show(w).items()},
               'n-newest': {'o': 1, 'fill': YELLOW}, 'n-lower': {'o': 1, 'fill': YELLOW}})
    pick = {'n-newest': {'fill': GREY}, 'n-lower': {'fill': GREY}}
    for w in ('newest', 'widest'):
        for k in (0, 1):
            i = w.index('es') + k
            pick[f'b-{w}-{i}'] = {'stroke': YELLOW}
            pick[f't-{w}-{i}'] = {'fill': YELLOW}
    sc.change(bi(f'Count neighbours: “e” then “s” comes up {es} times ({corpus["newest"]} + {corpus["widest"]}). No pair comes up more often.',
                 f'数相邻的两个字母：“e”后面跟“s”共 {es} 次（{corpus["newest"]} + {corpus["widest"]}）。没有哪一对更多。'), pick)
    sc.change(bi(f'So glue them into “es”. Count again: “es” then “t”, also {est} times. Glue again: “est”.',
                 f'于是粘成“es”。再数一遍：“es”后面跟“t”也有 {est} 次，再粘一次，得到“est”。'),
              {**glue('newest', 'est', YELLOW), **glue('widest', 'est', YELLOW)})
    s4 = {**glue('low', 'low', YELLOW), **glue('lower', 'low', YELLOW)}
    s4.update({k: v for w in ('newest', 'widest') for k, v in glue(w, 'est', TEAL).items()})
    sc.change(bi(f'Keep going: “l” with “o”, then “lo” with “w”, each {low} times ({corpus["low"]} + {corpus["lower"]}). Now “low” is one piece.',
                 f'继续：“l”和“o”，再是“lo”和“w”，都出现 {low} 次（{corpus["low"]} + {corpus["lower"]}）。“low”也成了一个片段。'), s4)
    s5 = show('lowest')
    for part in ('low', 'est'):
        for k, v in glue('lowest', part, YELLOW).items():
            s5[k] = {**s5.get(k, {}), **v}
    s5.update({k: v for w in ('low', 'lower') for k, v in glue(w, 'low', TEAL).items()})
    sc.change(bi('Here comes “lowest”, a word that was not in the text. It splits into two known pieces: “low” and “est”.',
                 '来了一个文本里没有的词“lowest”。它正好切成两个认识的片段：“low”和“est”。'), s5)
    s6 = {'take-box': {'o': 1}, 'take-txt': {'o': 1}}
    for part in ('low', 'est'):
        s6.update(glue('lowest', part, TEAL))
    sc.change(bi('That is BPE: glue the most frequent pair, count again, repeat. New words are read piece by piece.',
                 '这就是 BPE：把最常见的一对粘起来，重新数，再重复。遇到新词就一片一片地读。'), s6)
    return sc


print(json.dumps({'letters-glued-into-pieces': scene().write(OUT, 'letters-glued-into-pieces')}))
