"""Prepare 40 self-contained candidate checks and an exact 014f publisher."""
from pathlib import Path
import ast
import json
import re

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
DETAILS={
    'retrieval-metrics': ('Checked AP against independent rank enumeration and ideal DCG against all 24 permutations; hand calculations for gain conventions, missing positives, query weights, zero denominators, duplicates, finite scores, ties and absent runs. Original standard-library evaluator, not trec_eval compatibility or an empirical benchmark.', 'AP对照独立位置计算，理想DCG对照全部24种排列；手算增益约定、未返回正例、查询权重、零分母、重复、有限分数、并列与缺失run。原创标准库评估器，不承诺trec_eval兼容或实证基准。'),
    'search-relevance-judgments': ('Checked pool unions and monotonicity, assessor access limited to selected documents, exact/binary agreement on the intersection, reasoned adjudication preserving inputs, unknown versus negative, and condensed versus original positions. Synthetic labels, no human reliability or chance-corrected agreement claim.', '核候选池并集及单调性、标注回调只访问选中文档、交集上的等级/二元一致率、保留原始标签的有理由仲裁、未知与负例区分、压缩与原始位置。标签合成，不冒称人工可靠性或机会校正一致率研究。'),
}


def node(path,name):
    source=(R/path).read_text();n=next(n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name)
    return ast.get_source_segment(source,n)


def main():
    settings=json.loads((P/'settings-014f.json').read_text());topics=tuple(settings);outputs={}
    base=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
    publication=node('tests/test_two_tower_models_ml_articles.py','PublicationChecks');count=9
    for topic,data in settings.items():
        lines=len((P/f"preflight-014f/{data['module']}.py").read_text().splitlines())
        head,n=re.subn(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",base);assert n==1
        head=head.replace('pending-011','pending-014')+'\narticle_module=m\n'
        algorithm=node('editorial/pending-014/preflight-014f/test_retrieval_evaluation.py',data['testClass'])
        algorithm=re.sub(r'\b'+data['module']+r'\.', 'article_module.',algorithm)
        source=head+'\n'+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
        count+=sum(n.name.startswith('test_') for c in ast.parse(source).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
        outputs[f'tests/test_{topic.replace("-","_")}_ml_articles.py']=source
    assert count==40,count
    outputs['tests/test_retrieval_evaluation_figure_bindings_ml_articles.py']='''"""Production retrieval figures with no draft fallback."""
class ProductionRetrievalEvaluationFigures(__import__('test_retrieval_evaluation_figures').RetrievalEvaluationFigures):
    production=True
'''
    source=(R/'scripts/publish-knowledge-graphs-014e.py').read_text()
    start,end=source.index('METHODS='),source.index('\ndef sha')
    methods={t:'Single AI author. Scoped reading: '+' '.join(s['note']['en'] for s in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,d in settings.items()}
    checks={t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics}
    source=source[:start]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS={}\n'+source[end:]
    source=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),source,count=1,flags=re.M)
    replacements=[('014e','014f'),('checkpoint-014f-integrated-objectives','checkpoint-014f-integrated'),("evidence['totalTests']==79","evidence['totalTests']==36"),("len(browser['results'])==36","len(browser['results'])==12"),("acceptance['formalTests']==91","acceptance['formalTests']==40"),('len(rows)==8 and len(seen)==8 and not reused','len(rows)==5 and len(seen)==5 and not reused'),('all six teaching programs','both teaching programs'),('test_knowledge_graph_figures','test_retrieval_evaluation_figures'),('test_knowledge_graph_figure_bindings','test_retrieval_evaluation_figure_bindings'),("'render-knowledge-graph-examples.py',","'render-retrieval-evaluation-examples.py','render-knowledge-graph-examples.py',"),('14 numeric/geometry tests and36 responsive cases passed. Twelve selected current captures visually checked: seven identical to previously viewed images and five re-viewed final captures; TransE arrow revision retained.','9 numeric/geometry tests and12 responsive cases passed. Four selected current captures visually checked: two identical to viewed images and two re-viewed final captures; title and paragraph-wrap revisions retained.'),('14数值/几何与36响应式组合通过；12张当前选定图实看，其中7张与此前所看字节相同、5张最终图重新实看，TransE箭头修订已保全','9数值/几何与12响应式组合通过；4张当前选定图实看，其中2张与此前所看字节相同、2张最终图重新实看，标题与分段修订已保全'),('Registered six topics and eight new sources;','Registered two topics and five new sources;')]
    for a,b in replacements:assert a in source,a;source=source.replace(a,b)
    outputs['scripts/publish-retrieval-evaluation-014f.py']=source
    source=(R/'scripts/validate-knowledge-graph-stage.py').read_text()
    replacements=[('014e','014f'),('publish-knowledge-graphs-014f','publish-retrieval-evaluation-014f'),('test_knowledge_graph_figures','test_retrieval_evaluation_figures'),('test_knowledge_graph_figure_bindings','test_retrieval_evaluation_figure_bindings'),("'render-knowledge-graph-examples.py',","'render-retrieval-evaluation-examples.py','render-knowledge-graph-examples.py',"),('==91','==40'),("'formalTests':91","'formalTests':40"),(';91 tests',';40 tests')]
    for a,b in replacements:assert a in source,a;source=source.replace(a,b)
    outputs['scripts/validate-retrieval-evaluation-stage.py']=source
    for name,source in outputs.items():assert not (R/name).exists(),name;ast.parse(source)
    for name,source in outputs.items():
        with (R/name).open('x') as f:f.write(source)
    print('40 formal checks and publisher prepared; nothing frozen or published.')


if __name__=='__main__':main()
