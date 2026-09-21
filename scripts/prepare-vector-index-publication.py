"""Prepare 014a original algorithm suites and publication tools once; no production writes."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(s,n)
def main():
 settings=json.loads((P/'settings-014a.json').read_text());topics=tuple(settings)
 head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
 pub=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'").replace('m.demo()','json.loads(json.dumps(m.demo(),allow_nan=False))')
 count=9
 for t,d in settings.items():
  lines=len((P/f"preflight-014a/{d['module']}.py").read_text().splitlines())
  h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={t!r};FORMULAS={d['formulas']};CODE_LINES={lines};name={d['module']!r}",head).replace('pending-011','pending-014').replace('KIND="concept"','KIND='+repr(d['kind']))+'\narticle_module=m\n'
  algo=node('editorial/pending-014/preflight-014a/test_vector_indexes.py',d['testClass']);algo=re.sub(r'\b'+re.escape(d['module'])+r'\.', 'article_module.',algo);algo=algo.replace('patch.object('+d['module']+',','patch.object(article_module,')
  s=h+'\n'+algo+'\n\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef));write(f'tests/test_{t.replace("-","_")}_ml_articles.py',s)
 assert count==61,count
 write('tests/test_vector_index_figure_bindings_ml_articles.py','"""Production-MDX neural retrieval figure binding and geometry checks."""\nclass ProductionVectorIndexFigureChecks(__import__(\'test_vector_index_figures\').VectorIndexFigureChecks):\n    production=True\n')
 details={'late-interaction': ('Checked MaxSim against explicit nested sums, pooling collision, query/document duplication, asymmetry, real masks and extreme normalization; authored vectors only.', 'MaxSim与显式循环对照，核池化碰撞、两侧重复、非对称、真实掩码及极值归一；仅设定向量。'), 'ann-search': ('Checked trained coarse centroids, all-cell exactness, nested-pool recall, filtering order, metric mismatch and empty/duplicate cases; no compression or latency claim.', '核训练粗中心、全分区精确性、嵌套候选召回、过滤顺序、度量错配、空与重复情况；无压缩或延迟声称。'), 'hnsw': ('Checked real incremental hierarchy, layer membership and degrees, diversified neighbor selection, complete small graph against exhaustive search, duplicate ties and query distance calls.', '核真实增量层级、成员及出度、多样邻居、完整小图对照穷举、重复同分及查询距离调用。'), 'product-quantization': ('Checked hand ADC/SDC, lookup against reconstruction, nonincreasing Lloyd distortion, additive block error, Euclidean bound and actual uint8/codebook bytes; ADC validation cannot decode the database.', '核手算ADC/SDC、查表对照重建、Lloyd失真非增、子块误差可加、欧氏界及实际uint8/码本字节；ADC校验不得解码全库。')}
 methods={t:'Single AI author. '+' '.join(x['note']['en'] for x in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+details[t][0] for t,d in settings.items()}
 checks={t:[dict(en=details[t][0],zh=details[t][1])] for t in topics}
 s=(R/'scripts/publish-neural-retrieval-013j.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a);s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS={}\n'+s[b:];s=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),s,count=1,flags=re.M)
 for a,b in [('pending-013','pending-014'),('013j','014a'),('neural-retrieval','vector-index'),('neural_retrieval','vector_index'),('==65','==53'),('==75','==61'),('==30','==24'),('len(rows)==6 and len(seen)==6 and not reused',"len(rows)==5 and len(seen)==6 and reused=={'sbert-first-2019'}"),('five topics and six new sources','four topics and five new sources; one existing source reused'),('10 numeric/geometry tests and30 responsive cases','9 numeric/geometry tests and24 responsive cases'),('Ten selected final captures','Eight selected final captures'),('10数值/几何与30响应式组合','9数值/几何与24响应式组合'),('实看10张最终图','实看8张最终图')]:s=s.replace(a,b)
 write('scripts/publish-vector-index-014a.py',s)
 s=(R/'scripts/validate-neural-retrieval-stage.py').read_text()
 for a,b in [('pending-013','pending-014'),('013j','014a'),('neural-retrieval','vector-index'),('neural_retrieval','vector_index'),('==75','==61'),("'formalTests':75","'formalTests':61"),(';75 tests',';61 tests')]:s=s.replace(a,b)
 write('scripts/validate-vector-index-stage.py',s)
 print('61 expected formal checks; five new sources plus one exact reuse; stage before apply.')
if __name__=='__main__':main()
