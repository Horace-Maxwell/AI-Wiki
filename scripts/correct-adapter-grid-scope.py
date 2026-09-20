"""Preserve frozen013d payloads; disclose overlap in the adapter evaluation grid."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];C=R/'editorial/corrections/013d-adapter-grid-scope';P=R/'editorial/pending-013'
REPLACEMENTS={'en':('and the held-out grid result.','and the interpolation-grid result. This grid includes all nine training points among its 49 points, so it is not a disjoint held-out set.'),'zh':('与留出网格结果。','与插值网格结果。49点中包含全部9个训练点，因此它不是与训练集互斥的留出集。')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 assert not C.exists();C.mkdir(parents=True);names=[f'src/content/articles/{l}/adapters.mdx' for l in ['en','zh']]+['tests/test_adapters_ml_articles.py','src/data/reviews.json','editorial/pending-013/quality-review-013d.json','tests/e2e/finetuning.spec.ts'];records={}
 for n in names:
  f=R/n;old=C/'original'/n;old.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,old);records[n]=dict(before=sha(f),original=str(old.relative_to(R)))
 for lang,(before,after) in REPLACEMENTS.items():
  n=f'src/content/articles/{lang}/adapters.mdx';f=R/n;s=f.read_text();assert s.count(before)==1;f.write_text(s.replace(before,after));records[n]['replacement']=[before,after]
 f=R/'tests/test_adapters_ml_articles.py';s=f.read_text()
 before="self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),Path(__file__).read_bytes())"
 after="""correction=json.loads((ROOT/'editorial/corrections/013d-adapter-grid-scope/manifest.json').read_text())
        item=correction['files'][str(Path(__file__).relative_to(ROOT))]
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),(ROOT/item['original']).read_bytes())
        self.assertEqual(hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),item['after'])"""
 assert s.count(before)==1;s=s.replace(before,after)
 before="self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))"
 after="""frozen=(FOLDER/f'{locale}.mdx').read_text()
            item=correction['files'][f'src/content/articles/{locale}/adapters.mdx'];before,after=item['replacement']
            self.assertEqual(frozen.count(before),1);self.assertEqual(frozen.replace(before,after,1),read(locale))
            self.assertEqual(hashlib.sha256(read(locale).encode()).hexdigest(),item['after'])"""
 assert s.count(before)==1;s=s.replace(before,after)
 anchor='class Adapter(unittest.TestCase):';assert s.count(anchor)==1
 s=s.replace(anchor,anchor+'''
 def test_evaluation_grid_overlap_is_explicit(self):
  p,training,y,history=m.train(0)
  grid=np.array([(a,b) for a in np.linspace(-1,1,7) for b in np.linspace(-1,1,7)])
  self.assertEqual(len(grid),49);self.assertEqual(len(set(map(tuple,training)) & set(map(tuple,grid))),9)
  self.assertIn('all nine training points among its 49 points',read('en'))
  self.assertIn('49点中包含全部9个训练点',read('zh'))
''');f.write_text(s)
 f=R/'src/data/reviews.json';reviews=json.loads(f.read_text());review=reviews['adapters'];review['files']={l:sha(R/f'src/content/articles/{l}/adapters.mdx') for l in ['en','zh']};review['checks'].append(dict(en='Post-freeze wording correction after inspecting the actual3x3 training grid and7x7 evaluation grid:all9 training points occur among49 evaluation points. Call it an interpolation grid, not a disjoint held-out set. Both languages corrected; new overlap test added; original candidate retained. Numerical results, program and figures unchanged.',zh='冻结后核对实际3x3训练网格与7x7评测网格，49点包含全部9训练点。两语言改称插值网格并明确不是互斥留出集，增加交集测试；原候选保留，数值/程序/图未改。'));f.write_text(json.dumps(reviews,ensure_ascii=False,indent=2)+'\n')
 f=P/'quality-review-013d.json';q=json.loads(f.read_text());q['topics']['adapters']['files']=review['files'];q['topics']['adapters']['correction']='Grid includes9 training points among49; paired prose corrected and explicit overlap test added. Original frozen payloads retained. Renewed acceptance required.';f.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
 f=R/'tests/e2e/finetuning.spec.ts';s=f.read_text();anchor="      await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);";assert s.count(anchor)==1;s=s.replace(anchor,anchor+"\n      if (topic.slug === 'adapters') await expect(page.locator('.article-prose')).toContainText(locale === 'zh' ? '49点中包含全部9个训练点' : 'all nine training points among its 49 points');");f.write_text(s)
 for n,item in records.items():item['after']=sha(R/n)
 manifest=dict(date='2026-09-20',status='applied-validation-pending',reviewer='Single AI author; not independent human review',reason='The49-point grid includes all9 training points. Old wording held-out could wrongly imply disjoint evaluation. Correct paired wording and test actual overlap, retaining every frozen payload and numerical result.',files=records)
 with (C/'manifest.json').open('x') as f:json.dump(manifest,f,ensure_ascii=False,indent=2);f.write('\n')
 # Preserve completed pre-correction run evidence; no frozen file is touched.
 saved=C/'pre-correction-evidence';saved.mkdir()
 for name in ['content','types','algorithms','prose','build','links','e2e']:
  f=P/f'publication-evidence-013d/{name}.txt';assert f.exists();shutil.move(f,saved/f.name)
 for f in Path('/private/tmp').glob('aiwiki-013d-*.png'):shutil.copyfile(f,saved/f.name)
 print('Corrected bilingual grid scope; frozen candidate and prior run evidence preserved.')
if __name__=='__main__':main()
