"""Create the explicit 012j writing contract once; never publish or overwrite."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PENDING = ROOT / 'editorial/pending-012'


def bi(en, zh):
    return dict(en=en, zh=zh)


def source(id, title, authors, url, year, en, zh, kind='paper'):
    return dict(id=id, title=title, authors=authors, url=url, year=year,
                kind=kind, accessed='2026-09-20', note=bi(en, zh))


def main():
    sources = {}
    rows = [
        ('tokens-bpe-acl2016', 'Neural Machine Translation of Rare Words with Subword Units', 'Rico Sennrich; Barry Haddow; Alexandra Birch', 'https://aclanthology.org/P16-1162.pdf', 2016,
         'Read section 3.2 and Algorithm 1; viewed PDF page 3. Character merges, word counts and boundaries; no translation benchmark reproduced.', '读3.2与算法1，实看PDF第3页；字符合并、词频和词界，未复现翻译基准。'),
        ('tokens-unigram-acl2018', 'Subword Regularization: Improving Neural Network Translation Models with Multiple Subword Candidates', 'Taku Kudo', 'https://aclanthology.org/P18-1007.pdf', 2018,
         'Read sections 3.1–3.4; viewed PDF pages 3–4, including equations 6–7, EM, vocabulary pruning and segmentation sampling. No NMT experiments reproduced.', '读3.1—3.4并实看PDF第3—4页：式6—7、EM、词表剪枝和分段采样；未复现机器翻译实验。'),
        ('tokens-sentencepiece-emnlp2018', 'SentencePiece: A simple and language independent subword tokenizer and detokenizer for Neural Text Processing', 'Taku Kudo; John Richardson', 'https://aclanthology.org/D18-2012.pdf', 2018,
         'Read section 2 and sections 3.1–3.4; viewed PDF pages 2–3. Normalized-text roundtrip, whitespace, IDs and the NFKC limitation in footnote 3; no throughput reproduction.', '读第2节与3.1—3.4，实看PDF第2—3页；正规化文本往返、空白、ID和脚注3的NFKC限制，未复现吞吐量。'),
        ('scaling-kaplan-2020-v1', 'Scaling Laws for Neural Language Models — arXiv v1', 'Jared Kaplan; Sam McCandlish; Tom Henighan; Tom B. Brown; Benjamin Chess; Rewon Child; Scott Gray; Alec Radford; Jeffrey Wu; Dario Amodei', 'https://arxiv.org/pdf/2001.08361v1', 2020,
         'Viewed PDF pages 3, 7 and 8: Figure 1, Table 1, sections 2.2–2.3 and 3.1–3.2. Empirical conditional curves, non-embedding counts and training setup; no LLM experiment reproduced.', '实看PDF第3、7、8页：图1、表1、2.2—2.3与3.1—3.2；条件经验曲线、非嵌入参数和训练设定，未复现大模型实验。'),
        ('scaling-hoffmann-2022-v1', 'Training Compute-Optimal Large Language Models — arXiv v1', 'Jordan Hoffmann; Sebastian Borgeaud; Arthur Mensch; Elena Buchatskaya; Trevor Cai; Eliza Rutherford; Diego de Las Casas; Lisa Anne Hendricks; Johannes Welbl; Aidan Clark; Tom Hennigan; Eric Noland; Katie Millican; George van den Driessche; Bogdan Damoc; Aurelia Guy; Simon Osindero; Karen Simonyan; Erich Elsen; Jack W. Rae; Oriol Vinyals; Laurent Sifre', 'https://arxiv.org/pdf/2203.15556v1', 2022,
         'Viewed PDF pages 3, 5 and 6: section 2 protocol comparison, sections 3.1–3.3, equations 2–3. Fits and schedule conditions, not a replication or independent attribution of all differences.', '实看PDF第3、5、6页：第2节协议比较、3.1—3.3与式2—3；拟合和调度条件，并非复现或独立归因全部差异。'),
        ('tokens-subword-nmt-fixed2024', 'subword-nmt: BPE application at fixed commit', 'Rico Sennrich and subword-nmt contributors', 'https://github.com/rsennrich/subword-nmt/blob/92d6139d07d30e12735a0af9e7f7f925ebe62c54/subword_nmt/apply_bpe.py', 2024,
         'Read encode lines 276–338 and README usage; rank selection, non-overlapping replacement and 0.1/0.2 boundary conventions. MIT license header inspected; no upstream code executed or copied.', '读encode的276—338行与README用法：按rank、非重叠替换及0.1/0.2词界约定；核看MIT许可开头，未执行或复制上游代码。', 'documentation'),
        ('tokens-sp-normalization-fixed2026', 'SentencePiece normalization and whitespace options at fixed commit', 'SentencePiece contributors', 'https://github.com/google/sentencepiece/blob/ffb8e6591873cfeb21e04b4f8dcfcc7a5c19c161/doc/normalization.md', 2026,
         'Read normalization documentation through whitespace handling, model proto lines 235–250 and README API/packaging sections. Apache 2.0 header inspected. Library 0.2.1 behavior checked separately; README performance and raw-losslessness claims not adopted.', '读正规化文档至空白处理、模型proto的235—250行及README接口/封装部分；核看Apache2许可开头，库0.2.1行为另行实测，不采纳README性能或原文无损的宽泛说法。', 'documentation'),
        ('tokens-sp-python021', 'SentencePiece 0.2.1 Python package', 'Taku Kudo and SentencePiece contributors', 'https://pypi.org/project/sentencepiece/0.2.1/', 2025,
         'Read Python API encoding, in-memory training and release date (2025-08-12). Installed the official CPython 3.12 macOS ARM64 wheel into the project environment; no source build.', '读Python编码、内存训练API及发布日期2025-08-12；项目环境安装官方CPython3.12 macOS ARM64 wheel，未从源码构建。', 'documentation'),
    ]
    for row in rows:
        obj=source(*row); sources[obj['id']]=obj
    configs = [
        ('tokenizer-bpe', 'bpe', 'BPE', 6,
         bi('BPE: learn merges, then obey their order', 'BPE：学习合并，再遵守顺序'),
         bi('Train character BPE, count overlapping pairs, and encode unseen words without relearning the rules.', '训练字符BPE，区分重叠计数与实际替换，并用固定规则编码新词。'),
         ['tokenization'], ['sentencepiece','tokenizer-unigram'], ['byte-pair encoding','BPE tokenizer','字节对编码'],
         [bi('Derive frequency-weighted pair counts and explain overlapping matches.', '推导词频加权的相邻对计数，解释重叠匹配。'),bi('Apply fixed merge ranks to held-out words and verify the word-boundary roundtrip.', '对新词应用固定合并顺序，并验证词界往返。'),bi('Separate character BPE from byte-level coverage and from probabilistic segmentation.', '区分字符BPE、字节级覆盖和概率分段。')],
         ['tokens-bpe-acl2016','tokens-subword-nmt-fixed2024','tokens-unigram-acl2018'],
         bi('How does a trained BPE tokenizer select the next applicable merge?', '训练好的BPE如何选择下一次可用合并？'),
         [bi('Use the earliest applicable rule in its saved merge order.', '使用保存的顺序中最早可用的规则。'),bi('Recount all pairs in the new document and retrain.', '重新统计新文档并训练。'),bi('Always take the longest dictionary entry.', '总是选择最长词表项。')],
         bi('Inference follows learned ranks; changing input frequency does not retrain the tokenizer.', '推理遵守已学rank；输入频率改变不等于重新训练。')),
        ('sentencepiece','sentencepiece_demo','SentencePiece',6,
         bi('SentencePiece: what survives the round trip?', 'SentencePiece：往返之后，什么留了下来？'),
         bi('Train real tokenizer models and inspect normalization, whitespace, unknown IDs and serialized model reuse.', '训练真实分词模型，检查正规化、空白、未知ID和序列化模型复用。'),
         ['tokenization','tokenizer-bpe'],['tokenizer-unigram','t5'],['SentencePiece tokenizer','SentencePiece分词器'],
         [bi('Trace raw text through normalization, segmentation and model-local IDs.', '追踪原文经过正规化、分段和模型内部ID的流程。'),bi('Test normalized-text recovery and identify unknown-character and whitespace losses.', '验证正规化文本恢复，识别未知字符与空白损失。'),bi('Package and reload a real trained model while keeping preprocessing settings fixed.', '封装并重新载入真实训练模型，保持预处理设置一致。')],
         ['tokens-sentencepiece-emnlp2018','tokens-sp-normalization-fixed2026','tokens-sp-python021'],
         bi('Does character_coverage=1.0 guarantee coverage of every Unicode character?', 'character_coverage=1.0保证覆盖全部Unicode字符吗？'),
         [bi('No; it concerns the observed training characters.', '不保证；它针对已观察到的训练字符。'),bi('Yes; it adds every Unicode code point.', '保证；它加入全部Unicode码点。'),bi('Only if the model uses Unigram.', '仅当模型使用Unigram。')],
         bi('An unseen character can still map to the unknown ID when byte fallback is disabled.', '未开启字节回退时，未见字符仍可能映射为未知ID。')),
        ('tokenizer-unigram','unigram','Unigram',7,
         bi('Unigram tokenization: sum the paths before choosing one', 'Unigram分词：先把路径加起来，再选一条'),
         bi('Compute segmentation marginals, Viterbi paths, expected counts and a complete small-vocabulary EM update.', '计算分段边缘量、Viterbi路径、期望计数和小词表EM更新。'),
         ['tokenization','expectation-maximization'],['tokenizer-bpe','sentencepiece'],['unigram language model tokenizer','subword regularization','子词正则化'],
         [bi('Distinguish a piece probability, a path score and a posterior over segmentations.', '区分词片概率、路径分数和分段后验。'),bi('Derive forward/backward expected counts and check a fixed-vocabulary EM step.', '推导前向后向期望计数，验证固定词表EM步骤。'),bi('Compare maximum-path decoding with tempered sampling and explain pruning constraints.', '比较最大路径解码与温度化采样，解释剪枝约束。')],
         ['tokens-unigram-acl2018','tokens-sentencepiece-emnlp2018'],
         bi('For ab, path scores are 0.30 and 0.12. What is the posterior of the one-piece path?', 'ab两条路径分数为0.30和0.12，单词片路径后验是多少？'),
         [bi('5/7, after dividing by the total 0.42.', '5/7，除以总量0.42。'),bi('0.30, with no normalization.', '0.30，无需归一化。'),bi('1, because it is the best path.', '1，因为它是最佳路径。')],
         bi('A winning path can still have posterior below one because other valid segmentations retain mass.', '最佳路径也可能后验小于1，因为其他有效分段仍有质量。')),
        ('scaling-laws','scaling','Scaling',7,
         bi('Scaling laws: fit a curve without promising the future', '缩放定律：拟合曲线，不替未来打包票'),
         bi('Fit a synthetic loss curve with a floor, test withheld sizes, and expose a failed extrapolation after a regime change.', '拟合带下限的合成损失曲线，用留出规模检验，并展示条件变化后的外推失败。'),
         ['linear-regression','model-evaluation','next-token-prediction'],['compute-optimal-training','pretraining-objectives'],['neural scaling laws','power-law scaling','幂律缩放'],
         [bi('State the metric, units, tokenizer and controlled variables before comparing curves.', '比较曲线前说明指标、单位、分词器和控制变量。'),bi('Fit a nonnegative loss floor and check residuals on withheld sizes.', '拟合非负损失下限，并检查留出规模的残差。'),bi('Explain why changed schedules or evaluation conditions can invalidate extrapolation.', '解释调度或评估条件变化为何可能使外推失效。')],
         ['scaling-kaplan-2020-v1','scaling-hoffmann-2022-v1'],
         bi('If L=1.2+3N^(-0.5), what halves when N grows fourfold?', '若L=1.2+3N^(-0.5)，N增至四倍时什么减半？'),
         [bi('The excess L−1.2.', '超额损失L−1.2。'),bi('The total loss L.', '总损失L。'),bi('Every downstream error rate.', '每一种下游错误率。')],
         bi('The positive floor remains; a law for cross-entropy does not directly specify other metrics.', '正下限保留；交叉熵规律不能直接指定其他指标。')),
    ]
    settings={}
    for topic,module,cls,formulas,title,description,prereq,related,aliases,objectives,refs,q,opts,explanation in configs:
        settings[topic]=dict(module=module,testClass=cls,formulas=formulas,title=title,description=description,
                             kind='concept',level='intermediate' if topic in ['tokenizer-bpe','sentencepiece'] else 'advanced',
                             prerequisites=prereq,related=related,aliases=aliases,objectives=objectives,
                             sources=[sources[k] for k in refs],quiz=dict(question=q,options=opts,answer=0,explanation=explanation))
    ids={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
    for topic, spec in settings.items():
        assert topic in ids and set(spec['prerequisites']+spec['related']) <= ids, topic
    path=PENDING/'settings-012j.json'
    with path.open('x') as f:json.dump(settings,f,ensure_ascii=False,indent=2);f.write('\n')
    for topic in settings:(PENDING/'drafts-012j'/topic).mkdir(parents=True,exist_ok=False)
    print('Four contracts created, eight sources, no publication.')


if __name__=='__main__':main()
