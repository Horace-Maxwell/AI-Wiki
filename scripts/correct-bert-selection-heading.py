"""Preserve the immutable BERT candidate and correct one misleading English heading."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];C=R/'editorial/corrections/012i-bert-selection-heading'
BEFORE='<h2 id="intuition">The label can stay hidden even when the token stays visible</h2>'
AFTER='<h2 id="intuition">A prediction target need not be masked</h2>'
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
 assert not C.exists();C.mkdir(parents=True)
 names=['src/content/articles/en/bert.mdx','tests/test_bert_ml_articles.py','src/data/reviews.json','editorial/pending-012/quality-review-012i.json','tests/e2e/pretraining.spec.ts'];records={}
 for name in names:
  p=R/name;original=C/'original'/name;original.parent.mkdir(parents=True,exist_ok=True);original.write_bytes(p.read_bytes());records[name]=dict(before=sha(p.read_bytes()),original=str(original.relative_to(R)))
 p=R/names[0];text=p.read_text();assert text.count(BEFORE)==1;p.write_text(text.replace(BEFORE,AFTER,1));records[names[0]]['replacement']=[BEFORE,AFTER]
 # Keep all frozen hashes unchanged; allow exactly the documented English delta.
 p=R/names[1];text=p.read_text();old="self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),Path(__file__).read_bytes())"
 new="""correction=json.loads((ROOT/'editorial/corrections/012i-bert-selection-heading/manifest.json').read_text())
        name=str(Path(__file__).relative_to(ROOT));item=correction['files'][name]
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),(ROOT/item['original']).read_bytes())
        self.assertEqual(hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),item['after'])"""
 assert text.count(old)==1;text=text.replace(old,new)
 old="self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))"
 new="""frozen=(FOLDER/f'{locale}.mdx').read_text()
            if locale=='en':
                item=correction['files']['src/content/articles/en/bert.mdx'];before,after=item['replacement']
                self.assertEqual(frozen.count(before),1);self.assertEqual(frozen.replace(before,after,1),read(locale))
                self.assertEqual(hashlib.sha256(read(locale).encode()).hexdigest(),item['after'])
            else:self.assertEqual(frozen,read(locale))"""
 assert text.count(old)==1;p.write_text(text.replace(old,new))
 p=R/names[2];reviews=json.loads(p.read_text());review=reviews['bert'];review['files']['en']=sha((R/names[0]).read_bytes());review['checks'].append(dict(en='Post-freeze English heading corrected to distinguish selected prediction targets from input masking. The previous heading wrongly suggested the label stayed hidden when its unchanged token was visible. Chinese heading and both explanatory paragraphs already stated the correct rule and remain unchanged; all equations, code, sources and figures are identical. Single AI reread of BERT3.1 and the paired section; original candidate retained with exact delta.',zh='冻结后修正英文小标题，区分被选中预测与输入被遮住；旧标题误导为输入词元可见时标签仍隐藏。中文标题与双语解释段原本正确，保持不变；全部公式、程序、来源和图相同。单AI重新对照BERT3.1与双语该节，原候选保留并检查精确差异。'));p.write_text(json.dumps(reviews,ensure_ascii=False,indent=2)+'\n')
 p=R/names[3];quality=json.loads(p.read_text());quality['topics']['bert']['files']=review['files'];quality['topics']['bert']['correction']='Corrected English intuition heading to match the Chinese distinction between target selection and masking. Actual source/paired-section reread; exact immutable-candidate delta under editorial/corrections/012i-bert-selection-heading. Renewed final acceptance required.';p.write_text(json.dumps(quality,ensure_ascii=False,indent=2)+'\n')
 p=R/names[4];text=p.read_text();anchor="      await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);";assert text.count(anchor)==1
 text=text.replace(anchor,anchor+"\n      if (topic.slug === 'bert') await expect(page.locator('#intuition')).toHaveText(locale === 'zh' ? '标签参与预测，不代表输入一定被遮住' : 'A prediction target need not be masked');");p.write_text(text)
 for suffix in ['en-article-desktop','en-article-mobile','zh-article-desktop','zh-article-mobile']:
  src=Path('/private/tmp')/f'aiwiki-012i-bert-{suffix}.png';shutil.copy2(src,C/src.name)
 for name,item in records.items():item['after']=sha((R/name).read_bytes())
 manifest=dict(date='2026-09-20',status='applied-validation-pending',reviewer='Single AI author; not independent human review',reason='A selected target can remain visible in BERT: the old English heading contradicted the already-correct Chinese heading and explanatory paragraphs. Correct only that heading.',frozenPolicy='No frozen payload, hash or candidate changed. Final tests must verify the exact replacement and preserve all other candidate bytes.',files=records)
 (C/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 print('Preserved BERT candidate; corrected one English heading and added exact-delta verification.')
if __name__=='__main__':main()
