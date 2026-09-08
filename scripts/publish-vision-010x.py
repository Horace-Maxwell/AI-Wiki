"""One-time registration of the two reviewed 010x vision manuscripts.

Run with --apply only after reviewing the manuscript and figure evidence.
Requires the exact checked draft bytes and existing self-contained formal tests.
Refuses already registered/frozen topics; never rerun to repair a publication.
No network, upstream code, timeline changes or automatic claim of browser QA.
"""
from pathlib import Path
import argparse, ast, hashlib, json, re, types

ROOT = Path(__file__).resolve().parents[1]
PENDING = ROOT / 'editorial/pending-010'
TOPICS = ['visual-data-augmentation', 'vision-robustness']

METHODS = {
    'visual-data-augmentation': 'Codex single-AI-author technical check: scoped RandAugment/AugMix methods and pinned implementation; 14 paired equations, complete 330-parameter CE and three-view JS gradients, target geometry, conditional variance, information bound, four explained bilingual exercises and actual figure data. Production browser acceptance recorded separately. Not human peer review or a benchmark reproduction.',
    'vision-robustness': 'Codex single-AI-author technical check: scoped corruption/perturbation, FGSM, PGD and calibration definitions plus pinned evaluators; 13 paired equations, complete 330-parameter and input gradients, metric denominators, finite-test attack bounds, four explained bilingual exercises and actual figure data. Production browser acceptance recorded separately. Not human peer review or a robustness certificate.',
}

CHECKS = {
    'visual-data-augmentation': [
        {'en': 'Compared both manuscripts: target invariance/equivariance, half-open box versus pixel-center coordinates, zero-fill translation adjoint, fixed-parameter conditional variance, policy sequence probability, mixed-view target assumptions, full JS gradient and information bound; four explained exercises.',
         'zh': '逐节核对两语：目标不变/等变、半开框与像素中心坐标、零填充平移伴随、固定参数的条件方差、策略序列概率、混合视图目标假设、完整JS梯度及信息界；四道解释习题。'},
        {'en': 'The 16 numerical checks cover all 330 parameter derivatives for CE and the three-view objective, input derivatives, extreme logits, annotation alignment, translation adjoint, repeatable transforms and training updates. Formal tests execute production MDX rather than preflight imports.',
         'zh': '16项数值检查覆盖CE与三视图目标的全部330参数导数、输入导数、极端logits、标注对齐、平移伴随、可复现变换和训练更新。正式测试执行生产MDX而非导入原型。'},
        {'en': 'Retained wrong-label rotation failure and restricted mixing underperformance. Forty source images, 120 Adam updates, fixed 80-image tests; custom shifts/flips, JS weight 2 and stable unclamped log-sum-exp. No test-seed selection or original AugMix/RandAugment benchmark claim.',
         'zh': '保留错误旋转标签及受限混合失败。40张来源图、120次Adam、固定80图测试；自定义平移/翻转、JS权重2、稳定无概率截断log-sum-exp。没有挑选测试种子或冒充原AugMix/RandAugment基准。'},
    ],
    'vision-robustness': [
        {'en': 'Compared both manuscripts: ratio-of-severity-sums CE, printed single-clean subtraction, adjacent/reference flips, ECE endpoints, mean NLL and class-summed Brier, pixel-domain threat intersection, FGSM linear optimum, original-centered projection and same-finite-test candidate bound; four explained exercises.',
         'zh': '逐节核对两语：强度求和后比值CE、原式减一次干净误差、相邻/参考翻转、ECE端点、平均NLL与类别求和Brier、像素域威胁交集、FGSM线性最优、原图中心投影和同一有限测试候选界；四道解释习题。'},
        {'en': 'The 16 numerical checks cover all 330 parameter/input derivatives, independent blur, metric counterexamples and invalid normalizers, visible-object sequences, calibration boundaries, projection and linear FGSM enumeration, attack replay and retention of all failures. Formal tests execute production MDX.',
         'zh': '16项数值检查覆盖全部330参数/输入导数、独立模糊、指标反例及无效分母、保留对象的序列、校准端点、投影与线性FGSM枚举、攻击重放和全部失败保留。正式测试执行生产MDX。'},
        {'en': 'Three custom corruptions and three levels use a constant-class reference, not ImageNet-C. Separate centered sequence sources retain at least three bright pixels per frame. The translation model has clean accuracy 1, FGSM 0.4 and pool accuracy 0 under 41 candidates at epsilon 0.2; negative results and calibration sample separation retained.',
         'zh': '三类自定义退化、三强度和常类别参考，不是ImageNet-C。独立居中序列每帧至少保留三亮像素。平移模型干净准确率1、FGSM为0.4、epsilon 0.2下41候选池为0；保留失败与校准样本分离。'},
    ],
}


def sha(value):
    return hashlib.sha256(value).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def prepend(text, marker, rows):
    assert text.count(marker) == 1, marker
    return text.replace(marker, marker + '\n' + ''.join('  ' + row + '\n' for row in rows), 1)


def prepare():
    evidence = json.loads((PENDING / 'draft-validation-010x.json').read_text())
    browser = json.loads((PENDING / 'figure-browser-validation-010x.json').read_text())
    assert evidence['status'] == 'passed' and evidence['tests'] == 41
    assert browser['status'] == 'passed' and len(browser['results']) == 12 and not browser['errors']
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
        containers['topic-guides.json'][topic] = {'level': 'advanced', 'objectives': meta['objectives'], 'sources': [s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic] = meta['aliases']
        assets = sorted((ROOT / 'public/examples/vision' / topic).glob('*'))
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
            assert s['id'] not in seen and json.dumps(s['id']) not in source_text, s['id']
            seen.add(s['id']); rows.append(json.dumps([s[k] for k in ['id', 'title', 'authors', 'url', 'kind', 'year', 'accessed', 'note']], ensure_ascii=False) + ',')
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
        print('Registered two bilingual topics, froze six files each and added eleven scoped sources. Production tests/browser/build still required.')
    else:
        print(f'Prepared {len(new)} new files and {len(changed)} explicit updates; no files written. Use --apply after review.')
