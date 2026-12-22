"""Check "In plain words" files: python3 scripts/check-plain-words.py [file ...]. Without files: all jobs."""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'editorial/plain-words/out'
LESSONS = {p.stem for p in (ROOT / 'src/content/lessons/en').glob('*.mdx')}
NAMES = {
    line.split('|')[0]: line
    for line in (ROOT / 'src/data/catalogue.txt').read_text().splitlines()
    if line.count('|') >= 2
}
TOPICS = {p.stem for p in (ROOT / 'src/content/articles/en').glob('*.mdx')}
LIMIT = {'en': {'what': 45, 'like': 55, 'why': 35, 'means': 18}, 'zh': {'what': 80, 'like': 100, 'why': 60, 'means': 32}}
BANNED = {
    'en': r'\b(simply|just|obviously|basically|powerful|crucial|delve|in essence|think of it as|game.changer|leverage)\b',
    'zh': r'显然|其实|简单来说|至关重要|赋能|深入|强大|本质上|总而言之|不难看出',
}
# Rule 9 of the brief: words a 14-year-old does not know. Allowed only when they are in the topic's own name.
HARD = {
    'en': r'\b(encoders?|decoders?|affine|projections?|matri(?:x|ces)|eigen\w*|non-?linear\w*|linear (?:map|system|layer|transformation)s?|'
    r'(?:pre)?activations?|gradients?|derivatives?|supremum|hyperplanes?|logits?|latent|embeddings?|tokens?|sigmoid|tanh|relu|softmax|XOR|'
    r'exponentials?|logarithms?|convex|stochastic|heuristics?|posterior|likelihood|covariance|entropy|asymptotic\w*|tensors?|scalars?|'
    r'feed-?forward|backpropagat\w*|hyperparameters?|regulari[sz]\w*|parametri[sc]\w*|perturbations?|manifolds?|priors?|'
    r'quer(?:y|ies)|finite-precision|feedback rule|quadratic|objective|discreti[sz]\w*|modalit(?:y|ies)|autoregressive\w*|semantics?|'
    r'ablations?|orthogonal\w*|invariant|invariance|equivarian\w*|differentiable|tractable|intractable|optimi[sz]ers?|'
    r'variances?|estimators?|un-?normali[sz]ed|unsmoothed|inverse-probability|vectors?|held-out|distributions?|validation set|pretrain\w*|inference)\b',
    'zh': r'编码器|解码器|仿射|投影|矩阵|特征值|非线性|线性映射|激活|梯度|导数|上确界|超平面|对数几率|隐变量|潜在空间|隐空间|嵌入|词元|token|'
    r'sigmoid|tanh|ReLU|softmax|XOR|异或|指数和|对数|凸|随机梯度|启发式|后验|先验|似然|协方差|熵|渐近|张量|标量|前馈|反向传播|超参数|'
    r'正则化|参数化|扰动|流形|查询|有限精度|二次|目标函数|离散化|模态|自回归|语义|消融|正交|不变性|等变|可微|优化器|泛化|'
    r'方差|估计量|归一化|未平滑|向量|留出|概率分布|验证集|预训练',
}
HAN = re.compile(r'[\u3400-\u9fff]')


def size(text, lang):
    if lang == 'en':
        return len(text.split())
    # A Latin word or a number counts as one character.
    return len(re.findall(r'[A-Za-z0-9.%+\-]+|[^\sA-Za-z0-9]', text))


def check(path):
    problems = []
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        return [f'{path.name}: {error}'], 0
    job = ROOT / f'editorial/plain-words/jobs/{path.stem}.md'
    if job.exists():
        wanted = set(re.findall(r'^- `([a-z0-9-]+)`', job.read_text(), re.M))
        for topic in sorted(wanted - set(data)):
            problems.append(f'{topic}: missing')
        for topic in sorted(set(data) - wanted):
            problems.append(f'{topic}: not in this job')
    for topic, entry in data.items():
        say = lambda text: problems.append(f'{topic}: {text}')
        if topic not in TOPICS:
            say('unknown topic')
            continue
        if entry.get('lesson') is not None and entry['lesson'] not in LESSONS:
            say(f'unknown lesson {entry["lesson"]}')
        counts = []
        numbers = []
        name = NAMES.get(topic, '').lower()
        for lang in ('en', 'zh'):
            part = entry.get(lang) or {}
            if set(part) != {'what', 'like', 'why', 'words'}:
                say(f'{lang} needs exactly what, like, why, words')
                continue
            for key in ('what', 'like', 'why'):
                text = part[key]
                if not isinstance(text, str) or not text.strip():
                    say(f'{lang}.{key} is empty')
                    continue
                n = size(text, lang)
                if n > LIMIT[lang][key]:
                    say(f'{lang}.{key} has {n}, limit {LIMIT[lang][key]}')
                if re.search(r'[$\\`{}∑∏∫√∂∇≈≤≥→]|[α-ωΑ-Ω]', text):
                    say(f'{lang}.{key} has a formula sign')
                if re.search(BANNED[lang], text, re.I):
                    say(f'{lang}.{key} uses "{re.search(BANNED[lang], text, re.I).group()}"')
                hard = {m.group() for m in re.finditer(HARD[lang], text, re.I)}
                hard = sorted(h for h in hard if h.lower().rstrip('s') not in name)
                if hard:
                    say(f'{lang}.{key} has hard words, say what they do instead: {", ".join(hard)}')
                if '—' in text:
                    say(f'{lang}.{key} has a dash; use a full stop, comma or colon')
                if lang == 'en' and HAN.search(text):
                    say(f'en.{key} has Chinese characters')
                if lang == 'zh' and not HAN.search(text):
                    say(f'zh.{key} is not Chinese')
                if lang == 'zh' and re.search(r'[\u3400-\u9fff][,;:?!]|[\u3400-\u9fff]\.(\s|$)', text):
                    say(f'zh.{key} has half-width punctuation')
                if lang == 'en' and max(len(s.split()) for s in re.split(r'(?<=[.!?:;])\s', text)) > 28:
                    say(f'en.{key} has a sentence over 28 words')
            words = part['words']
            if not isinstance(words, list) or not 2 <= len(words) <= 4:
                say(f'{lang}.words needs 2 to 4 entries')
                continue
            counts.append(len(words))
            for word in words:
                if set(word) != {'term', 'means'} or not word['term'].strip() or not word['means'].strip():
                    say(f'{lang}.words: each needs term and means')
                    continue
                n = size(word['means'], lang)
                if n > LIMIT[lang]['means']:
                    say(f'{lang} "{word["term"]}" has {n}, limit {LIMIT[lang]["means"]}')
            numbers.append(sorted(re.findall(r'\d+(?:\.\d+)?', part['like'].replace(',', ''))))
        if len(counts) == 2 and counts[0] != counts[1]:
            say('en and zh explain a different number of words')
        if len(numbers) == 2 and numbers[0] != numbers[1]:
            say(f'numbers in "like" differ: en {numbers[0]}, zh {numbers[1]}')
    return [f'{path.name} {p}' for p in problems], len(data)


if __name__ == '__main__':
    paths = [pathlib.Path(a) for a in sys.argv[1:]] or sorted(OUT.glob('job-*.json'))
    total = 0
    bad = []
    for path in paths:
        problems, n = check(path)
        bad += problems
        total += n
    print('\n'.join(bad))
    print(f'{total} topics in {len(paths)} files, {len(bad)} problems')
    sys.exit(1 if bad else 0)
