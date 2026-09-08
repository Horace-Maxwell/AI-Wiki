"""One-time registration of the three reviewed 010z NLP manuscripts.

Run with --apply only after reviewing the manuscript and figure evidence.
Requires the exact checked draft bytes and existing self-contained formal tests.
Refuses already registered/frozen topics; never rerun to repair a publication.
No network, upstream code, timeline changes or automatic claim of browser QA.
"""
from pathlib import Path
import argparse, ast, hashlib, json, re, types

ROOT = Path(__file__).resolve().parents[1]
PENDING = ROOT / 'editorial/pending-010'
TOPICS = ['tokenization', 'stemming-lemmatization', 'ngram-models']

METHODS = {'tokenization': 'Codex single-AI-author technical check: pinned NLTK/Python boundary definitions, six paired equations, code-point/UTF8 offsets, actual gap reconstruction, weighted-DAG minimum recurrence and substring-copy complexity, declared-span F1, four explained exercises and computed SVGs. Independent short-string path enumeration; no universal segmentation or grapheme conformance. Production browser acceptance recorded separately.', 'stemming-lemmatization': 'Codex single-AI-author technical check: fixed1980 Porter rule block and pinned NLTK wrapper/variant scope; six paired equations, longest matching before condition, y/measure and all suffix stages, finite lexical candidates with unresolved POS ambiguity, four explained exercises and computed SVGs. Actual MDX matched42589 supported reference inputs,14 unsupported excluded. Not full-language morphology, upstream execution or human peer review.', 'ngram-models': 'Codex single-AI-author technical check: scoped SLP3 August19,2026 Markov/MLE/EOS/perplexity and pinned NLTK formulas; seven paired equations, MLE derivation, additive denominator, training-only vocabulary, one EOS per sentence, event-weighted log likelihood, true zeros versus underflow/exp overflow, four explained exercises and computed SVGs. Original four-sentence corpus; not real-language performance or human peer review.'}

CHECKS = {'tokenization': [{'en': 'Compared both languages: independent token/byte/code-point units, interval validity, gaps, complete input reconstruction, Unicode regex limitations, additive path objective and optimal-substructure proof, O(nL²) substring work, explicit gold and zero-denominator convention. Six equations and four explained exercises correspond.', 'zh': '逐节对照两语：词元/字节/码点单位、有效区间、间隙和完整重建、Unicode正则局限、可加路径目标及最优子结构证明、O(nL²)子串工作量、给定金标准和零分母约定；六公式与四解释习题对应。'}, {'en': 'Formal suite executes production MDX:15 independent prototype cases, original changed-cost exercise and6 publication checks. Includes exhaustive cut-pattern comparison, offsets, ties, invalid inputs and overflow; weighted costs and gold are supplied, not estimated corpus performance.', 'zh': '正式测试执行生产MDX：15项独立原型检查、改变代价的习题及6项出版检查，含穷举切分、偏移、平局、非法输入及溢出。代价与金标准明确给定，不是估计的语料性能。'}], 'stemming-lemmatization': [{'en': 'Compared both languages: key equivalence versus lexical candidates, original1980 variant, rule-defined consonants and measure, longest-match failure without shorter fallback, complete1a–5b stages, intermediate seate and final seat, POS ambiguity and missing lexicon entry, complexity, six equations and four explained exercises.', 'zh': '逐节对照两语：键等价与词典候选、原1980变体、规则定义的辅音及度量、最长匹配失败不回退、完整1a—5b、中间seate与最终seat、词性后的歧义及未收录、复杂度；六公式与四解释习题。'}, {'en': 'Formal suite embeds15 independent rule/lexicon cases plus original trace/measure checks and6 publication checks. Official pinned vocabulary final-stem comparison reran actual MDX:42589 supported matches,14 domain exclusions. Data consumed computationally, not manually read row by row; reference data not redistributed.', 'zh': '正式测试含15项独立规则/词典检查，另核轨迹/度量及6项出版检查。官方固定词表重新执行实际MDX：42589支持输入相符、14项域外。数据由程序比较，不声称手工逐行读完；不分发参考数据。'}], 'ngram-models': [{'en': 'Compared both languages: chain rule versus fixed-history assumption, constrained MLE derivation, conditional-count denominator, BOS outside target vocabulary and exactly one EOS, additive mass and finite-state stopping qualification, training-only UNK mapping, event-weighted perplexity, log versus numeric-zero distinction, complexity, seven equations and four explained exercises.', 'zh': '逐节对照两语：链式法则与有限历史假设、受约束MLE推导、条件计数分母、BOS不作目标且恰好一次EOS、加性质量及有限状态停止条件、训练限定UNK、事件加权困惑度、对数与数值零区别、复杂度；七公式及四解释习题。'}, {'en': 'Formal suite embeds17 independent count/score/generation cases plus hand probabilities/aggregation and6 publication checks. Four invented sentences,16 targets,V9; threshold2 changes3 targets and V6. Bigram recombination positive, unsmoothed trigram zero, all add-half scores finite. These are diagnostic inputs, not a held-out natural-language benchmark.', 'zh': '正式测试含17项独立计数/评分/生成检查，另核手算概率/汇总及6项出版检查。四句虚构语料、16目标、V9；阈值2改变3目标为V6。bigram重组为正、未平滑trigram为零、加半均有限；这是诊断输入，不是留出自然语言基准。'}]}

def sha(value):
    return hashlib.sha256(value).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def prepend(text, marker, rows):
    assert text.count(marker) == 1, marker
    return text.replace(marker, marker + '\n' + ''.join('  ' + row + '\n' for row in rows), 1)


def prepare():
    evidence = json.loads((PENDING / 'publication-input-010z.json').read_text())
    browser = json.loads((PENDING / 'figure-browser-validation-010z.json').read_text())
    assert evidence['status'] == 'passed' and evidence['totalTests'] == 68
    assert browser['status'] == 'passed' and len(browser['results']) == 18 and not browser['errors']
    for name, digest in evidence['files'].items():
        assert sha((ROOT / name).read_bytes()) == digest, ('Draft evidence stale', name)

    metadata = {t: json.loads((PENDING / t / 'metadata.json').read_text())[t] for t in TOPICS}
    containers = {name: json.loads((ROOT / 'src/data' / name).read_text())
                  for name in ['topic-guides.json', 'aliases.json', 'reviews.json']}
    for name, value in containers.items():
        assert not set(TOPICS) & value.keys(), ('Already registered', name)

    new = {}; changed = {}
    for topic in TOPICS:
        folder = PENDING / topic
        assert not (folder / 'sha256.json').exists(), 'Already frozen; use correction workflow'
        for locale in ['en', 'zh']:
            path = folder / f'{locale}.mdx'; text = path.read_text()
            match = re.match(r'^---\n(.*?)\n---\n', text, re.S); front = json.loads(match[1])
            assert front['review'] == 'written' and front['topic'] == topic and front['locale'] == locale
            front.update(review='checked', reviewedAt='2026-09-08', reviewMethod=METHODS[topic], reviewRecord=topic)
            body = ('---\n' + json.dumps(front, ensure_ascii=False) + '\n---\n' + text[match.end():]).encode()
            changed[path] = body
            new[ROOT / f'src/content/articles/{locale}/{topic}.mdx'] = body

        test = ROOT / f'tests/test_{topic.replace("-", "_")}_ml_articles.py'
        test_bytes = test.read_bytes(); ast.parse(test_bytes)
        code = re.search(r'```python\n(.*?)\n```', changed[folder / 'en.mdx'].decode(), re.S).group(1) + '\n'
        other = re.search(r'```python\n(.*?)\n```', changed[folder / 'zh.mdx'].decode(), re.S).group(1) + '\n'
        assert code == other
        module = types.ModuleType(topic); exec(compile(code, topic, 'exec'), module.__dict__)
        new[folder / 'example.py'] = code.encode()
        new[folder / 'example.stdout.txt'] = encoded(module.demo())
        new[folder / test.name] = test_bytes
        frozen = ['en.mdx', 'zh.mdx', 'metadata.json', 'example.py', 'example.stdout.txt', test.name]
        values = {name: changed.get(folder / name, new.get(folder / name)) for name in frozen}
        values['metadata.json'] = (folder / 'metadata.json').read_bytes()
        new[folder / 'sha256.json'] = encoded({name: sha(value) for name, value in values.items()})
        meta = metadata[topic]
        containers['topic-guides.json'][topic] = {'level': 'intermediate', 'objectives': meta['objectives'], 'sources': [s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic] = meta['aliases']
        assets = sorted((ROOT / 'public/examples/nlp' / topic).glob('*'))
        assert {p.name for p in assets} == {'data.json', 'en.svg', 'en-mobile.svg', 'zh.svg', 'zh-mobile.svg'}
        checks = CHECKS[topic] + [{
            'en': 'Four original SVGs bind actual output and raw data. Final isolated bilingual, three-width/four-font validation passed and desktop/mobile screenshots were inspected. Full article acceptance is recorded separately. Single-AI-author technical check, not independent human review; no upstream code copied or executed.',
            'zh': '四张原创SVG绑定真实输出与原数据；最终隔离双语、三宽/四字体验证通过，实际查看桌面/手机截图。完整文章验收另记。单AI作者技术检查，不是独立人工审校；无上游代码复制或执行。'}]
        containers['reviews.json'][topic] = {
            'topic': topic, 'reviewedAt': '2026-09-08', 'reviewer': 'Codex', 'kind': 'ai-technical-check',
            'sourceChecks': [{'source': s['id'], 'locator': s['note']['en']} for s in meta['sources']],
            'checks': checks, 'files': {lang: sha(changed[folder / f'{lang}.mdx']) for lang in ['en', 'zh']},
            'dependencies': {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in assets},
        }

    for filename, value in containers.items():
        changed[ROOT / 'src/data' / filename] = encoded(value)
    sources = ROOT / 'src/data/sources.ts'; source_text = sources.read_text(); rows = []; seen = set()
    for meta in metadata.values():
        for s in meta['sources']:
            if s['id'] in meta.get('reusedSourceIds', []):
                assert s['id'] == 'ir-naive-bayes' and json.dumps(s['id']) in source_text
                continue
            assert s['id'] not in seen and json.dumps(s['id']) not in source_text, s['id']
            seen.add(s['id'])
            values = [json.dumps(s[k], ensure_ascii=False) if k in s else 'undefined' for k in ['id','title','authors','url','kind','year','accessed','note']]
            rows.append('[' + ', '.join(values) + '],')
    assert len(rows) == 8
    changed[sources] = prepend(source_text, 'const rows: Row[] = [', rows).encode()
    quiz = ROOT / 'src/data/checks.ts'
    changed[quiz] = prepend(quiz.read_text(), 'export const checks: Record<string, KnowledgeCheck> = {',
        [json.dumps(t) + ': ' + json.dumps(m['quiz'], ensure_ascii=False) + ',' for t, m in metadata.items()]).encode()
    relationships = ROOT / 'src/data/relationships.ts'; original = relationships.read_text()
    text = prepend(original, 'export const prerequisites: Record<string, string[]> = {',
        [json.dumps(t) + ': ' + json.dumps(m['prerequisites']) + ',' for t, m in metadata.items()])
    pairs = []; seen = set()
    for topic, meta in metadata.items():
        for other in meta['related']:
            key = tuple(sorted((topic, other)))
            if key not in seen and json.dumps([topic, other]) not in original and json.dumps([other, topic]) not in original:
                pairs.append(json.dumps([topic, other]) + ','); seen.add(key)
    changed[relationships] = prepend(text, 'export const relatedPairs: [string, string][] = [', pairs).encode()
    for path in new:
        assert not path.exists(), ('Refusing to overwrite', path)
    return new, changed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    new, changed = prepare()
    if args.apply:
        for path, data in new.items():
            with path.open('xb') as out:
                out.write(data)
        for path, data in changed.items():
            path.write_bytes(data)
        print('Registered three bilingual NLP topics, froze six files each and added eight scoped sources. Production tests/browser/build still required.')
    else:
        print(f'Prepared {len(new)} new files and {len(changed)} explicit updates; no files written. Use --apply after review.')
