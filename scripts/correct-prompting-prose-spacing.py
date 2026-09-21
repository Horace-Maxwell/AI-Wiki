"""Insert missing English prose spaces, preserving all frozen inputs and protected content."""
from pathlib import Path
import difflib,hashlib,json,re,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';C=R/'editorial/corrections/013g-english-spacing'
TOPICS=('in-context-learning','prompt-engineering','few-shot-prompting','structured-output')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def spaced(text):
 ranges=[(0,text.index('\n---\n',4)+5)]
 pattern=r'```[\s\S]*?```|\$\$[\s\S]*?\$\$|\$[^$\n]+\$|`[^`\n]*`|https?://[^\s)]+|</?[^>]+>'
 ranges += [m.span() for m in re.finditer(pattern,text)]
 ranges += [(m.start()+1,m.end()) for m in re.finditer(r'\d+(?:\.\d+)?[eE][+-]?\d+',text)]
 positions=set()
 for pattern in [r'(?<=[A-Za-z])(?=\d)',r'(?<=\d)(?=[A-Za-z])',r'(?<=[A-Za-z%]),(?=\d)',r'(?<=[A-Za-z])(?=−\d)']:
  for match in re.finditer(pattern,text):
   pos=match.end()
   if not any(a<=pos<b for a,b in ranges):positions.add(pos)
 for phrase in ['as`true`','reject`true`','inJune']:
  for match in re.finditer(re.escape(phrase),text):positions.add(match.start()+(2 if phrase!='reject`true`' else 6))
 out=text
 for pos in sorted(positions,reverse=True):out=out[:pos]+' '+out[pos:]
 assert out.replace(' ','')==text.replace(' ','')
 return out,sorted(positions)
def main():
 assert not C.exists();C.mkdir(parents=True);names=[f'src/content/articles/en/{t}.mdx' for t in TOPICS]+[f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+['src/data/reviews.json','editorial/pending-013/quality-review-013g.json','tests/e2e/prompting.spec.ts'];records={};patch=[]
 for name in names:
  f=R/name;dest=C/'original'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest);records[name]=dict(before=sha(f),original=str(dest.relative_to(R)))
 for t in TOPICS:
  name=f'src/content/articles/en/{t}.mdx';p=R/name;old=p.read_text();new,positions=spaced(old);assert positions
  for pattern in [r'^---\n[\s\S]*?\n---',r'```[\s\S]*?```',r'\$\$[\s\S]*?\$\$',r'\$[^$\n]+\$',r'`[^`\n]*`',r'https?://[^\s)]+']:
   assert re.findall(pattern,old)==re.findall(pattern,new),(t,pattern)
  p.write_text(new);records[name]['insertedSpaceOffsets']=positions
  patch.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile=name+' (frozen)',tofile=name))
  p=R/f'tests/test_{t.replace("-","_")}_ml_articles.py';s=p.read_text();before="self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),Path(__file__).read_bytes())"
  after="""correction=json.loads((ROOT/'editorial/corrections/013g-english-spacing/manifest.json').read_text())
        item=correction['files'][str(Path(__file__).relative_to(ROOT))]
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),(ROOT/item['original']).read_bytes())
        self.assertEqual(hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),item['after'])""";assert before in s;s=s.replace(before,after)
  before="self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))"
  after="""frozen=(FOLDER/f'{locale}.mdx').read_text()
            if locale=='en':
                item=correction['files'][f'src/content/articles/en/{TOPIC}.mdx']
                self.assertEqual(hashlib.sha256(frozen.encode()).hexdigest(),item['before'])
                expected=frozen
                for offset in reversed(item['insertedSpaceOffsets']):expected=expected[:offset]+' '+expected[offset:]
                self.assertEqual(expected,read(locale))
                self.assertEqual(hashlib.sha256(read(locale).encode()).hexdigest(),item['after'])
            else:self.assertEqual(frozen,read(locale))""";assert before in s;p.write_text(s.replace(before,after))
 reviews_path=R/'src/data/reviews.json';reviews=json.loads(reviews_path.read_text());quality_path=P/'quality-review-013g.json';quality=json.loads(quality_path.read_text())
 for t in TOPICS:
  reviews[t]['files']['en']=sha(R/f'src/content/articles/en/{t}.mdx');reviews[t]['checks'].append(dict(en='Final page inspection found missing spaces at English prose number boundaries. Inserted only the explicitly recorded spaces; protected formulas, code, inline literals, links and frontmatter unchanged. Frozen originals retained; exact insertion regression and renewed page checks required.',zh='最终页面发现英文数字边界缺空格，仅插入清单中的空格；公式、程序、行内字面值、链接及元数据不变。原冻结稿保留，精确插入回归及页面重检另记。'))
  quality['topics'][t]['files']=reviews[t]['files'];quality['topics'][t]['correction']='English prose space insertion only after actual page inspection; non-space characters and protected spans unchanged. Original frozen payloads retained.'
 reviews_path.write_text(json.dumps(reviews,ensure_ascii=False,indent=2)+'\n');quality_path.write_text(json.dumps(quality,ensure_ascii=False,indent=2)+'\n')
 p=R/'tests/e2e/prompting.spec.ts';s=p.read_text();anchor="      await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);";assert anchor in s
 phrases=dict(zip(TOPICS,['what happens at 2','You try 64 prompt variants','all 24 orders','costs 3.50 USD']))
 s=s.replace(anchor,anchor+'\n      if (locale === "en") await expect(page.locator(".article-prose")).toContainText('+json.dumps(phrases)+'[topic.slug]);');p.write_text(s)
 for name,row in records.items():row['after']=sha(R/name)
 (C/'manifest.json').write_text(json.dumps(dict(date='2026-09-20',status='applied-validation-pending',reviewer='Single AI author; not independent human review',reason='English word/number spacing visibly missing in final pages. All changes to prose are literal space insertions; preserve every original and revalidate before acceptance.',files=records),ensure_ascii=False,indent=2)+'\n')
 (C/'prose.patch').write_text(''.join(patch));saved=C/'pre-correction-evidence';saved.mkdir()
 for name in ['content','types','algorithms','vitest','prose','build','links','e2e']:
  f=P/f'publication-evidence-013g/{name}.txt';assert f.exists();shutil.move(f,saved/f.name)
 for f in Path('/private/tmp').glob('aiwiki-013g-*.png'):shutil.copyfile(f,saved/f.name)
 print(json.dumps({t:len(records[f'src/content/articles/en/{t}.mdx']['insertedSpaceOffsets']) for t in TOPICS}))
if __name__=='__main__':main()
