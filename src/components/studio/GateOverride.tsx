import { useState } from 'react';
import { run, type Item, type Step, type GateEdit } from '../../lib/memory-nets';
import { showFine } from '../../lib/lesson-math';
type Gate = GateEdit['gate'];
const value = (n: number) => showFine(n, 4);
const label: Record<Gate, [string, string]> = {
  keep: ['Keep', '保留'],
  write: ['Write', '写入'],
  reset: ['Reset', '重置'],
  show: ['Output', '输出'],
};
export default function GateOverride({
  items,
  steps,
  at,
  kind,
  unit,
  zh,
  target,
  pause,
}: {
  items: Item[];
  steps: Step[];
  at: number;
  kind: 'gru' | 'lstm';
  unit: number;
  zh: boolean;
  target: number[];
  pause: () => void;
}) {
  const [gate, select] = useState<Gate>('keep');
  const [edited, set] = useState<number>();
  const native = steps[at]!.parts[gate]![unit]!.out;
  const q = edited ?? native;
  const adjusted =
    edited === undefined ? steps : run(kind, items, { step: at, unit, gate, value: q });
  const end = steps.length - 1,
    mean = (a: Step[]) => a.reduce((s, r, i) => s + Math.abs(r.answer - target[i]!), 0) / a.length;
  const t = (en: string, cn: string) => (zh ? cn : en);
  const names: Gate[] = kind === 'gru' ? ['keep', 'reset'] : ['keep', 'write', 'show'];
  const info = {
    keep:
      kind === 'gru'
        ? t(
            'Set z to 1 to retain this unit’s old state. At 0 the proposal completely replaces it.',
            '把 z 设为 1 就会保留这个单元的旧状态。设为 0 会全部换成候选值。',
          )
        : t(
            'Set the forget gate to 0. It removes the direct carry from the old cell. The write gate can still add a new contribution.',
            '把遗忘门设为 0，旧记忆经直连通路带来的部分就消失了。写入门仍能添加新的部分。',
          ),
    write: t(
      'The input gate scales only the proposal. The old-state contribution stays the same at this step.',
      '输入门只缩放候选值。这一步的旧记忆贡献保持不变。',
    ),
    reset: t(
      'The reset gate scales the recurrent part of the proposal. The second path through z still carries old memory.',
      '重置门缩放候选值里的循环项。经 z 的另一条路径仍在传递旧记忆。',
    ),
    show: t(
      'Changing the output gate alters h while leaving c unchanged at this step. The next step uses h, so the effect can spread.',
      '输出门只改变这一步的 h，c 保持不变。下一步要用 h，影响可能继续传下去。',
    ),
  };
  const comparisons = [
    [t('Cell state', '本步记忆'), (s: Step[]) => s[at]!.memory[unit]!],
    [t('Exposed h', '输出 h'), (s: Step[]) => s[at]!.h[unit]!],
    [t('Answer here', '本步回答'), (s: Step[]) => s[at]!.answer],
    [t('Final answer', '末步回答'), (s: Step[]) => s[end]!.answer],
    [t('Mean absolute error', '平均绝对误差'), mean],
  ] as const;
  return (
    <section className="rec-edit">
      <div>
        <h2>{t('Override one gate for one step', '只改一步中的一个门')}</h2>
        <p>
          {kind.toUpperCase()} · {t('Step', '步')} {at + 1} · {t('Unit', '单元')} {unit + 1}
        </p>
        <div className="knob-choice" role="group" aria-label={t('Gate to override', '要修改的门')}>
          {names.map((n) => (
            <button
              type="button"
              key={n}
              aria-pressed={n === gate}
              onClick={() => {
                pause();
                select(n);
                set(undefined);
              }}
            >
              {label[n][zh ? 1 : 0]}
            </button>
          ))}
        </div>
        <p>{info[gate]}</p>
        <label>
          {t('Gate value', '门值')} <b>{value(q)}</b>
          <input
            type="range"
            min="0"
            max="1"
            step=".001"
            aria-label={t('Forced gate value', '指定门值')}
            value={q}
            onChange={(e) => {
              pause();
              set(+e.target.value);
            }}
          />
        </label>
        <div className="tx-examples">
          {[0, 1].map((v) => (
            <button
              key={v}
              type="button"
              aria-pressed={edited === v}
              onClick={() => {
                pause();
                set(v);
              }}
            >
              {t('Force', '设为')} {v}
            </button>
          ))}
          <button
            type="button"
            onClick={() => {
              pause();
              set(undefined);
            }}
          >
            {t('Restore', '恢复')} {value(native)}
          </button>
        </div>
      </div>
      <div className="rec-comparison">
        <table>
          <thead>
            <tr>
              <th>{t('Measure', '读数')}</th>
              <th>{t('Original', '原始')}</th>
              <th>{t('Edited', '改后')}</th>
            </tr>
          </thead>
          <tbody>
            {comparisons.map(([word, measure]) => (
              <tr key={word}>
                <th scope="row">{word}</th>
                <td>{value(measure(steps))}</td>
                <td data-changed={measure(steps) !== measure(adjusted)}>
                  {value(measure(adjusted))}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="tx-note">
          {t(
            'The table reruns every later step with the same weights and inputs. The original sequence above stays intact.',
            '表中用相同的权重和输入重新计算后续每一步。上图保留原始结果。',
          )}
        </p>
      </div>
    </section>
  );
}
