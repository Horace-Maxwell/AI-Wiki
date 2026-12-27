import { withReadyControls } from '../withReadyControls';
import { useEffect, useState } from 'react';
import {
  BookOpen,
  Boxes,
  ChartLine,
  ChevronRight,
  Cpu,
  Database,
  Download,
  Network,
  NotebookPen,
  Play,
  RefreshCw,
  TableProperties,
} from 'lucide-react';
import type { Locale } from '../../lib/types';
import { pythonSnapshot } from '../../lib/tiny-snapshot';
import { trainingNotebook } from '../../lib/training-notebook';
import { promptTokens } from '../../lib/tiny-gpt';
import {
  forward,
  parameters,
  corpora,
  WIDTH,
  HEADS,
  SIZE,
  type Measurement,
} from '../../lib/tiny-gpt';
import PythonCell from '../PythonCell';
import { Steps, useStep, StepLinks } from './StudioSteps';
import { useRun, type Experiment } from './train-state';
import { TrainPanel, GeneratePanel } from './TrainChart';
import { DataPanel, TokenPanel } from './TrainData';
import { MathLine } from './MathLine';
import { useTrainingLens } from './training-lens';
import { AttentionPanel, LossPanel, BackwardPanel } from './TrainMath';

const stages = [
  { id: 'data', icon: Database, en: 'Data', zh: '数据' },
  { id: 'tokens', icon: Boxes, en: 'Tokens', zh: '词元' },
  { id: 'attention', icon: Network, en: 'Attention', zh: '注意力' },
  { id: 'loss', icon: ChartLine, en: 'Loss', zh: '损失' },
  { id: 'backprop', icon: RefreshCw, en: 'Backprop', zh: '反向传播' },
  { id: 'train', icon: Cpu, en: 'Train', zh: '训练' },
  { id: 'generate', icon: Play, en: 'Generate', zh: '生成' },
];

function Reproduce({ locale, code, exp }: { locale: Locale; code: string; exp: Experiment }) {
  const zh = locale === 'zh';
  const [snapshot, freeze] = useState({
    source: code,
    name: zh ? '默认例子 · 40 步' : 'Default run · 40 steps',
    version: 0,
  });
  const [numbers, show] = useState(false);
  const { run, history, query } = exp;
  const [copyStatus, setStatus] = useState('');
  const usable = !!promptTokens(run.data, query);
  function notebook() {
    if (exp.remaining || !usable) return;
    try {
      const text = pythonSnapshot(code, run.data, query, run.rates);
      const book = trainingNotebook(text, locale);
      const target = URL.createObjectURL(
        new Blob([JSON.stringify(book, null, 1) + '\n'], {
          type: 'application/x-ipynb+json;charset=utf-8',
        }),
      );
      const link = document.createElement('a');
      link.href = target;
      link.download = `tiny-gpt-${locale}-step-${run.rates.length}.ipynb`;
      document.body.append(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(target), 30000);
      setStatus(
        zh
          ? `已生成第 ${run.rates.length} 步的笔记本，请查看下载记录。`
          : `Created the step ${run.rates.length} notebook. Check your downloads.`,
      );
    } catch {
      setStatus(
        zh
          ? '未能生成文件。可以先下载默认版，再替换第一格里的数据。'
          : 'Could not create the file. Download the starter and replace its first code cell’s data.',
      );
    }
  }
  function capture() {
    const text = pythonSnapshot(code, run.data, query, run.rates);
    freeze({
      source: text,
      name: zh ? `当前设置的副本 · ${run.model.steps} 步` : `Snapshot · ${run.model.steps} steps`,
      version: snapshot.version + 1,
    });
  }
  return (
    <section className="studio-code" id="python">
      <h2>{zh ? '用 Python 复算' : 'Try it in Python'}</h2>
      <div id="jupyter" className="train-notebook">
        <NotebookPen size={29} aria-hidden />
        <div>
          <h3>{zh ? '分七步跑通 Jupyter 笔记本' : 'Run the seven steps in Jupyter'}</h3>
          <p>
            {zh
              ? '用 Python 3 和 NumPy 逐格运行。先检查模型有没有偷看答案，再用微小扰动核对九张权重表的梯度。'
              : 'Run each cell with Python 3 and NumPy. Check whether the model can see a future word. Then verify one gradient in each of its nine weight tables.'}
          </p>
        </div>
        <div className="train-downloads">
          <a
            className="studio-action"
            href={`/${locale}/examples/tiny-gpt.ipynb`}
            download={`tiny-gpt-${locale}.ipynb`}
          >
            <Download size={17} aria-hidden />
            {zh ? '默认 40 步 · .ipynb' : '40-step starter · .ipynb'}
          </a>
          <button
            className="studio-action"
            type="button"
            data-book-download
            disabled={!!exp.remaining || !usable}
            aria-describedby="train-contents"
            onClick={notebook}
          >
            <Download size={17} aria-hidden />
            {zh
              ? `当前实验 · ${run.rates.length} 步`
              : `My run · ${run.rates.length} ${run.rates.length === 1 ? 'step' : 'steps'}`}
          </button>
        </div>
        <p id="train-contents">
          {zh
            ? '“当前实验”保留已应用的句子、提示词和学习率，可从初始权重重放。文件在本机生成，编辑器里的改动不会写入。'
            : 'My run saves the applied sentences, prompt and learning rates for replay from the seed. Your browser builds the file locally. Edits in the Python box stay out of it.'}
          {!usable && (zh ? ' 请先在生成页改好提示词。' : ' Fix the prompt in Generate first.')}
          {exp.remaining > 0 && (zh ? ' 暂停训练后可下载。' : ' Pause training to download.')}
        </p>
        <span role="status">{copyStatus}</span>
      </div>
      <div className="gpt-python">
        <div>
          <PythonCell standalone key={snapshot.version} code={snapshot.source} locale={locale} />
        </div>
        <aside className="studio-stack">
          <h3>{snapshot.name}</h3>
          <p>
            {zh
              ? '这份 NumPy 程序能独立训练同一个模型。用编辑器下方的按钮运行，或按 Ctrl / ⌘ + Enter。'
              : 'This NumPy program trains the same model independently. Press Run below the editor, or Ctrl / ⌘ + Enter.'}
          </p>
          <button className="studio-button" disabled={!!exp.remaining} onClick={capture}>
            {zh ? '用当前实验替换代码' : 'Replace code with this run'}
          </button>
          <small>
            {zh
              ? '这会覆盖编辑框里的改动。程序将从头重放数据和每一步的学习率。'
              : 'This overwrites editor changes. Python replays the data and every learning rate from scratch.'}
          </small>
          <a href="/examples/tiny-gpt.py" download className="studio-action">
            <Download size={18} />
            {zh ? '下载默认程序' : 'Download starter file'}
          </a>
          <button className="studio-action" aria-expanded={numbers} onClick={() => show(!numbers)}>
            <TableProperties size={18} />
            {zh ? '核对网页读数' : 'See the browser numbers'}
          </button>
          <a className="studio-action" href="#sources">
            <BookOpen size={18} />
            {zh ? '原论文和视频课' : 'Papers & video lessons'}
          </a>
        </aside>
      </div>
      {numbers && (
        <div className="studio-overflow">
          <table>
            <caption>{zh ? '浏览器模型的每步损失' : 'Loss after each browser update'}</caption>
            <thead>
              <tr>
                {(zh
                  ? ['步数', '学习率', '训练损失', '验证损失']
                  : ['Step', 'Rate', 'Training', 'Held out']
                ).map((c) => (
                  <th key={c}>{c}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {history.map((point) => (
                <tr key={point.step}>
                  <td>{point.step}</td>
                  <td>{run.rates[point.step - 1] ?? '—'}</td>
                  <td>{point.train.toFixed(6)}</td>
                  <td>{point.test.toFixed(6)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

function TrainGPT({
  locale,
  code,
  example,
}: {
  locale: Locale;
  code: string;
  example: Measurement[];
}) {
  const zh = locale === 'zh',
    sequence = useStep(stages, 5),
    exp = useRun();
  const { run, version } = exp;
  const { data, model, lines } = run;
  const selection = useTrainingLens(exp);
  const { sentence, pos, which } = selection;
  const [draft, edit] = useState(corpora[0]!);
  const [editing, mark] = useState(false);
  useEffect(() => {
    edit(lines);
    mark(false);
  }, [version, lines]);
  useEffect(() => {
    exp.pause();
  }, [sequence.index]);

  const trace = forward(model, sentence.slice(0, -1), sentence.slice(1));
  const props = { exp, zh, ...selection, trace, go: sequence.go };
  const { index, go } = sequence;
  return (
    <>
      <Steps sequence={sequence} locale={locale} />
      {exp.catMode && (
        <p className="studio-note" data-cats>
          {zh
            ? '这份实验从“a small cat”示例开始，和常规训练分开保存。'
            : 'This run starts from the “a small cat” example and saves separately in this tab.'}{' '}
          <a href={`/${locale}/explainers/train-gpt/`}>
            {zh ? '回到常规训练' : 'Return to the main trainer'}
          </a>
        </p>
      )}
      {editing && index !== 0 && (draft.test !== lines.test || draft.train !== lines.train) && (
        <p className="studio-note">
          {zh ? '你修改的句子还没有应用。' : 'Your sentence edits are still a draft.'}{' '}
          <button className="studio-action" onClick={() => go(0)}>
            {zh ? '回到数据' : 'Review data'}
          </button>
        </p>
      )}
      {index >= 1 && index <= 4 && (
        <div className="train-chain" data-held={selection.held}>
          <span>
            {selection.held ? (zh ? '验证句' : 'Held out') : zh ? '训练句' : 'Train'}{' '}
            {(selection.held ? which - data.train.length : which) + 1}
          </span>
          <span
            className="chain-prefix"
            role="group"
            aria-label={
              zh
                ? '选择读到哪个词，虚线框里的词还没读到'
                : 'Read through a token. Dashed words come later.'
            }
          >
            {sentence.slice(0, -1).map((id, i) => (
              <button
                key={i}
                type="button"
                aria-pressed={pos === i}
                data-future={i > pos}
                onClick={() => selection.setPos(i)}
                aria-label={
                  zh
                    ? `位置 ${i}，读到 ${data.vocab[id]}`
                    : `Read through position ${i}, ${data.vocab[id]}`
                }
              >
                {data.vocab[id]}
              </button>
            ))}
          </span>
          <span className="chain-target">
            {zh ? '预测目标' : 'Target'} · <b>{data.vocab[selection.target]}</b>
          </span>
          <small>
            {selection.held
              ? zh
                ? '只打分，更新时跳过'
                : 'Scored only · excluded from updates'
              : zh
                ? `本批第 ${selection.offset! + 1} 个预测`
                : `Prediction ${selection.offset! + 1} in the batch`}
          </small>
        </div>
      )}
      <section
        key={index + '-' + version}
        className="gpt-workspace"
        data-stage={stages[index]!.id}
        aria-label={stages[index]![locale]}
      >
        {index === 0 && (
          <DataPanel
            exp={exp}
            zh={zh}
            draft={draft}
            selection={selection}
            setDraft={(v) => {
              edit(v);
              mark(true);
            }}
          />
        )}
        {index === 1 && <TokenPanel {...props} />}
        {index === 2 && <AttentionPanel {...props} />}
        {index === 3 && <LossPanel {...props} />}
        {index === 4 && <BackwardPanel {...props} />}
        {index === 5 && (
          <TrainPanel
            exp={exp}
            zh={zh}
            example={example}
            inspect={(line, pos) => {
              selection.follow({ which: data.train.length + line, pos });
              go(3, true);
            }}
          />
        )}
        {index === 6 && <GeneratePanel exp={exp} zh={zh} />}
      </section>
      <StepLinks
        sequence={sequence}
        locale={locale}
        end={
          <a href={`/${locale}/explainers/kv-cache/?step=reuse`}>
            {zh ? '下一课 · KV 缓存' : 'Next · KV cache'}
            <ChevronRight size={18} />
          </a>
        }
      />
      <details className="studio-detail">
        <summary>
          {zh
            ? `拆开这个小 GPT 的 ${parameters(model)} 个参数`
            : `Where do all ${parameters(model)} parameters live?`}
        </summary>
        <p>
          {zh
            ? `它是只有一个解码块的语言模型。每个词元有 ${WIDTH} 个数，${HEADS} 个注意力头各读 ${SIZE} 个。每次最多读 9 个位置，含开头的 ↵。词元表和输出矩阵不共享权重。`
            : `This language model has one decoder block. Each token has ${WIDTH} numbers, split into ${HEADS} heads of ${SIZE}. The context holds nine positions including the opening ↵. The token table and output matrix have separate weights.`}
        </p>
        <MathLine
          zh={zh}
          label={
            zh
              ? '词表大小 V · 两张词表，位置，注意力，前馈'
              : 'Vocabulary size V · two word tables, positions, attention, feed-forward'
          }
          rule={String.raw`P=16V+72+4\cdot8^2+2\cdot8\cdot16`}
          value={String.raw`P=16\cdot ${data.vocab.length}+584=${parameters(model)}`}
        />
        <div className="studio-overflow">
          <table>
            <thead>
              <tr>
                <th>{zh ? '矩阵' : 'Matrix'}</th>
                <th>{zh ? '行 × 列' : 'Rows × columns'}</th>
                <th>{zh ? '参数' : 'Parameters'}</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(model.weights).map(([key, w], i) => (
                <tr key={key}>
                  <td>
                    {zh
                      ? ['词元', '位置', '查询', '键', '值', '混合', '扩展', '压缩', '输出'][i]
                      : key}
                  </td>
                  <td>
                    {w.rows} × {w.cols}
                  </td>
                  <td>{w.x.length}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p>
          {zh
            ? '为了看清每一项，模型只用空格分词、学得的位置向量、无增益的 RMS 缩放和 tanh 前馈层。没有偏置、随机丢弃或指令微调。它学的是短句的统计规律。'
            : 'For visibility we use whitespace tokens, learned positions, RMS scaling without a learned gain and a tanh feed-forward layer. We omit biases, dropout and instruction tuning. This experiment teaches the statistics of very short sentences.'}
        </p>
      </details>
      <Reproduce locale={locale} code={code} exp={exp} />
    </>
  );
}

export default withReadyControls(TrainGPT);
