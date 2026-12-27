import { withReadyControls } from '../withReadyControls';
import { BookOpen, Box, CheckCheck, GitFork, Layers, Network, ScanLine } from 'lucide-react';
import type { Locale } from '../../lib/types';
import { Steps, useStep, StepLinks } from './StudioSteps';
import { HeadPanel } from './KVHeads';
import { PagesPanel } from './KVPages';
import { ReusePanel } from './KVReuse';
import { LongPanel } from './KVLong';
import { CompressPanel } from './KVCompress';
import PythonCell from '../PythonCell';

const tabs = [
  { id: 'reuse', icon: CheckCheck, en: 'Reuse', zh: '复用' },
  { id: 'heads', icon: Network, en: 'Share heads', zh: '共享键值头' },
  { id: 'pages', icon: Layers, en: 'Allocate pages', zh: '分页分配' },
  { id: 'compress', icon: Box, en: 'Compress', zh: '压缩' },
  { id: 'long', icon: ScanLine, en: 'Long context', zh: '长上下文' },
];
const reading = [
  {
    en: 'In causal attention, later tokens cannot change the representations of an earlier prefix. Shazeer’s 2019 paper walks through an incremental decoder. Its new query still reads the growing K and V arrays, so memory traffic can matter even after caching.',
    zh: '因果注意力让旧位置看不到后文。Shazeer 在 2019 年的论文里逐步写出了增量解码过程。即使有缓存，新查询照样要读取不断增长的 K 和 V，内存传输仍可能成为瓶颈。',
    sources: [
      ['https://arxiv.org/pdf/1911.02150#page=3', 'Shazeer · Multi-Query Attention (2019), §2.3'],
      ['https://arxiv.org/pdf/1706.03762#page=5', 'Vaswani et al. (2017), §3.2.3'],
    ],
    links: [
      ['kv-cache', 'KV cache', 'KV 缓存'],
      ['causal-masking', 'Causal masking', '因果掩码'],
      ['memory-bandwidth', 'Memory bandwidth', '内存带宽'],
    ],
    code: `# Count projected positions when reading one token at a time.
# 每次多读一个词元，数一数需要投影多少个位置。
n = 6
full = sum(range(1, n + 1))
cached = n
print(full, cached)
# The new query still reads all keys at each step.
# 每一步，新查询仍要读到目前为止的全部键。
print(sum(range(1, n + 1)))`,
  },
  {
    en: 'Multi-head attention (MHA) keeps one KV pair per query head. Multi-query attention (MQA) shares a single pair. In between, grouped-query attention (GQA) gives each group its own pair. Ainslie and colleagues adapted T5-XXL checkpoints with 5% of the original pretraining budget. In Table 1, GQA-8 and MHA-XXL both scored 28.4 BLEU on WMT. The timing study used eight TPU v4 chips, greedy decoding and model-specific parallelism. Our eight queries illustrate the grouping rule. GQA-8 in the paper means eight KV groups.',
    zh: '多头注意力（MHA）让每个查询头各有一组键值。多查询注意力（MQA）只留一组。分组查询注意力（GQA）把查询头分组，每组共用一对。Ainslie 等人用原预训练预算的 5% 适配 T5-XXL 检查点。表 1 中，GQA-8 和 MHA-XXL 在 WMT 上都得到 28.4 BLEU。计时用 8 枚 TPU v4 芯片，采用贪心解码，并分别优化并行方式。图上有 8 个查询头，论文里的 GQA-8 则指 8 组键值。',
    sources: [
      [
        'https://aclanthology.org/2023.emnlp-main.298.pdf#page=2',
        'Ainslie et al. · GQA (2023), Fig. 2, Table 1',
      ],
      ['https://arxiv.org/pdf/1911.02150', 'Shazeer · Multi-Query Attention (2019)'],
    ],
    links: [
      ['multihead-attention', 'Multi-head attention', '多头注意力'],
      ['multiquery-attention', 'Multi-query attention', '多查询注意力'],
      ['grouped-query-attention', 'Grouped-query attention', '分组查询注意力'],
    ],
    code: `# Try 1, 2, 4 or 8 KV heads. 试试 1、2、4 或 8 个键值头。
queries, heads = 8, 2
tokens, layers, width, item_bytes = 32768, 8, 64, 2
assert queries % heads == 0
print([1 + i * heads // queries for i in range(queries)])
size = 2 * tokens * layers * heads * width * item_bytes
print(size / 1024**2, "MiB")`,
  },
  {
    en: 'PagedAttention lets consecutive logical blocks live in separate physical locations. A block table records the mapping. Kwon and colleagues describe how vLLM shares blocks during parallel sampling and copies a shared tail only when a write would affect another sequence. Page allocation changes how much space sits idle. The number of entries needed by an individual attention head stays the same.',
    zh: 'PagedAttention 允许逻辑上连续的块分散在不同的物理位置，用块表记录映射。Kwon 等人描述了 vLLM 如何在并行采样时共享块。只有写入会影响另一条序列时，才复制共用的尾块。分页改变的是闲置空间，每个注意力头要保存的元素数没有因此减少。',
    sources: [
      ['https://arxiv.org/pdf/2309.06180#page=7', 'Kwon et al. · PagedAttention (2023), §4.4'],
    ],
    links: [
      ['continuous-batching', 'Continuous batching', '连续批处理'],
      ['model-serving', 'Model serving', '模型服务'],
      ['inference-latency', 'Inference latency', '推理延迟'],
    ],
    code: `# A single request before sharing. 先看一条尚未共享的请求。
tokens = 6
for size in (2, 4, 8):
    pages = (tokens + size - 1) // size
    unused = pages * size - tokens
    print(size, pages, unused)`,
  },
  {
    en: 'DeepSeek-V2 learns a joint low-rank representation for key and value content. It caches the short vector plus a separate positional key. DeepSeek-V3 keeps this design. KIVI takes another route and stores codes at reduced precision. It groups keys by channel and values by token, retaining a full-precision residual. The examples isolate two pieces of math. They cannot predict the quality of a trained model.',
    zh: 'DeepSeek-V2 为键和值的内容学习一份低秩表示，缓存短向量以及一条单独的位置键。DeepSeek-V3 延续了这个设计。KIVI 选择降低存储精度，对键按通道分组，对值按词元分组，另留一段全精度数据。这里的两个小实验各自拆出一段数学过程，模型质量还要单独评测。',
    sources: [
      ['https://arxiv.org/pdf/2405.04434#page=7', 'DeepSeek-V2 (2024), §§2.1.2–4 & App. C'],
      ['https://arxiv.org/pdf/2412.19437#page=8', 'DeepSeek-V3 (2024), §2.1.1'],
      ['https://arxiv.org/pdf/2402.02750#page=2', 'Liu et al. · KIVI (2024), §§1, 3'],
    ],
    links: [
      ['rotary-embeddings', 'Rotary position', '旋转位置编码'],
      ['quantization', 'Quantization', '量化'],
    ],
    code: `import numpy as np
q = np.array([1, -0.5, 0.25, 2])
U = np.array([[1, 2], [0, 1], [1, -1], [0.5, 0.5]])
c = np.array([1, -0.5])
print(q @ (U @ c))
print((U.T @ q) @ c)`,
  },
  {
    en: 'DeepSeek-V4 uses different attention mechanisms at different depths. Flash opens with two sliding-window layers. Pro starts with two heavily compressed attention (HCA) layers. Both then interleave HCA with compressed sparse attention (CSA). The CSA indexer scores the compressed history to choose which entries reach the main attention calculation. The model still needs space for that history and for the indexer itself.',
    zh: 'DeepSeek-V4 在不同深度使用不同机制。Flash 的前两层只用滑动窗口，Pro 的前两层用重度压缩注意力（HCA）。此后两者都交错使用 HCA 与压缩稀疏注意力（CSA）。在 CSA 中，索引器给压缩后的历史打分，挑出送入主注意力的条目。被挑中的条目虽少，压缩历史和索引器本身仍要占用空间。',
    sources: [
      ['https://arxiv.org/pdf/2606.19348#page=9', 'DeepSeek-V4 (2026), §2.3, Figs. 3–4'],
      ['https://arxiv.org/pdf/2606.19348#page=24', 'DeepSeek-V4, §4.2.1, pp. 24–25'],
      ...['Flash', 'Pro'].map((name) => [
        'https://huggingface.co/deepseek-ai/DeepSeek-V4-' + name + '/blob/main/config.json',
        'DeepSeek-V4-' + name + ' · config.json',
      ]),
    ],
    links: [
      ['long-context', 'Long-context methods', '长上下文方法'],
      ['context-windows', 'Context windows', '上下文窗口'],
      ['kv-cache', 'The KV cache', 'KV 缓存'],
    ],
    code: `# One new query after a complete prefix. 新查询前有这么多词元。
prefix = 32768
assert prefix % 128 == 0
window = min(prefix + 1, 128)
for model, k in [("Flash", 512), ("Pro", 1024)]:
    pool = prefix // 4
    print(model, "CSA", pool, "→", min(k, pool), "+", window)
    print(model, "HCA", prefix // 128, "+", window)`,
  },
];

function KVLab({ locale }: { locale: Locale }) {
  const zh = locale === 'zh',
    sequence = useStep(tabs, 1),
    i = sequence.index;
  const lesson = reading[i]!;
  return (
    <div className="kv-lab">
      <Steps sequence={sequence} locale={locale} />
      {i === 0 ? (
        <ReusePanel zh={zh} />
      ) : i === 1 ? (
        <HeadPanel zh={zh} />
      ) : i === 2 ? (
        <PagesPanel zh={zh} />
      ) : i === 3 ? (
        <CompressPanel zh={zh} />
      ) : (
        <LongPanel zh={zh} />
      )}
      <StepLinks
        sequence={sequence}
        locale={locale}
        end={
          <a href={`/${locale}/papers/flashattention/`}>
            {zh ? '再看 FlashAttention' : 'Next · FlashAttention'} →
          </a>
        }
      />
      <section className="studio-split kv-study">
        <div className="studio-stack">
          <h2>{zh ? '这篇论文改变了什么？' : 'What changed in the paper?'}</h2>
          <p>{lesson[locale]}</p>
        </div>
        <aside className="studio-stack">
          <h3>
            <BookOpen size={20} />
            {zh ? '回到原文' : 'Read the original'}
          </h3>
          {lesson.sources.map(([href, title]) => (
            <a key={href} href={href} target="_blank" rel="noopener noreferrer">
              {title} ↗
            </a>
          ))}
        </aside>
      </section>
      <div className="studio-related">
        {lesson.links.map(([id, en, cn]) => (
          <a href={`/${locale}/wiki/${id}/`} key={id}>
            {zh ? cn : en}
          </a>
        ))}
      </div>
      <div className="studio-code">
        <h2>{zh ? '用 Python 核对例子' : 'Check the example in Python'}</h2>
        <PythonCell locale={locale} key={i} code={lesson.code} />
      </div>
      <a className="studio-action" href={`/${locale}/explainers/train-gpt/`}>
        <GitFork size={19} />
        {zh
          ? '回到训练，看看键和值从哪儿来'
          : 'Train a model to see where the keys and values come from'}
      </a>
    </div>
  );
}

export default withReadyControls(KVLab);
