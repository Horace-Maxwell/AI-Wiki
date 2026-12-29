import type { Locale } from './types';
import type { PaperDemo } from '../data/paper-experiments';
import { metrics } from './change-plot';
import { recoverPaper, sampleScores, sampleValues } from './paper-equations';
import type { PaperLabState } from './paper-lab-url';
import { shape } from './question-math';
import { traceValue } from './paper-trace';
import { studioSteps } from './paper-comparison';

export type ProgramSnapshot = {
  key: string;
  setting: string;
  code: string;
  labels: string[];
  names: readonly string[];
  values: number[];
  instruction?: string;
};

type Body = [names: [string, string, string, string], code: string];

// Match the two uniform draws in question-math.noisy before logarithm
// and cosine. Those last operations can differ by an ulp across engines.
// The integer state, plus a half, divided by 2^32 is exactly representable.
function draws(pixel: number) {
  let state = 1327;
  const draw = () => ((state = (1664525 * state + 1013904223) >>> 0) + 0.5) / 2 ** 32;
  for (let j = 0; j < pixel; j++) {
    draw();
    draw();
  }
  return [draw(), draw()] as const;
}

/** Literal numeric settings only. The Python evaluates the operation itself,
 * independently of the JavaScript results and the chart label rounding. */
function body(e: PaperDemo, { value, mode, focus }: PaperLabState, locale: Locale): Body {
  const t = (en: string, zh: string) => (locale === 'zh' ? zh : en);
  const note = (en: string, zh: string) => '# ' + t(en, zh);
  switch (e.kind) {
    case 'attention':
      return [
        ['score_4', 'weight', 'contribution', 'output'],
        `from math import exp
score_4 = ${value}
scores = [0.5, 1, -0.5, score_4]
values = [2, 4, -1, 8]
${note('Word 2 can see two positions under the causal mask.', '加因果遮罩后，词 2 能看到两个位置。')}
visible = ${mode === 0 ? 2 : 4}
word = ${focus + 1}
top = max(scores[:visible])
mass = [0.0] * 4
for j in range(visible):
    mass[j] = exp(scores[j] - top)
total = sum(mass)
weight = mass[word - 1] / total
contribution = weight * values[word - 1]
${note('Sum contributions across the row.', '把整行中各词的贡献加起来。')}
output = 0.0
for j in range(4):
    output += mass[j] / total * values[j]`,
      ];
    case 'gradient':
      return [
        ['w', 'u', 'slope_u', 'slope_w'],
        `w = ${value}
u = 2 * w
loss = u ** 2 + 3 * u
${note('Two uses of u contribute to one derivative.', '两条使用 u 的支路对导数各有一份贡献。')}
slope_u = 2 * u + 3
slope_w = slope_u * 2`,
      ];
    case 'adam':
      return [
        ['g', 'm', 'v', 'weight'],
        `from math import sqrt
g = ${value}
beta1, beta2 = 0.9, 0.999
${note('Both running averages start at zero.', '两个滑动平均都从零开始。')}
m = (1 - beta1) * g
v = (1 - beta2) * g ** 2
m_hat = m / (1 - beta1)
v_hat = v / (1 - beta2)
weight = 1 - 0.03 * m_hat / (sqrt(v_hat) + 1e-8)`,
      ];
    case 'residual':
      return [
        ['branch', 'shortcut', 'residual', 'before_activation'],
        `branch = ${value}
shortcut = 2
residual = branch
${note('Stop before applying the activation.', '算到激活函数之前为止。')}
before_activation = shortcut + residual`,
      ];
    case 'patch':
      return [
        ['side', 'patches', 'tokens', 'scores'],
        `side = ${2 ** value}
patches = (224 // side) ** 2
${note('Include one class token in both axes.', '两个轴都计入一个分类词元。')}
tokens = patches + 1
scores = tokens * tokens`,
      ];
    case 'contrast':
      return [
        ['angle', 'logit_a', 'logit_b', 'probability'],
        `from math import cos, radians, exp
angle = ${value}
label = ${focus}
${note('The three captions lie at 0°, 60° and 120°.', '三个描述的方向分别为 0°、60°、120°。')}
logit_a = 5 * cos(radians(angle))
logit_b = 5 * cos(radians(angle - 60))
logit_c = 5 * cos(radians(angle - 120))
mass = [exp(logit_a), exp(logit_b), exp(logit_c)]
probability = mass[label] / sum(mass)`,
      ];
    case 'bert':
      return [
        ['position', 'left', 'others', 'extra'],
        `position = ${value}
left = position - 1
others = 4 - 1
${note('Exclude the missing word itself in both counts.', '两种计数都排除被遮住的词本身。')}
extra = others - left`,
      ];
    case 'rag':
      return [
        ['percent_a', 'via_a', 'via_b', 'probability'],
        `percent_a = ${value}
a = percent_a / 100
${note('Both passages predict the same answer token.', '两个文段都在预测同一个答案词元。')}
via_a = a * 0.9
via_b = (1 - a) * 0.2
probability = via_a + via_b`,
      ];
    case 'lora':
      return [
        ['rank', 'entries_a', 'entries_b', 'trainable'],
        `rank = ${value}
entries_a = rank * 512
entries_b = 2048 * rank
${note('Count the trainable entries in both factors.', '把两个因子中可训练的元素相加。')}
trainable = entries_a + entries_b`,
      ];
    case 'rope':
      return [
        ['distance', 'degrees', 'key_x', 'dot'],
        `from math import sin, cos, radians
distance = ${value}
shift = ${mode}
${note('The query starts at (1, 0), the key at (0, 1).', '查询初始为 (1, 0)，键初始为 (0, 1)。')}
phi = radians(30 * shift)
degrees = 30 * (shift + distance)
theta = radians(degrees)
key_x = -sin(theta)
key_y = cos(theta)
dot = cos(phi) * key_x + sin(phi) * key_y`,
      ];
    case 'budget':
      return [
        ['parameters', 'budget', 'per_billion', 'tokens'],
        `parameters = ${value}
${note('N and D in billions, compute in units of 10¹⁸ FLOPs.', 'N 和 D 的单位为十亿，计算量单位为 10¹⁸ 次浮点运算。')}
budget = 768
per_billion = 6 * parameters
tokens = budget / per_billion`,
      ];
    case 'flash':
      return [
        ['width', 'blocks', 'partial', 'output'],
        `from math import exp, ceil
width = ${value}
selected = ${focus + 1}
scores = [${sampleScores.join(', ')}]
values = [${sampleValues.join(', ')}]
blocks = ceil(len(scores) / width)
high = scores[0]
mass, weighted = 0.0, 0.0
for block in range(blocks):
    begin = block * width
    end = min(begin + width, len(scores))
    new_high = max(high, max(scores[begin:end]))
    ${note('Rescale both old sums to the new maximum.', '按新的最大值同步调整两个旧的累计和。')}
    factor = exp(high - new_high)
    mass *= factor
    weighted *= factor
    high = new_high
    for i in range(begin, end):
        add = exp(scores[i] - high)
        mass += add
        weighted += add * values[i]
    if block + 1 == selected:
        partial = weighted / mass
output = weighted / mass`,
      ];
    case 'draft':
      return [
        ['percent_a', 'overlap_a', 'overlap_bc', 'acceptance'],
        `percent_a = ${value}
p = [0.5, 0.3, 0.2]
rest = (100 - percent_a) / 200
q = [percent_a / 100, rest, rest]
token = ${focus}
${note('Work in percentages for the two overlaps.', '两个重叠量都用百分数表示。')}
overlap_a = 100 * min(p[0], q[0])
overlap_bc = 100 * (min(p[1], q[1]) + min(p[2], q[2]))
acceptance = (overlap_a + overlap_bc) / 100
${note('If rejected, draw from the missing mass.', '被拒绝后，按缺失的概率质量重抽。')}
missing = max(0, p[token] - q[token])
correction = missing / (1 - acceptance) if acceptance < 1 else 0`,
      ];
    case 'dpo':
      return [
        ['change', 'scaled', 'preference', 'loss'],
        `from math import exp, log
change = ${value}
scaled = 0.2 * change
preference = 1 / (1 + exp(-scaled))
${note('Negative log probability of this one observed preference.', '只计算这一条已观测偏好的负对数概率。')}
loss = -log(preference)`,
      ];
    case 'paging':
      return [
        ['tokens', 'pages', 'allocated', 'unused'],
        `from math import ceil
tokens = ${value}
${note('Allocate whole pages of eight slots.', '整页分配，每页八个位置。')}
pages = ceil(tokens / 8)
allocated = pages * 8
unused = allocated - tokens`,
      ];
    case 'group':
      return [
        ['wins', 'mean', 'spread', 'largest'],
        `from math import sqrt
wins = ${value}
mean = wins / 8
spread = sqrt(mean * (1 - mean))
${note('Identical rewards give zero in this convention.', '按本例约定，奖励完全相同时返回零。')}
largest = 0
if spread > 0:
    positive = (1 - mean) / spread
    negative = -mean / spread
    largest = max(positive, abs(negative))`,
      ];
    case 'pass':
      return [
        ['draws', 'failures', 'minimum', 'chance'],
        `from math import comb
draws = ${value}
failures = 10 - 2
minimum = max(0, draws - failures)
${note('Count samples with no pass, without replacement.', '不放回抽样，数出一份都没通过的组合。')}
misses = comb(failures, draws)
chance = 1 - misses / comb(10, draws)`,
      ];
    case 'q':
      return [
        ['rate', 'target', 'correction', 'updated'],
        `rate = ${value}
old = 2
${note('Receive one now and discount the best next value.', '眼前得到一，再给下一步的最佳价值打折。')}
target = 1 + 0.9 * 4
correction = rate * (target - old)
updated = old + correction`,
      ];
    case 'ppo':
      return [
        ['ratio', 'raw', 'clipped', 'objective'],
        `ratio = ${value}
advantage = ${mode ? -1 : 1}
raw = ratio * advantage
clipped = min(1.2, max(0.8, ratio)) * advantage
${note('Compare after multiplying by the signed advantage.', '乘以带符号的优势之后再取较小值。')}
objective = min(raw, clipped)`,
      ];
    case 'graph':
      return [
        ['center', 'neighbors', 'self_loop', 'updated'],
        `from math import sqrt
center = ${value}
node = ${focus}
signal = [1, center, 0]
degree = [2, 3, 2]
neighbors = 0
${note('Only adjacent nodes send a message. Count the self-loop separately.', '只收相邻节点的消息，自环另算。')}
for j in range(3):
    if abs(node - j) == 1:
        neighbors += signal[j] / sqrt(degree[j] * degree[node])
self_loop = signal[node] / degree[node]
updated = neighbors + self_loop`,
      ];
    case 'diffuse': {
      const [u, v] = draws(focus);
      return [
        ['power', 'clean_part', 'noise_part', 'pixel'],
        `from math import sqrt, log, cos, pi
power = ${value}
clean = ${shape[focus]}
${note('Two uniform draws for this pixel. Keep them fixed as power changes.', '这个像素用了两个均匀随机数。改变噪声功率时，保留这两个数。')}
u, v = ${u}, ${v}
${note('Box–Muller gives one standard normal sample.', '用 Box–Muller 变换得到一个标准正态样本。')}
noise = sqrt(-2 * log(u)) * cos(2 * pi * v)
clean_part = sqrt(1 - power) * clean
noise_part = sqrt(power) * noise
pixel = clean_part + noise_part`,
      ];
    }
  }
}

/** Describe the very same run in plain text, a small editable program and
 * the four reference readouts. A state from a shared URL is validated first. */
export function studioProgram(e: PaperDemo, state: PaperLabState, locale: Locale): ProgramSnapshot {
  const safe = recoverPaper(e, state);
  const { value, mode, focus } = safe;
  const x = e.kind === 'patch' ? 2 ** value : value;
  const metric = metrics[e.kind];
  const first = studioSteps(e.kind, x, focus, mode);
  const [names, source] = body(e, safe, locale);
  const zh = locale === 'zh';
  const labels = [
    e.knob[locale],
    ...first.map((r) => r[Number(zh)] as string),
    metric.axis[Number(zh)]!,
  ];
  const values = [x, ...first.map((r) => r[2]), metric.read(value, mode, focus)];
  const t = (en: string, cn: string) => (zh ? cn : en);
  let context = '';
  switch (e.kind) {
    case 'attention':
      context = t(
        `Word ${focus + 1} · ${mode ? 'full' : 'masked'}`,
        `词 ${focus + 1} · ${mode ? '全句' : '有遮罩'}`,
      );
      break;
    case 'rope':
      context = t('Shift ', '平移 ') + mode;
      break;
    case 'contrast':
    case 'draft':
      context = 'ABC'[focus]!;
      break;
    case 'graph':
      context = t('Node ', '节点 ') + (focus + 1);
      break;
    case 'ppo':
      context = t('Advantage ', '优势 ') + (mode ? '−1' : '+1');
      break;
    case 'flash':
      context = t('Block ', '块 ') + (focus + 1);
      break;
    case 'diffuse':
      context = t(
        `Row ${1 + Math.floor(focus / 9)}, column ${1 + (focus % 9)}`,
        `第 ${1 + Math.floor(focus / 9)} 行，第 ${1 + (focus % 9)} 列`,
      );
      break;
  }
  const setting = [traceValue(x), context].filter(Boolean).join(' · ');
  const key = JSON.stringify([e.kind, value, mode, focus]);
  const note = t(
    'Use decimal probabilities. A value of 0.6 is 60%.',
    '代码使用小数表示概率。0.6 就是 60%。',
  );
  const fractional = metric.unit === 'probability';
  const code = [
    '# ' + labels[0] + ' · ' + setting,
    ...(fractional ? ['# ' + note] : []),
    source,
    '',
    ...names
      .slice(1)
      .flatMap((name, j) => [
        '# ' + (j + 1) + '. ' + labels[j + 1],
        `print("${name} =", format(${name}, ".12g"))`,
      ]),
  ].join('\n');
  return { key, setting, code, labels, names, values, instruction: fractional ? note : undefined };
}
