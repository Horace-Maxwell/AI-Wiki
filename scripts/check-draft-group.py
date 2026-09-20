"""Validate an explicit bilingual draft group using its actual embedded programs.

Preload every manuscript module before loading the independent algorithm tests;
no prototype fallback. Produce a fresh input-bound report, never publish.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,subprocess,sys,types,unittest
R=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for key in ['settings','drafts','programs','tests','report']:p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();assert not a.report.exists();settings=json.loads(a.settings.read_text());docs={};modules={};paths={Path(__file__),a.settings,a.tests,R/'src/data/catalogue.txt'}
 for topic,data in settings.items():
  pair={}
  for lang in ['en','zh']:
   path=a.drafts/topic/(lang+'.mdx');raw=path.read_text();match=re.match(r'^---\n(.*?)\n---\n',raw,re.S);assert match
   blocks=re.findall(r'```python\n(.*?)\n```',raw,re.S);assert len(blocks)==1
   pair[lang]=(json.loads(match[1]),raw,blocks[0]+'\n');paths.add(path)
  docs[topic]=pair;name=data['module'];m=types.ModuleType(name);m.__file__=str(a.drafts/topic/'en.mdx')
  exec(compile(pair['en'][2],m.__file__,'exec'),m.__dict__);sys.modules[name]=m;modules[name]=m
  paths.update([a.drafts/topic/'metadata.json',a.programs/(name+'.py'),a.programs/(name+'.stdout.json')])
 sys.path.insert(0,str(a.programs.resolve()));spec=importlib.util.spec_from_file_location('group_algorithm_checks',a.tests);tests=importlib.util.module_from_spec(spec);spec.loader.exec_module(tests)
 for m in modules.values():assert any(x is m for x in vars(tests).values()),'Algorithm tests must bind actual manuscript module'
 compare_path=R/'scripts/validate-tts-vocoders-prototypes.py';spec=importlib.util.spec_from_file_location('comparison',compare_path);comparison=importlib.util.module_from_spec(spec);spec.loader.exec_module(comparison);paths.add(compare_path)
 ids={line.split('|')[0] for line in (R/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
 suite=unittest.TestSuite();per_topic={}
 for topic,data in settings.items():
  algo=unittest.defaultTestLoader.loadTestsFromTestCase(getattr(tests,data['testClass']));per_topic[topic]=algo.countTestCases()+4;suite.addTests(algo)
  def factory(topic,data):
   class Draft(unittest.TestCase):
    def test_program_identity(self):
     self.assertEqual(docs[topic]['en'][2],docs[topic]['zh'][2]);self.assertEqual(docs[topic]['en'][2],(a.programs/(data['module']+'.py')).read_text())
    def test_metadata_navigation_and_exercises(self):
     meta=json.loads((a.drafts/topic/'metadata.json').read_text())[topic]
     for key in ['sources','aliases','prerequisites','related','objectives','quiz']:self.assertEqual(meta[key],data[key])
     self.assertTrue(set(meta['prerequisites']+meta['related'])<=ids)
     for lang,(front,raw,_) in docs[topic].items():
      self.assertEqual(front['topic'],topic);self.assertEqual(front['locale'],lang);self.assertEqual(front['review'],'written');self.assertEqual(front['sources'],[s['id'] for s in meta['sources']])
      self.assertEqual(re.findall(r'<h2 id="([^"]+)">',raw),['intuition','theory','implementation','limitations','exercises','research'])
      self.assertEqual(raw.count('<strong>Answer:</strong>' if lang=='en' else '<strong>答案：</strong>'),4)
      self.assertNotIn('@@',raw);self.assertFalse(re.search('[\u200b\u200c\u200d\ufeff]',raw))
      for target in re.findall(r'\]\(/'+lang+r'/wiki/([^/]+)/\)',raw):self.assertTrue((R/f'src/content/articles/{lang}/{target}.mdx').exists() or (a.drafts/target/(lang+'.mdx')).exists(),target)
    def test_paired_equations_and_references(self):
     pairs=[re.findall(r'^\$\$\n(.*?)\n\$\$$',docs[topic][l][1],re.M|re.S) for l in ['en','zh']];self.assertEqual(*pairs);self.assertEqual(len(pairs[0]),data['formulas'])
     refs=[]
     for lang in ['en','zh']:
      raw=re.sub(r'```.*?```','',docs[topic][lang][1],flags=re.S);ref=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',raw,re.M));self.assertEqual(set(ref),set(re.findall(r'\]\[([^\]]+)\]',raw)));self.assertEqual(set(ref.values()),{s['url'] for s in data['sources']});refs.append(ref)
     self.assertEqual(*refs)
    def test_actual_stdout(self):
     run=subprocess.run([sys.executable,'-c',docs[topic]['en'][2]],capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
     comparison.compare(json.loads(run.stdout),json.loads((a.programs/(data['module']+'.stdout.json')).read_text()),topic)
   Draft.__name__='Draft_'+topic.replace('-','_');return Draft
  suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(factory(topic,data)))
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 record=dict(status='passed' if result.wasSuccessful() else 'failed',tests=result.testsRun,skipped=len(result.skipped),topics=per_topic,articles=2*len(settings),pairedEquations=sum(x['formulas'] for x in settings.values()),exercisePairs=4*len(settings),uniqueSources=len({s['id'] for x in settings.values() for s in x['sources']}),scope='Actual complete MDX programs, independent algorithm tests, paired equations/references and structure; not publication or independent human review.',files={str(f.resolve().relative_to(R)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(paths)})
 with a.report.open('x') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:record[k] for k in ['status','tests','articles','pairedEquations','uniqueSources']}))
 if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
if __name__=='__main__':main()
