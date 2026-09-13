"""One-time, preserved post-freeze wording correction. Does not alter frozen payloads."""
from pathlib import Path
import hashlib
import importlib.util
import json

R = Path(__file__).resolve().parents[1]
C = R/'editorial/corrections/012b-wgan-slope-magnitude'
PAIRS = {
    'en': ('A finite penalty can prefer a slope greater than one.', 'A finite penalty can prefer a slope magnitude greater than one.'),
    'zh': ('有限惩罚仍可能偏好大于1的斜率。', '有限惩罚仍可能偏好绝对值大于1的斜率。')}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    assert not C.exists(), 'Correction already preserved; never rerun'
    files = [R/f'src/content/articles/{lang}/wgan.mdx' for lang in PAIRS]
    files += [R/'scripts/render-vqgan-examples.py', R/'tests/test_wgan_ml_articles.py',
              R/'src/data/reviews.json', R/'editorial/pending-012/quality-review-012b.json']
    files += sorted((R/'public/examples/generative/wgan').glob('*.svg'))
    C.mkdir(parents=True)
    records = {}
    for path in files:
        relative = str(path.relative_to(R)); original = C/'original'/relative
        original.parent.mkdir(parents=True, exist_ok=True); original.write_bytes(path.read_bytes())
        records[relative] = dict(before=sha(path.read_bytes()), original=str(original.relative_to(R)))
    for lang, (before, after) in PAIRS.items():
        path = R/f'src/content/articles/{lang}/wgan.mdx'; text = path.read_text()
        assert text.count(before) == 1
        path.write_text(text.replace(before, after, 1))
        records[str(path.relative_to(R))]['replacement'] = [before, after]
    path = R/'scripts/render-vqgan-examples.py'; text = path.read_text()
    before = "c.heading('A soft penalty permits slope > 1', '软惩罚允许斜率超过1')"
    after = "c.heading('A soft penalty permits |slope| > 1', '软惩罚允许斜率绝对值超过1')"
    assert text.count(before) == 1
    path.write_text(text.replace(before, after))
    spec = importlib.util.spec_from_file_location('figures', path)
    figures = importlib.util.module_from_spec(spec); spec.loader.exec_module(figures)
    data = json.loads((R/'public/examples/generative/wgan/data.json').read_text())
    assert figures.audio.drawing.drawing.equivalent(figures.compute('wgan', production=True), data)
    for lang in PAIRS:
        for mobile in (False, True):
            path = R/f'public/examples/generative/wgan/{lang}{"-mobile" if mobile else ""}.svg'
            path.write_text(figures.render('wgan', data, lang=='zh', mobile))
    # Formal tests continue to prove the immutable originals, plus this exact reviewed delta.
    path = R/'tests/test_wgan_ml_articles.py'; text = path.read_text()
    before = "self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),Path(__file__).read_bytes())"
    after = """correction=json.loads((ROOT/'editorial/corrections/012b-wgan-slope-magnitude/manifest.json').read_text())
        name=str(Path(__file__).relative_to(ROOT));item=correction['files'][name]
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),(ROOT/item['original']).read_bytes())
        self.assertEqual(hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),item['after'])"""
    assert text.count(before) == 1; text = text.replace(before, after)
    before = "self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))"
    after = """item=correction['files'][f'src/content/articles/{locale}/wgan.mdx'];before,after=item['replacement']
            frozen=(FOLDER/f'{locale}.mdx').read_text();self.assertEqual(frozen.count(before),1)
            self.assertEqual(frozen.replace(before,after,1),read(locale))
            self.assertEqual(hashlib.sha256(read(locale).encode()).hexdigest(),item['after'])"""
    assert text.count(before) == 1; path.write_text(text.replace(before, after))
    path = R/'src/data/reviews.json'; reviews = json.loads(path.read_text()); review = reviews['wgan']
    review['files'] = {lang:sha((R/f'src/content/articles/{lang}/wgan.mdx').read_bytes()) for lang in PAIRS}
    review['dependencies'] = {name:sha((R/name).read_bytes()) for name in review['dependencies']}
    review['checks'].append(dict(en='Post-freeze wording correction: the displayed optimum is -1.1, whose magnitude exceeds one. Both language sentences and figure headings now explicitly refer to magnitude; equations/program/data are unchanged, immutable frozen originals retained. Exact delta and renewed validation are recorded under editorial/corrections/012b-wgan-slope-magnitude.',
                                 zh='冻结后措辞纠错：图示最优斜率为-1.1，超过1的是绝对值。双语句子与图标题明确改为绝对值，公式/程序/数据不变，冻结原件保留。精确差异与重新验证见editorial/corrections/012b-wgan-slope-magnitude。'))
    path.write_text(json.dumps(reviews, ensure_ascii=False, indent=2)+'\n')
    path = R/'editorial/pending-012/quality-review-012b.json'; quality = json.loads(path.read_text())
    quality['topics']['wgan']['files'] = review['files']
    quality['topics']['wgan']['correction'] = 'Explicit slope magnitude wording; exact preserved delta in editorial/corrections/012b-wgan-slope-magnitude. Renewed acceptance required.'
    path.write_text(json.dumps(quality, ensure_ascii=False, indent=2)+'\n')
    for name, item in records.items(): item['after'] = sha((R/name).read_bytes())
    manifest = dict(date='2026-09-13', status='applied-validation-pending', reviewer='Single AI author',
                    reason='For the shown negative optimal slope -1.1, the relevant Lipschitz quantity is its absolute value.',
                    frozenPolicy='No frozen payload or frozen hash changed; exact sentence delta separately verified.', files=records)
    (C/'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
    print('Preserved originals and applied explicit-magnitude wording; renewed tests required.')


if __name__ == '__main__':
    main()
