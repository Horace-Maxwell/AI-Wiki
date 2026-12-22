import json, sys, math

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
d = article_ns('whisper')['demo']()
g = d['geometry']
seconds = g['window_samples'] // g['sample_rate']
slices, coded = g['mel_frames'], g['encoder_frames']
assert seconds == 30 and slices == 2 * coded
assert d['prefixes']['transcribe'][1:3] == ['<|zh|>', '<|transcribe|>'] and d['prefixes']['translate'][2] == '<|translate|>'

OUT = R / 'public' / 'anim' / 'whisper'


def scene():
    sc = Scene(bi('From a sound clip to written words', '从一段声音到文字'), h=326)
    sc.text('l1', 24, 22, bi(f'a {seconds}-second window of sound', f'{seconds} 秒长的声音窗口'), size=13, anchor='start', weight=700, o=0)
    sc.rect('win', 20, 32, 360, 46, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    for i in range(44):
        h = 4 + 30 * abs(math.sin(i * 0.9) * math.sin(i * 0.23)) if i < 22 else 2
        sc.rect(f'wv-{i}', 28 + i * 7.8, 55 - h / 2, 4, h, fill=TEAL, rx=2, o=0)
    sc.text('l2', 24, 108, bi(f'turned into {slices:,} thin slices', f'切成 {slices:,} 个细片'), size=13, anchor='start', weight=700, o=0)
    for i in range(30):
        sc.rect(f'sl-{i}', 22 + i * 12, 118, 9, 26, fill=BLUE, rx=2, o=0)
    sc.text('l3', 24, 172, bi(f'the listener (encoder): {coded:,} summaries', f'聆听部分（编码器）：{coded:,} 份摘要'), size=13, anchor='start', weight=700, o=0)
    for i in range(15):
        sc.rect(f'en-{i}', 22 + i * 24, 182, 20, 26, fill=PURPLE, rx=3, o=0)
    sc.text('l4', 24, 238, bi('the writer (decoder) first reads two orders', '书写部分（解码器）先读两条指令'), size=13, anchor='start', weight=700, o=0)
    for k, x in (('lang', 40), ('task', 210)):
        sc.rect(f'{k}-b', x, 248, 150, 32, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('lang-t', 115, 269, bi('speech is Chinese', '语音是中文'), size=14, weight=700, o=0)
    sc.text('task-t', 285, 269, bi('write it down', '照原样写下'), size=14, weight=700, o=0)
    sc.text('out', 200, 312, bi('output: 你好', '输出：你好'), size=17, weight=700, o=0)

    on = lambda p, n, **kw: {f'{p}-{i}': {'o': 1, **kw} for i in range(n)}
    wave_on = on('wv', 44)

    sc.change(bi(f'Whisper listens to {seconds} seconds at a time. A made-up clip says “你好”; silence fills the rest.',
                 f'Whisper 一次听 {seconds} 秒。虚构的录音里说了“你好”，其余用静音补齐。'),
              {'win': {'o': 1, 'stroke': YELLOW}, 'l1': {'o': 1, 'fill': YELLOW}, **wave_on})
    sc.change(bi('The sound is cut into very short slices, each noting how strong the low and high tones are.',
                 '声音被切成很短的细片，每片记下高低音各有多强。'),
              {'win': {'stroke': DIM}, 'l1': {'fill': WHITE}, 'l2': {'o': 1, 'fill': YELLOW}, **on('sl', 30, fill=YELLOW)})
    sc.change(bi('A first network, the encoder, listens to the slices and boils them down to half as many summaries.',
                 '第一个网络叫编码器，它听完细片，浓缩成数量减半的摘要。'),
              {'l2': {'fill': WHITE}, **on('sl', 30, fill=BLUE), 'l3': {'o': 1, 'fill': YELLOW}, **on('en', 15, fill=YELLOW)})
    sc.change(bi('A second network, the decoder, is told the language and the job before it writes anything.',
                 '第二个网络叫解码器。动笔前，先告诉它语言和任务。'),
              {'l3': {'fill': WHITE}, **on('en', 15, fill=PURPLE), 'l4': {'o': 1, 'fill': YELLOW},
               'lang-b': {'o': 1, 'stroke': YELLOW}, 'task-b': {'o': 1, 'stroke': YELLOW}, 'lang-t': {'o': 1}, 'task-t': {'o': 1}})
    sc.change(bi('Then it writes piece by piece, using the summaries and what it has written so far.',
                 '然后它一小段一小段地写，参考摘要和自己已经写下的内容。'),
              {'l4': {'fill': WHITE}, 'lang-b': {'stroke': DIM}, 'task-b': {'stroke': DIM}, 'out': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Change the job to “translate” and the same Chinese speech is written in English instead.',
                 '把任务改成“翻译”，同样的中文语音就写成英文。'),
              {'task-b': {'stroke': YELLOW}, 'task-t': {'text': bi('translate to English', '翻译成英文'), 'fill': YELLOW},
               'out': {'text': bi('output: hello', '输出：hello'), 'fill': YELLOW}})
    sc.change(bi('One model handles both jobs. It can still write fluent words that were never said, so check it.',
                 '一个模型能做两种任务。但它也可能写出流利却没人说过的话，要核对。'),
              {'task-b': {'stroke': DIM}, 'task-t': {'fill': WHITE}, 'out': {'fill': TEAL}})
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
