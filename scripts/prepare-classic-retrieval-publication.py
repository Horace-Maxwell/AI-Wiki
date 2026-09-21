"""Prepare five source-bound retrieval candidates and direct-MDX formal tests."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def write(path,s):
 with (R/path).open('x') as f:f.write(s)
def node(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(s,n)
def main():
 settings=json.loads((P/'settings-013i.json').read_text());topics=tuple(settings)
 head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
 pub=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
 # JSON object keys are strings: compare actual serializable output rather than Python key types.
 pub=pub.replace('m.demo()','json.loads(json.dumps(m.demo(),allow_nan=False))')
 count=10
 for t,d in settings.items():
  lines=len((P/f"preflight-013i/{d['module']}.py").read_text().splitlines())
  h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={t!r};FORMULAS={d['formulas']};CODE_LINES={lines};name={d['module']!r}",head).replace('pending-011','pending-013').replace('KIND="concept"','KIND='+repr(d['kind']))+'\narticle_module=m\n'
  algo=node('editorial/pending-013/preflight-013i/test_classic_retrieval.py',d['testClass']);algo=re.sub(r'\b'+re.escape(d['module'])+r'\.', 'article_module.',algo)
  s=h+'\n'+algo+'\n\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef));write(f'tests/test_{t.replace("-","_")}_ml_articles.py',s)
 assert count==75,count
 write('tests/test_classic_retrieval_figure_bindings_ml_articles.py','"""Production-MDX classic retrieval figure binding and geometry checks."""\nclass ProductionClassicRetrievalFigureChecks(__import__(\'test_classic_retrieval_figures\').ClassicRetrievalFigureChecks):\n    production=True\n')
 details={
 'information-retrieval':('Need-relative relevance, cutoff denominators, synonym collision, empty-label handling and candidate recall ceiling independently checked.','核需求相关性、截断分母、同义碰撞、空标签及候选召回上限。'),
 'inverted-index':('Postings checked against direct scans and phrase starts against sliding windows; repeated positions, live IDs, byte boundaries and gap reconstruction checked.','倒排与直接扫描对照，短语起点与滑窗对照；核重复位置、存活编号、字节边界及间隔恢复。'),
 'boolean-retrieval':('Truth tables, exhaustive small sorted intersections, precedence, live-universe complements, parser rejection and4/8 comparison plans checked.','核真值表、全部小集合有序求交、优先级、存活全集补集、解析拒绝及4/8比较计划。'),
 'bm25':('Declared positive IDF, unique query terms, eight nonempty fields, exact lengths, hand score, saturation and k1/b boundaries checked; no exact Lucene parity claim.','核明确正IDF、查询去重、八非空字段、精确长度、手算分数、饱和及k1/b边界；不冒充Lucene精确复现。'),
 'vector-space-retrieval':('Lexical coordinates, weighting asymmetry, order collision, normalized-distance identity and zero/OOV policy checked; stable norm fixes finite overflow/underflow.','核词项坐标、非对称权重、词序碰撞、归一距离恒等式及零/OOV策略；稳定范数修复有限值溢出和下溢。')}
 methods={t:'Single AI author. '+' '.join(x['note']['en'] for x in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+details[t][0] for t,d in settings.items()}
 checks={t:[dict(en=details[t][0],zh=details[t][1])] for t in topics}
 s=(R/'scripts/publish-reliability-013h.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a);s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS={}\n'+s[b:];s=re.sub(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M)
 for a,b in [('013h','013i'),('reliability','classic-retrieval'),('test_classic-retrieval','test_classic_retrieval'),('==77','==65'),('==89','==75'),('==36','==30'),('all six teaching','all five teaching'),('Registered six topics and eleven new sources; two existing objects reused','Registered five topics and seven new sources'),('11 numeric/geometry tests and36 responsive cases','10 numeric/geometry tests and30 responsive cases'),('Twelve selected final captures','Ten selected final captures'),('11数值/几何与36响应式组合','10数值/几何与30响应式组合'),('实看12张最终图','实看10张最终图'),("len(rows)==11 and len(seen)==13 and reused=={'brown-gpt3-2020-v4','distilling-knowledge-2015-v1'}","len(rows)==7 and len(seen)==7 and not reused")]:s=s.replace(a,b)
 write('scripts/publish-classic-retrieval-013i.py',s)
 s=(R/'scripts/validate-reliability-stage.py').read_text()
 for a,b in [('013h','013i'),('reliability','classic-retrieval'),('test_classic-retrieval','test_classic_retrieval'),('==89','==75'),("'formalTests':89","'formalTests':75"),(';89 tests',';75 tests')]:s=s.replace(a,b)
 write('scripts/validate-classic-retrieval-stage.py',s)
 print('Five formal article suites plus10 figure checks;75 expected.')
if __name__=='__main__':main()
