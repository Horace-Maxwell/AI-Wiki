"""One-time, staged English citation-spacing correction; retain frozen payloads.

Only inserts spaces before reference-style citations following . ! ? outside
frontmatter and fenced code. Checks staged production MDX before applying it.
"""
from pathlib import Path
import ast,hashlib,json,re,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';C=R/'editorial/corrections/011h-citation-spacing'
TOPICS=('speech-recognition','hmm-speech','ctc','rnnt','whisper')
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
def corrected(text):
 front=re.match(r'^---\n.*?\n---\n',text,re.S);parts=re.split(r'(```.*?```)',text[front.end():],flags=re.S)
 return front[0]+''.join(p if i%2 else re.sub(r'(?<=[.!?])(?=\[[^\]\n]+\]\[[^\]\n]+\])',' ',p) for i,p in enumerate(parts))
def main():
 assert not C.exists(),'Correction already prepared; preserve records and do not rerun'
 C.mkdir(parents=True);S=Path('/private/tmp/aiwiki-speech-spacing-stage-011h');assert not S.exists()
 new={};backup={};files={};reviews=json.loads((R/'src/data/reviews.json').read_text());old_reviews={t:reviews[t] for t in TOPICS};old_reviews=json.loads(json.dumps(old_reviews))
 for t in TOPICS:
  path=R/f'src/content/articles/en/{t}.mdx';before=path.read_bytes();after=corrected(before.decode()).encode();assert after!=before and after.replace(b' ',b'')==before.replace(b' ',b'')
  for pattern in (r'```python\n(.*?)\n```',r'^\$\$\n(.*?)\n\$\$$'):
   assert re.findall(pattern,before.decode(),re.S|re.M)==re.findall(pattern,after.decode(),re.S|re.M)
  new[path]=after;backup[path]=before
  test=R/f'tests/test_{t.replace("-","_")}_ml_articles.py';s=test.read_text();backup[test]=s.encode()
  helper="""def citation_spacing(text):
    prefix=re.match(r'^---\\n.*?\\n---\\n',text,re.S)
    parts=re.split(r'(```.*?```)',text[prefix.end():],flags=re.S)
    return prefix[0]+''.join(p if i%2 else re.sub(r'(?<=[.!?])(?=\\[[^\\]\\n]+\\]\\[[^\\]\\n]+\\])',' ',p) for i,p in enumerate(parts))
CORRECTION=ROOT/'editorial/corrections/011h-citation-spacing'
"""
  s=s.replace('class PublicationChecks(unittest.TestCase):',helper+'\nclass PublicationChecks(unittest.TestCase):')
  old="self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),Path(__file__).read_bytes())"
  replace="""self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),(CORRECTION/'before/tests'/Path(__file__).name).read_bytes())
        correction=json.loads((CORRECTION/'record.json').read_text())
        for file in [ROOT/f'src/content/articles/en/{TOPIC}.mdx',Path(__file__)]:
            self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(),correction['files'][str(file.relative_to(ROOT))]['after'])"""
  assert old in s;s=s.replace(old,replace)
  old="self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))"
  replace="self.assertEqual(citation_spacing((FOLDER/f'{locale}.mdx').read_text()) if locale=='en' else (FOLDER/f'{locale}.mdx').read_text(),read(locale))"
  assert old in s;s=s.replace(old,replace);ast.parse(s);new[test]=s.encode()
  reviews[t]['files']['en']=sha(after)
  reviews[t]['checks'].append({'en':'After rendered review, inserted missing spaces before English reference citations. Verified an exact whitespace-only transformation, unchanged formulas/program and preserved frozen article/test payloads; see editorial/corrections/011h-citation-spacing.','zh':'渲染复核后补英文参考引用前缺失空格，验证严格仅空白变化、公式/程序不变，保留冻结正文与测试；见editorial/corrections/011h-citation-spacing。'})
 for path,data in backup.items():
  out=C/'before'/path.relative_to(R);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
 (C/'before-review-objects.json').write_bytes(enc(old_reviews))
 new[R/'src/data/reviews.json']=enc(reviews)
 for path,data in new.items():files[str(path.relative_to(R))]={'before':sha(path.read_bytes()),'after':sha(data)}
 record=dict(status='prepared-not-applied',date='2026-09-13',reason='Rendered English reference links directly adjoined sentence punctuation; insert whitespace for legible reading.',scope='Five English articles and their review/test bindings only; no semantic, formula, code, source, Chinese, topic count or frozen-payload changes.',files=files)
 (C/'record.json').write_bytes(enc(record))
 # Retain every initial command log and screenshot before a final rerun.
 E=P/'publication-evidence-011h';initial=P/'publication-evidence-011h-before-spacing';assert not initial.exists();shutil.copytree(E,initial)
 shots=initial/'screenshots';shots.mkdir()
 for f in Path('/private/tmp').glob('aiwiki-011h-*-article-*.png'):shutil.copy2(f,shots/f.name)
 for name in ['quality-review-011h.json','preservation-011h-publication.json']:shutil.copy2(P/name,C/name)
 S.mkdir();shutil.copytree(R/'src',S/'src');shutil.copytree(R/'tests',S/'tests');shutil.copytree(R/'scripts',S/'scripts');shutil.copytree(R/'docs/batches',S/'docs/batches')
 (S/'node_modules').symlink_to(R/'node_modules',target_is_directory=True);(S/'public').symlink_to(R/'public',target_is_directory=True);shutil.copy2(R/'package.json',S/'package.json')
 for t in TOPICS:shutil.copytree(P/t,S/f'editorial/pending-011/{t}')
 shutil.copytree(C,S/C.relative_to(R))
 for path,data in new.items():out=S/path.relative_to(R);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
 tests=[f'test_{t.replace("-","_")}_ml_articles' for t in TOPICS]+['test_speech_recognition_figure_bindings_ml_articles']
 code='import sys,unittest;sys.path.insert(0,"tests");s=unittest.defaultTestLoader.loadTestsFromNames('+repr(tests)+');r=unittest.TextTestRunner(verbosity=2).run(s);assert r.testsRun==111 and r.wasSuccessful() and not r.skipped'
 mdx=[f'src/content/articles/en/{t}.mdx' for t in TOPICS]
 cmds=[[str(R/'.venv/bin/python'),'-c',code],['node','scripts/check-draft-schema.mjs',*mdx,'--report',str(C/'schema.json')],['node','scripts/check-draft-mdx.mjs',*mdx],['node','scripts/check-literal-mdx.mjs',*mdx],['node','scripts/check-draft-prose.mjs',*mdx,'--report',str(C/'prose.json')],['node','--import','tsx','scripts/validate-content.ts']]
 results=[]
 for i,cmd in enumerate(cmds):
  run=subprocess.run(cmd,cwd=S,capture_output=True,text=True);log=C/f'stage-{i}.txt';log.write_text(run.stdout+run.stderr);results.append(dict(command=cmd,exitCode=run.returncode,log=str(log.relative_to(R))))
  assert run.returncode==0,(i,run.stdout[-1500:],run.stderr[-1500:])
  print('Correction stage check',i+1,'passed',flush=True)
 for path,data in new.items():assert sha(path.read_bytes())==files[str(path.relative_to(R))]['before'];assert (S/path.relative_to(R)).read_bytes()==data
 for path,data in new.items():path.write_bytes(data)
 (C/'applied.json').write_bytes(enc(dict(status='applied-after-stage-validation',formalTests=111,commands=results,files=files,recordSHA256=sha((C/'record.json').read_bytes()))))
 print('Applied citation spacing; frozen files untouched. Final build/page acceptance still required.')
if __name__=='__main__':main()
