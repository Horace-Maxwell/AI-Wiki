import type { ExperimentKind } from '../data/paper-experiments';
import { sampleScores, sampleValues } from './paper-equations';
import * as lab from './paper-lab';
import { noisy, shape } from './question-math';

/** Two intermediate values in the selected Studio calculation. Each is a named,
 * measurable quantity. Step three is read from the experiment's plot.
 * These are explanations of the teaching models, never experimental data. */
type Quantity = [en: string, zh: string, value: number];
export function studioSteps(
  kind: ExperimentKind,
  x: number,
  focus: number,
  mode = 0,
): [Quantity, Quantity] {
  // x is always the quantity in the question (pixels rather than log₂ pixels for ViT).
  switch (kind) {
    case 'attention': {
      const row = lab.attentionRow(1, !!mode, x);
      return [
        [`Weight on word ${focus + 1}`, `词 ${focus + 1} 的权重`, row.weights[focus]!],
        [
          `Word ${focus + 1} contribution`,
          `词 ${focus + 1} 的贡献`,
          row.values[focus]! * row.weights[focus]!,
        ],
      ];
    }
    case 'gradient': {
      const u = 2 * x;
      return [
        ['Shared value u', '共享值 u', u],
        ['Slope at u', '对 u 的导数', 2 * u + 3],
      ];
    }
    case 'adam': {
      const { m, v } = lab.adamFirst(x);
      return [
        ['First moment', '一阶矩', m],
        ['Second moment', '二阶矩', v],
      ];
    }
    case 'residual':
      return [
        ['Shortcut', '捷径', 2],
        ['Residual branch', '残差支路', x],
      ];
    case 'patch': {
      const { count } = lab.patches(x);
      return [
        ['Image patches', '图像块数', count],
        ['With class token', '加分类词元后', count + 1],
      ];
    }
    case 'contrast': {
      const logits = lab.rankLabels(x).scores.map((s) => 5 * s);
      return [
        ['Label A logit', '标签 A 的分数', logits[0]!],
        ['Label B logit', '标签 B 的分数', logits[1]!],
      ];
    }
    case 'bert':
      return [
        ['Visible words to the left', '可见的左侧词数', x - 1],
        ['Other words in sentence', '句中其他词数', 3],
      ];
    case 'rag':
      return [
        ['Contribution of A', '文段 A 的贡献', (0.9 * x) / 100],
        ['Contribution of B', '文段 B 的贡献', (0.2 * (100 - x)) / 100],
      ];
    case 'lora': {
      const { from, to } = lab.lowRank(x);
      return [
        ['Entries in A', '矩阵 A 元素数', x * from],
        ['Entries in B', '矩阵 B 元素数', x * to],
      ];
    }
    case 'rope': {
      const { k } = lab.rope(x, mode);
      return [
        ['Key rotation (°)', '键的旋转角度（°）', 30 * (mode + x)],
        ['Rotated key x-coordinate', '旋转后键的横坐标', k[0]],
      ];
    }
    case 'budget': {
      const { flops } = lab.trainingBudget(x);
      return [
        ['Budget (10¹⁸ FLOPs)', '预算（10¹⁸ 次浮点运算）', flops / 1e18],
        ['Cost per billion tokens (10¹⁸)', '每十亿词元的成本（10¹⁸ 次）', 6 * x],
      ];
    }
    case 'flash': {
      const { stages } = lab.blockRead(sampleScores, sampleValues, x);
      return [
        ['Blocks read', '读取的块数', stages.length],
        [
          `Output through block ${focus + 1}`,
          `读完第 ${focus + 1} 块的输出`,
          stages[focus]!.output,
        ],
      ];
    }
    case 'draft': {
      const { common } = lab.draftAcceptance(x);
      return [
        ['Overlap on A (%)', 'A 的重叠量（%）', 100 * common[0]!],
        ['Overlap on B and C (%)', 'B 与 C 的重叠量之和（%）', 100 * (common[1]! + common[2]!)],
      ];
    }
    case 'dpo': {
      const scaled = 0.2 * x;
      return [
        ['Scaled log odds change', '缩放后的对数胜算变化', scaled],
        ['Preference probability', '偏好概率', 1 / (1 + Math.exp(-scaled))],
      ];
    }
    case 'paging': {
      const pages = Math.ceil(x / 8);
      return [
        ['Pages', '页数', pages],
        ['Allocated slots', '已分配位置数', 8 * pages],
      ];
    }
    case 'group': {
      const mean = x / 8;
      return [
        ['Mean reward', '平均奖励', mean],
        ['Standard deviation', '标准差', Math.sqrt(mean * (1 - mean))],
      ];
    }
    case 'pass':
      return [
        ['Available failures', '未通过的程序数', 8],
        ['Minimum passes drawn', '至少抽到的通过数', Math.max(0, x - 8)],
      ];
    case 'q': {
      const { old, target } = lab.valueUpdate(x);
      return [
        ['Target', '更新目标', target],
        ['Correction', '修正量', x * (target - old)],
      ];
    }
    case 'ppo': {
      const { direct, clipped } = lab.pairClip(x, mode ? -1 : 1);
      return [
        ['Unclipped term', '未裁剪项', direct],
        ['Clipped term', '裁剪项', clipped],
      ];
    }
    case 'graph': {
      const { original } = lab.graphStep(x);
      const degrees = [2, 3, 2];
      const neighbors = original.reduce(
        (sum, v, j) =>
          Math.abs(j - focus) === 1 ? sum + v / Math.sqrt(degrees[focus]! * degrees[j]!) : sum,
        0,
      );
      return [
        ['Neighbors together', '邻居贡献之和', neighbors],
        ['Self-loop contribution', '自环的贡献', original[focus]! / degrees[focus]!],
      ];
    }
    case 'diffuse':
      return [
        ['Clean contribution', '干净像素的贡献', Math.sqrt(1 - x) * shape[focus]!],
        ['Noise contribution', '噪声的贡献', Math.sqrt(x) * noisy(1)[focus]!],
      ];
  }
}
