"""One-time registration of the three reviewed 010y NLP manuscripts.

Run with --apply only after reviewing the manuscript and figure evidence.
Requires the exact checked draft bytes and existing self-contained formal tests.
Refuses already registered/frozen topics; never rerun to repair a publication.
No network, upstream code, timeline changes or automatic claim of browser QA.
"""
from pathlib import Path
import argparse, ast, hashlib, json, re, types

ROOT = Path(__file__).resolve().parents[1]
PENDING = ROOT / 'editorial/pending-010'
TOPICS = ['nlp-overview', 'linguistic-structure', 'text-normalization']

METHODS = {'nlp-overview': 'Codex single-AI-author technical check: scoped task, multinomial-model and diagnostic-evaluation sources; eight paired equations, finite representation ceiling, training-only probabilities, fixed-class metric denominators, original contrast/negation failures, four explained exercises and computed SVGs. Formal checks execute production MDX; full article browser acceptance recorded separately. Not human peer review or real-corpus performance evidence.', 'linguistic-structure': 'Codex single-AI-author technical check: scoped constituency, pinned UD features/dependencies, pinned model semantics and archived pragmatics; five paired equations, supplied trees/spans/heads, finite Number intersections, separation of annotation and meaning, four explained exercises and computed SVGs. Not a trained parser, exhaustive grammar, human peer review or full UD conformance. Production browser acceptance recorded separately.', 'text-normalization': 'Codex single-AI-author technical check: scoped Unicode forms, pinned Python interfaces and official15.0 conformance data; six paired equations, raw/key distinction, finite collision and label-preservation reasoning, case/space policy, offset and concatenation failures, four explained exercises and computed SVGs. Actual runtime Python3.12.4/UCD15.0.0; not a Unicode17 implementation, general aligner or human peer review. Production browser acceptance recorded separately.'}

CHECKS = {'nlp-overview': [{'en': 'Compared both manuscripts: task input/output and annotation contracts, expected-risk versus empirical evidence, chain-rule sequence factorization, deterministic representation ceiling, multinomial smoothing/log scores, fixed two-class F1 including absent labels, four explained exercises.', 'zh': '逐节核对两语：任务输入输出及标注约定、目标风险与经验结果、序列概率链式分解、确定表示上限、多项式平滑/对数分数、含缺席类别的固定双类别F1、四道解释习题。'}, {'en': 'Fifteen independent prototype tests are embedded in the standalone production suite, plus six publication checks. Hand probabilities, permutation invariance, exhaustive finite classifier ceiling, leakage boundaries, unknown words and denominator conventions.', 'zh': '15项原型检查嵌入独立生产测试，另有6项出版检查；手算概率、顺序不变性、穷举有限分类器上限、泄漏边界、未知词与分母约定。'}, {'en': '24 synthetic ASCII-English training rows, source-disjoint16-row conditions, unchanged fitted model and predefined policies. Bag contrast accuracy0.5 versus last-clause1; both negation accuracies0. Diagnostic data and a fixed source split do not establish real review understanding.', 'zh': '24条合成ASCII英语训练行，来源分离的每条件16条测试，固定拟合模型和预先声明政策；词袋转折0.5、末分句1，两者否定均0。诊断集合与给定来源划分不能证明真实评论理解。'}], 'linguistic-structure': [{'en': 'Compared both manuscripts: morphology versus finite lexicon lookup, missing versus empty feature domains, constituent grouping and half-open spans, basic head-tree root/cycle conditions, model-relative predicates and contextual reference. Five paired equations and four explained exercises.', 'zh': '逐节核对两语：形态与有限词表查找、缺省与空特征域、成分分组及半开跨度、基本中心词树的根/环约束、模型相对谓词和上下文指称；五个对应公式和四道解释习题。'}, {'en': 'Fourteen structural/feature tests are embedded in the production suite plus six publication checks. Two supplied seven-token analyses, six word edges each, actual depths2/3, larger NP only in noun attachment, invalid heads/cycles, feature conflicts and unsupported language scope.', 'zh': '14项结构/特征检查嵌入生产测试，另有6项出版检查；两种给定七词元分析、各六条词间边、实际深度2/3、更大NP只在名词附着、非法中心词/环、特征冲突及不支持的语言范围。'}, {'en': 'No CFG rule validation, trained parsing, universal English agreement or automatic instrument/ownership interpretation. The semantics relation is an original thought experiment; archived pragmatics is a scholarly overview, not an executed reference resolver.', 'zh': '不检查CFG产生式，不训练解析器，不主张普遍英语一致规则，不自动解释工具或拥有关系。语义关系是原创思想实验，语用存档是学术概览，不是已执行的指称消解器。'}], 'text-normalization': [{'en': 'Compared both manuscripts: canonical/compatibility keys, idempotence without task suitability, induced key equivalence and finite label recoverability, collision denominator excluding duplicated raw rows, declared extra policy and offset-coordinate distinction. Six paired equations, four explained exercises.', 'zh': '逐节核对两语：规范/兼容键、幂等不等于任务适用、键诱导等价和有限标签可恢复条件、排除重复原行的碰撞分母、额外政策及偏移坐标区别；六个对应公式和四道解释习题。'}, {'en': 'Fifteen core/policy tests are embedded in production suite plus six publication checks. Unicode form table, composition exclusion/Hangul, casefold renormalization, invalid inputs, raw trace, fragment boundaries and the moved[7,11)→[8,12) span; distinct18 strings produce17/13/11 keys.', 'zh': '15项核心/政策检查嵌入生产测试，另有6项出版检查；四形式表、组合排除/韩文、casefold后再规范化、非法输入、原文记录、片段边界及[7,11)→[8,12)跨度；18原串得到17/13/11键。'}, {'en': 'Actual MDX unicode_form passed1,460,240 official15.0 equalities under Python3.12.4/UCD15.0.0. This does not cover the extra policy, arbitrary-sequence proof, Unicode17 implementation or third-party certification. Program does not implement NFKC_Casefold or a general span aligner.', 'zh': '实际MDX的unicode_form在Python3.12.4/UCD15.0.0下通过官方15.0的1460240次比较；不覆盖额外政策、任意序列证明、Unicode17实现或第三方认证。程序不实现NFKC_Casefold或通用跨度对齐器。'}]}


def sha(value):
    return hashlib.sha256(value).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def prepend(text, marker, rows):
    assert text.count(marker) == 1, marker
    return text.replace(marker, marker + '\n' + ''.join('  ' + row + '\n' for row in rows), 1)


def prepare():
    evidence = json.loads((PENDING / 'publication-input-010y.json').read_text())
    browser = json.loads((PENDING / 'figure-browser-validation-010y.json').read_text())
    assert evidence['status'] == 'passed' and evidence['totalTests'] == 64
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
            'sourceChecks': [{'source': s['id'], 'locator': ('IR book returned text4–65: multinomial prior/likelihood, log scores and additive smoothing; incomplete image-alt formulas independently hand-checked. Existing source object preserved.' if s['id']=='ir-naive-bayes' else s['note']['en'])} for s in meta['sources']],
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
    assert len(rows) == 11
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
        print('Registered three bilingual NLP topics, froze six files each and added eleven scoped sources. Production tests/browser/build still required.')
    else:
        print(f'Prepared {len(new)} new files and {len(changed)} explicit updates; no files written. Use --apply after review.')
