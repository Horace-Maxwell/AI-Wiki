import * as m from './demo-calculations';
import { free, minimax, play } from './search-lab';
import { countTargets } from './tiny-gpt';
import { aligned as rows, number as f, par, probability as p, matrix } from './worked';

const t = String.raw;
const line = (en: string, zh: string, rule: string, value: string) => ({ en, zh, rule, value });
export function weightExpression(at: number) {
  const { old, w, x, v, target, after } = m.weightTrial(at);
  return [
    line('Hidden value', '隐藏值', 'h=xw', t`h=${x}\cdot${w}=${old.h}`),
    line('Prediction', '预测值', t`\hat y=vh`, t`\hat y=${v}\cdot${old.h}=${old.out}`),
    line('Squared error', '平方误差', t`L=(\hat y-y)^2`, t`L=(${old.out}-${target})^2=${old.loss}`),
    line(
      'Slope at prediction',
      '预测值处的斜率',
      t`\frac{\partial L}{\partial\hat y}=2(\hat y-y)`,
      t`2(${old.out}-${target})=${old.dOut}`,
    ),
    line(
      'Slope at the first weight',
      '第一个权重处的斜率',
      t`\frac{\partial L}{\partial w}=\frac{\partial L}{\partial\hat y}\,v x`,
      t`${old.dOut}\cdot${v}\cdot${x}=${old.dW1}`,
    ),
    line(
      'Loss after one step',
      '更新后的损失',
      t`L'=(vxw'-y)^2`,
      t`L'=(${f(after.out)}-${target})^2=${f(after.loss)}`,
    ),
  ][at]!;
}
export function galleryMath(id: string, at: number, cats: m.CatTrace) {
  switch (id) {
    case 'train-gpt': {
      const row = cats.epochs[at]!,
        i = cats.data.vocab.indexOf('sleeps');
      const max = Math.max(...row.logits),
        scaled = Math.exp(row.logits[i]! - max);
      const denom = row.logits.reduce((s, l) => s + Math.exp(l - max), 0);
      return [
        line(
          'One token · sleeps',
          '单个词元 · sleeps',
          rows(t`m&=\max_j z_j`, t`p_i&=\frac{e^{z_i-m}}{\sum_j e^{z_j-m}}`),
          rows(
            t`z_i&\approx ${f(row.logits[i]!)}`,
            t`m&\approx ${f(max)}`,
            t`p_i&\approx\frac{${f(scaled)}}{${f(denom)}}`,
            t`&\approx ${p(row.sleeps)}`,
          ),
        ),
        line(
          'One token vs. all training targets',
          '这个词元与全部训练目标',
          rows(t`\ell_i&=-\ln p_i`, t`L&=\frac1N\sum_j\ell_j`),
          rows(
            t`\ell_i&\approx ${f(-Math.log(row.sleeps))}`,
            t`N&=${countTargets(cats.data.train)}`,
            t`L&\approx ${f(row.train)}`,
          ),
        ),
      ];
    }
    case 'kv-cache': {
      const r = m.sharedHeads(at);
      return [
        line(
          'K and V · eight layers · two bytes per element',
          'K 与 V · 8 层 · 每个数 2 字节',
          rows(t`B&=2T H_{\rm KV} L d b`, t`G&=H_{\rm Q}/H_{\rm KV}`),
          rows(
            t`T&=2048,\quad d=64`,
            t`H_{\rm KV}&=${r.heads}`,
            t`G&=8/${r.heads}=${8 / r.heads}`,
            t`B&=${r.bytes.toLocaleString('en-US').replaceAll(',', t`\,`)}`,
            t`&=${r.bytes / 2 ** 20}\ \mathrm{MiB}`,
          ),
        ),
      ];
    }
    case 'code-review': {
      const r = m.dotTrial(at);
      return [
        line(
          'How many pairs does zip see?',
          'zip 能看到多少对？',
          rows(t`k&=\min(|a|,|b|)`, t`s&=\sum_{i=1}^k a_i b_i`),
          rows(
            t`k&=\min(${r.a.length},${r.b.length})=${r.width}`,
            t`s&=${r.terms.length ? r.terms.join('+') : '0'}`,
            t`&=${r.dot}`,
          ),
        ),
        line(
          'Equal length required',
          '要求长度相同',
          t`|a|=|b|`,
          r.valid ? t`${r.a.length}=${r.b.length}` : t`${r.a.length}\ne ${r.b.length}`,
        ),
      ];
    }
    case 'transformer': {
      const a = m.queryTrial(at);
      return [
        line(
          'Scale both dot products',
          '对两个点积做缩放',
          rows(t`s_i&=\frac{q^\top k_i}{\sqrt2}`, t`a_2&=\frac{e^{s_2}}{e^{s_1}+e^{s_2}}`),
          rows(
            t`s_1&=\frac{${f(a.scores[0]!)}}{\sqrt2}`,
            t`s_2&=\frac{${f(a.scores[1]!)}}{\sqrt2}`,
            t`a_2&\approx ${p(a.weights[1]!)}`,
          ),
        ),
        line(
          'Mix the two values',
          '混合两个值向量',
          rows(t`o&=a_1v_1+a_2v_2`, t`a_1&=1-a_2`),
          rows(
            t`a_1&\approx ${p(a.weights[0]!)}`,
            t`o_x&=2a_1+a_2`,
            t`&\approx ${f(a.out[0]!)}`,
            t`o_y&=3a_2\approx ${f(a.out[1]!)}`,
          ),
        ),
      ];
    }
    case 'backpropagation': {
      const r = m.weightTrial(at);
      const a = weightExpression(at);
      return at === 5
        ? [
            line(
              'Move the first weight',
              '更新第一个权重',
              t`w'=w-\eta\frac{\partial L}{\partial w}`,
              rows(t`w'&=${r.w}-0.05\cdot ${par(r.old.dW1)}`, t`&=${r.next}`),
            ),
            a,
          ]
        : [a];
    }
    case 'convolution': {
      const r = m.filterTrial(at);
      return [
        line(
          `Window at row ${r.y + 1}, column ${r.x + 1}`,
          `窗口左上角在第 ${r.y + 1} 行第 ${r.x + 1} 列`,
          t`X=${matrix(r.cut)}`,
          t`K=${matrix(m.stencil)}`,
        ),
        line(
          'Right column minus left',
          '右列减左列',
          t`s=\sum_{i,j}K_{ij}X_{ij}`,
          rows(
            t`s&=(${r.cut.map((row) => row[2]).join('+')})`,
            t`&\quad-(${r.cut.map((row) => row[0]).join('+')})`,
            t`&=${r.plus}-${r.minus}=${r.out}`,
          ),
        ),
      ];
    }
    case 'memory': {
      const r = m.recallTrial(at);
      return [
        line(
          'Start from one pulse',
          '从一个脉冲开始',
          rows(t`h_t&=r h_{t-1}+x_t`, t`h_0&=1,\quad x_{t>0}=0`),
          rows(t`t&=${at}`, t`0.5^t&\approx ${f(r.a, 6)}`, t`0.9^t&\approx ${f(r.b, 6)}`),
        ),
      ];
    }
    case 'classic': {
      const r = m.voteTrial(at),
        b = r.neighbors[r.count - 1]!;
      return [
        line(
          'Farthest selected neighbour',
          '入选点中最远的一个',
          t`r_k=\sqrt{x_k^2+y_k^2}`,
          rows(
            t`k&=${r.count}`,
            t`r_k&=\sqrt{${par(b.x)}^2+${par(b.y)}^2}`,
            t`&\approx ${f(r.radius)}`,
          ),
        ),
        line(
          'Blue share of the vote',
          '蓝色票数占比',
          t`s=\frac{n_B}{n_B+n_G}`,
          t`s=\frac{${r.blue}}{${r.count}}\approx ${p(r.blue / r.count)}`,
        ),
      ];
    }
    case 'search': {
      const r = m.gameTrial(at);
      const options = free(r.board).map((i) => minimax(play(r.board, i)).value);
      return [
        line(
          'O replies · payoffs measured for X',
          '轮到 O · 按 X 的得分计算',
          t`V(s)=\min_a V(s_a)`,
          rows(t`V(s)&=\min(${options.join(',')})`, t`&=${r.value}`),
        ),
      ];
    }
    case 'rewards': {
      const r = m.returnTrial(at);
      return [
        line(
          'Immediate points or delayed return?',
          '立刻拿分还是等两步？',
          rows(t`G&=\sum_{i=0}^2\gamma^ir_i`, t`G_A&=4,\quad G_B=10\gamma^2`),
          rows(t`\gamma&=${r.discount}`, t`G_B&=10\cdot ${r.discount}^2`, t`&=${f(r.later)}`),
        ),
        line(
          'Discount where the two tie',
          '两者打平的折扣因子',
          t`10\gamma^2=4`,
          t`\gamma=\sqrt{0.4}\approx ${f(Math.sqrt(0.4))}`,
        ),
      ];
    }
    case 'generate': {
      const r = m.ringTrial(at),
        pt = r.points[0]!;
      return [
        line(
          'Keep one Gaussian draw',
          '固定一次高斯采样',
          rows(t`u&=t/12`, t`a&=\sqrt{1-u}`, t`b&=\sqrt u`),
          rows(t`t&=${at}`, t`a&\approx ${f(r.strength)}`, t`b&\approx ${f(r.noise)}`),
        ),
        line(
          'Gold point starts at (1.6, 0)',
          '金色点从 (1.6, 0) 出发',
          rows(t`x&=1.6a+b\epsilon_x`, t`y&=b\epsilon_y`),
          rows(
            t`\epsilon_x&\approx ${f(pt.nx)}`,
            t`\epsilon_y&\approx ${f(pt.ny)}`,
            t`x&\approx ${f(pt.x)}`,
            t`y&\approx ${f(pt.y)}`,
          ),
        ),
      ];
    }
    case 'retrieval': {
      const r = m.noteTrial(at),
        j = r.best!;
      return [
        line(
          'Highest dot product',
          '最高的点积',
          rows(t`s_j&=q^\top v_j`, t`j^*&=\arg\max_j s_j`),
          rows(
            t`q&=(${r.q.join(',')})`,
            t`v_{${j.i + 1}}&=(${j.v.join(',')})`,
            t`s_{${j.i + 1}}&=${j.terms.join('+')}=${j.score}`,
          ),
        ),
      ];
    }
    case 'chance': {
      const r = m.filterMail(at);
      return [
        line(
          'True and false positives among 1,000',
          '一千封邮件里的正确命中与误报',
          rows(t`T&=0.90 n_S`, t`F&=0.05(1000-n_S)`),
          rows(t`n_S&=${r.spam}`, t`T&=${r.flaggedSpam}`, t`F&=${r.falseAlarms}`),
        ),
        line(
          'Spam given a flag',
          '标记后是垃圾邮件的概率',
          t`P(S\mid +)=\frac{T}{T+F}`,
          t`\frac{${r.flaggedSpam}}{${r.falseAlarms + r.flaggedSpam}}\approx ${p(r.after)}`,
        ),
      ];
    }
    case 'optimizers': {
      const r = m.rateTrial(at);
      return [
        line(
          'An exact step for a square',
          '平方函数的更新',
          rows(t`L(x)&=x^2`, t`x_{t+1}&=(1-2\eta)x_t`, t`x_0&=2`),
          rows(
            t`t&=${at}`,
            t`x_t&=2(0.76)^t`,
            t`&\approx ${f(r.a.x)}`,
            t`L(x_t)&\approx ${f(r.a.loss)}`,
          ),
        ),
        line(
          'A step that flips the sign',
          '每步都改变符号',
          rows(t`\eta&=1.02`, t`1-2\eta&=-1.04`),
          rows(t`x_t&=2(-1.04)^t`, t`&\approx ${f(r.b.x)}`, t`L(x_t)&\approx ${f(r.b.loss)}`),
        ),
      ];
    }
    default:
      throw new Error('Unknown gallery demo');
  }
}
