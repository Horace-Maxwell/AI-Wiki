"""Resume scoped 010ac input validation without overwriting prior evidence."""
from pathlib import Path
import subprocess,json,hashlib,sys
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-010';D=P/'drafts-010ac'
TOPICS=['part-of-speech','named-entity-recognition','constituency-parsing','dependency-parsing','contextual-embeddings']
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 commands=[];total=0
 for t in TOPICS:
  report=D/t/'validation-integrated.json';data=json.loads(report.read_text());assert data['status']=='passed'
  for name,value in data['files'].items():assert digest(R/name)==value,('Stale draft result',name)
  total+=data['tests'];commands.append({'evidence':str(report.relative_to(R)),'scope':'reused result; all recorded input bytes checked'})
 files=[str(D/t/f'{l}.mdx') for t in TOPICS for l in ('en','zh')]
 for script,args in [('check-draft-schema.mjs',files+['--report',str(P/'schema-integrated-010ac.json')]),('check-draft-mdx.mjs',files),('check-draft-aliases.mjs',[str(D/t/'metadata.json') for t in TOPICS])]:
  cmd=['node','scripts/'+script,*args];p=subprocess.run(cmd,cwd=R,capture_output=True,text=True)
  with (P/f'integrated-final-{script}.txt').open('x') as out:out.write(p.stdout+p.stderr)
  assert p.returncode==0,p.stdout+p.stderr;commands.append({'command':cmd,'exitCode':p.returncode})
 cmd=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_structured_nlp_figures.py'];p=subprocess.run(cmd,cwd=R,capture_output=True,text=True)
 with (P/'integrated-figure-tests.txt').open('x') as out:out.write(p.stdout+p.stderr)
 assert p.returncode==0,p.stderr;assert 'Ran 9 tests' in p.stderr;commands.append({'command':cmd,'exitCode':0})
 inputs=[Path(p) for p in files]+[D/t/'metadata.json' for t in TOPICS]+[R/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[R/'tests/test_structured_nlp_figures.py',R/'tests/test_structured_nlp_figure_bindings_ml_articles.py',R/'scripts/render-structured-nlp-examples.py',R/'scripts/check-structured-nlp-drafts.py']
 inputs += [p for t in TOPICS for p in (R/'public/examples/nlp'/t).glob('*')]
 report={'status':'passed','date':'2026-09-12','totalTests':total+9,'draftTests':total,'figureTests':9,'commands':commands,'scope':'Integrated draft calculations, actual schema, MDX/KaTeX and aliases. Formal candidate and complete article browser acceptance are separate.','files':{str(p.relative_to(R)):digest(p) for p in inputs}}
 with (P/'publication-input-010ac.json').open('x') as out:out.write(json.dumps(report,indent=2)+'\n')
 print(f'{total} draft + 9 figure tests passed; schema, MDX and aliases passed.')
if __name__=='__main__':main()
