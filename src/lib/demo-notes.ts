import {
  filterMail,
  filterTrial,
  gameTrial,
  noteTrial,
  queryTrial,
  rateTrial,
  recallTrial,
  returnTrial,
  sharedHeads,
  voteTrial,
  weightTrial,
  dotTrial,
  type CatTrace,
} from './demo-calculations';
import { formatBytes } from './kv-lab';
export function percent(n: number) {
  return (100 * n).toFixed(1) + '%';
}
export const digits = (v: number, places = 3) =>
  Number(v.toFixed(places)).toString().replace('-', '−');
export function demoNote(id: string, at: number, zh: boolean, cats: CatTrace) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  switch (id) {
    case 'train-gpt': {
      const start = percent(cats.epochs[0]!.sleeps),
        now = percent(cats.epochs[at]!.sleeps);
      return at
        ? t(
            `“sleeps” rose from ${start} to ${now}. Loss is the mean across all six training lines.`,
            `“sleeps”的概率从 ${start} 升至 ${now}。曲线画的是六个训练句子中所有预测位置的平均损失。`,
          )
        : t(
            `Before training, “sleeps” gets ${start}. Train once and check how much that changes.`,
            `训练之前，“sleeps”的概率是 ${start}。训练一步，看看它会变多少。`,
          );
    }
    case 'kv-cache': {
      const { heads, bytes } = sharedHeads(at);
      return t(
        `Eight query heads use ${heads} KV ${heads === 1 ? 'pair' : 'pairs'}. At 2,048 tokens, the K and V tensors alone occupy ${formatBytes(bytes)}.`,
        `8 个查询头用 ${heads} 组键值头。2,048 个词元，仅 K、V 张量就占 ${formatBytes(bytes)}。`,
      );
    }
    case 'code-review': {
      const { valid, width, dot } = dotTrial(at);
      return valid
        ? width
          ? t(
              `Both lists end together. What if only one list gets another item?`,
              `两个列表同时结束。如果只给其中一个列表加一个数呢？`,
            )
          : t(
              'Equal lengths can both be zero. The empty sum is 0.',
              '两个长度都可以是零，空和为 0。',
            )
        : t(
            `The bad version still returns ${dot}. Check the lengths before pairing entries.`,
            `错误版本仍然返回 ${dot}。先查长度，再把两个列表的元素配对。`,
          );
    }
    case 'transformer': {
      const { weights } = queryTrial(at);
      return t(
        `Key 2 gets ${percent(weights[1]!)} of the weight. Softmax normalizes the two scores after division by √2.`,
        `第 2 个键得到 ${percent(weights[1]!)} 的权重。两个分数先除以 √2，再用 softmax 归一化。`,
      );
    }
    case 'backpropagation': {
      const { old, next, after } = weightTrial(at);
      return [
        t(
          'Multiply the input by the first weight. Keep this intermediate value for the next layer.',
          '输入乘第一个权重。保留这个中间结果，下一层会用到它。',
        ),
        t(
          'Multiply again by 1.5. The target is 2, so the prediction falls short.',
          '再乘以 1.5。目标是 2，预测值偏低。',
        ),
        t(
          'Square the difference. This tells us how far off we were, but the square has lost the sign.',
          '差值平方。它能衡量误差大小，平方却把差值的正负号消掉了。',
        ),
        t(
          'The slope of the squared loss is twice the signed difference. Now we know which way to move the prediction.',
          '平方损失的斜率是带符号差值的两倍。现在知道预测值该往哪边调了。',
        ),
        t(
          `Multiply local slopes on the way back. A negative gradient (${old.dW1}) calls for a larger first weight.`,
          `反向沿途乘上局部斜率。梯度为负（${old.dW1}），应增大第一个权重。`,
        ),
        t(
          `Only the first weight changed, to ${next}. A step of size 0.05 cut loss from ${old.loss} to ${digits(after.loss, 4)}.`,
          `只改第一个权重，得到 ${next}。学习率为 0.05 时，损失从 ${old.loss} 降到 ${digits(after.loss, 4)}。`,
        ),
      ][at]!;
    }
    case 'convolution': {
      const { plus, minus, out } = filterTrial(at);
      return t(
        `Right column minus left gives ${plus} − ${minus} = ${out}. A zero would mean equal column totals.`,
        `右列总和减去左列总和，得到 ${plus} − ${minus} = ${out}。结果为 0 表示两列总和相等。`,
      );
    }
    case 'memory': {
      const { a, b } = recallTrial(at);
      return at
        ? t(
            `After ${at} ${at === 1 ? 'step' : 'steps'}, ${percent(a)} or ${percent(b)} remains. The same factor multiplies the gradient flowing back.`,
            `经过 ${at} 步，还剩 ${percent(a)} 或 ${percent(b)}。反向传递的梯度也会乘上相同的因子。`,
          )
        : t(
            'Both start at 1. Each quiet step multiplies the current memory by its keep factor.',
            '两条曲线都从 1 出发。每过一步没有新输入，记忆就乘以保留系数。',
          );
    }
    case 'classic': {
      const { blue, gold } = voteTrial(at);
      return t(
        `${blue > gold ? 'Blue' : 'Gold'} wins ${Math.max(blue, gold)} to ${Math.min(blue, gold)}. The query stays at (0, 0). Only the voting radius changes.`,
        `${blue > gold ? '蓝色' : '金色'}以 ${Math.max(blue, gold)} 比 ${Math.min(blue, gold)} 获胜。查询点一直在 (0, 0)，只有投票范围在变。`,
      );
    }
    case 'search': {
      const { value, count } = gameTrial(at);
      return t(
        `Minimax visited ${count} positions, counting repeats. With best play ${value === 0 ? 'this ends in a draw' : value === 1 ? 'X wins' : 'O wins'}.`,
        `极小极大搜索共访问 ${count} 个局面，重复局面也计数。双方都走最优棋，结果是${value === 0 ? '平局' : value === 1 ? 'X 获胜' : 'O 获胜'}。`,
      );
    }
    case 'rewards': {
      const { later, discount } = returnTrial(at);
      return t(
        `At γ = ${discount}, ten points two steps away are worth ${digits(later)} now. ${later < 4 ? 'Take the four.' : 'Waiting pays more.'}`,
        `γ = ${discount} 时，两步后的 10 分现在值 ${digits(later)} 分。${later < 4 ? '现在拿 4 分更划算。' : '等两步更划算。'}`,
      );
    }
    case 'generate':
      return t(
        'Each dot keeps its own fixed noise draw. Moving the slider changes the mix, so you can isolate the noise level.',
        '每个点都沿用第一次抽到的噪声。移动滑块只改变混合比例，方便单独观察噪声强度的影响。',
      );
    case 'retrieval': {
      const { hasEvidence } = noteTrial(at);
      return hasEvidence
        ? t(
            'The top page contains the answer. Try the delivery question with exactly the same menu.',
            '最高分页里有答案。保留这份菜单，再问问外送费。',
          )
        : t(
            'The price page wins again. The drink costs $4, but there is no evidence about delivery.',
            '价格页仍然第一。茶卖 4 元，外送费却没有写。',
          );
    }
    case 'chance': {
      const { flaggedSpam, falseAlarms } = filterMail(at);
      return t(
        `Look only at the ${flaggedSpam + falseAlarms} flagged messages. ${flaggedSpam} are spam, and ${falseAlarms} are false alarms.`,
        `只看标出的 ${flaggedSpam + falseAlarms} 封信，其中 ${flaggedSpam} 封是垃圾邮件，${falseAlarms} 封是误报。`,
      );
    }
    case 'optimizers': {
      const { a, b } = rateTrial(at);
      return at
        ? t(
            `With the large step x jumps to ${digits(b.x)}. Its magnitude grows by 4% each update. With the smaller step x is ${digits(a.x)}.`,
            `学习率大时，x 跳到 ${digits(b.x)}，绝对值每步增大 4%。较小的学习率让 x 走到 ${digits(a.x)}。`,
          )
        : t(
            'Both runs start at x = 2. The gradient is 2x. Which learning rate will jump too far?',
            '两次都从 x = 2 开始，梯度是 2x。哪个学习率会跨得太远？',
          );
    }
    default:
      throw new Error('Unknown explainer');
  }
}
