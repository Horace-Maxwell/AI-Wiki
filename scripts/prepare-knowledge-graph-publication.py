"""Prepare six self-contained formal test suites and a one-use 014e publisher.

Preparation only. An isolated candidate must pass before any frozen payload exists.
"""
from pathlib import Path
import ast
import json
import re

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'
DETAILS = {
    'knowledge-graphs': ('Checked distinct identities, fact/source deduplication, open-world unknowns, explicit negative conflicts and all provenance pairs in a two-edge join. Application model, not RDF entailment.', '核不同身份、事实/来源去重、开放世界未知、显式否定冲突与两边连接的完整来源配对；应用模型，不冒称RDF蕴含。'),
    'rdf-sparql': ('Checked BGP joins against an independent Cartesian reference, repeated variables, bag projection, DISTINCT, empty-pattern identity, literal-term equality and blank-node scope. No SPARQL parser or complete conformance claim.', 'BGP与独立笛卡尔参照对照，核重复变量、多重集投影、DISTINCT、空模式单位解、字面量项相等及空白节点作用域；无SPARQL解析或完整符合性声明。'),
    'entity-linking': ('Checked hand TF-IDF cosine, alias priors, context reversal, no-candidate cases, omitted gold entities, thresholds and abstention. Given mentions and English word tokenizer; not BLINK training or a validated NIL classifier.', '手算TF-IDF余弦，核别名先验、上下文逆转、无候选、正确实体漏召回、阈值及拒绝；给定提及和英文分词，不冒称BLINK训练或已验证NIL分类器。'),
    'knowledge-graph-completion': ('Checked training-only two-hop/count features, known-positive filtering, raw/filtered MRR, target retention, three tie conventions and false negatives. Synthetic tail-only baseline; no original-paper model or benchmark reproduction.', '核仅训练的两跳/频次特征、已知正例过滤、原始/过滤MRR、目标保留、三种并列规约及假负例；合成尾预测基线，非原论文模型或基准复现。'),
    'transe': ('Checked all parameter gradients by finite differences, L2 norm rather than squared distance, shared-role accumulation, unit entity projection and the two-tail triangle bound. Full corruption-pair training with fixed steps; reported fit is training-only.', '逐参数有限差分核梯度，核L2范数而非平方、共享角色累加、单位实体投影与双尾三角界；固定步数全损坏配对训练，成绩仅训练拟合。'),
    'knowledge-graph-embeddings': ('Checked all DistMult/ComplEx gradients, native complex arithmetic, endpoint symmetry and imaginary antisymmetry, the ln2 lower bound, self-loop accumulation and stable logistic loss. Six authored directional labels,8/16 real parameters; no held-out or universal-expressivity proof.', '核DistMult/ComplEx全部梯度、原生复数运算、端点对称/纯虚反对称、ln2下界、自环累加和稳定逻辑损失；六个原创方向标签、8/16实参数，无留出成绩或通用表达定理证明。'),
}


def node(path, name):
    source = (R/path).read_text()
    value = next(n for n in ast.parse(source).body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name)
    return ast.get_source_segment(source, value)


def main():
    settings = json.loads((P/'settings-014e.json').read_text()); topics = tuple(settings)
    outputs = {}
    base = (R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
    publication = node('tests/test_two_tower_models_ml_articles.py', 'PublicationChecks')
    helper = node('editorial/pending-014/preflight-014e/test_knowledge_graphs.py', 'finite_difference')
    count = 14
    for topic, data in settings.items():
        lines = len((P/f"preflight-014e/{data['module']}.py").read_text().splitlines())
        head, replaced = re.subn(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'", f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}", base)
        assert replaced == 1
        head = head.replace('pending-011', 'pending-014')+'\narticle_module=m\n'
        algorithm = node('editorial/pending-014/preflight-014e/test_knowledge_graphs.py', data['testClass'])
        algorithm = re.sub(r'\b'+re.escape(data['module'])+r'\.', 'article_module.', algorithm)
        source = head+'\n'+helper+'\n\n'+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
        count += sum(n.name.startswith('test_') for cls in ast.parse(source).body if isinstance(cls, ast.ClassDef) for n in cls.body if isinstance(n, ast.FunctionDef))
        outputs[f'tests/test_{topic.replace("-", "_")}_ml_articles.py'] = source
    assert count == 91, count
    outputs['tests/test_knowledge_graph_figure_bindings_ml_articles.py'] = '''"""Production MDX knowledge-graph figures: no draft fallback."""
class ProductionKnowledgeGraphFigureChecks(__import__('test_knowledge_graph_figures').KnowledgeGraphFigureChecks):
    production=True
'''
    methods = {t: 'Single AI author. Scoped reading: '+' '.join(s['note']['en'] for s in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t, d in settings.items()}
    checks = {t: [dict(en=DETAILS[t][0], zh=DETAILS[t][1])] for t in topics}
    source = (R/'scripts/publish-recommendation-advanced-014d.py').read_text()
    start, end = source.index('METHODS='), source.index('\ndef sha')
    source = source[:start]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS={}\n'+source[end:]
    source = re.sub(r'^TOPICS=.*$', 'TOPICS='+repr(topics), source, count=1, flags=re.M)
    replacements = [
        ('014d', '014e'),
        ('render-recommendation-advanced-examples', 'render-knowledge-graph-examples'),
        ('test_recommendation_advanced_figures', 'test_knowledge_graph_figures'),
        ('test_recommendation_advanced_figure_bindings', 'test_knowledge_graph_figure_bindings'),
        ("evidence['totalTests']==71", "evidence['totalTests']==79"),
        ("len(browser['results'])==30", "len(browser['results'])==36"),
        ("acceptance['formalTests']==81", "acceptance['formalTests']==91"),
        ("len(rows)==7 and len(seen)==10 and reused=={'dpr-first-2020','pazzani-content-2007','burges-ranking-overview-2010'}", 'len(rows)==8 and len(seen)==8 and not reused'),
        ('all five teaching programs', 'all six teaching programs'),
        ('10 numeric/geometry tests and30 responsive cases passed. Ten selected final captures directly viewed.', '14 numeric/geometry tests and36 responsive cases passed. Twelve selected current captures visually checked: seven identical to previously viewed images and five re-viewed final captures; TransE arrow revision retained.'),
        ('10数值/几何与30响应式组合通过；实看10张最终选定图', '14数值/几何与36响应式组合通过；12张当前选定图实看，其中7张与此前所看字节相同、5张最终图重新实看，TransE箭头修订已保全'),
        ('Registered five topics and seven new sources; three exact reused sources;', 'Registered six topics and eight new sources;'),
    ]
    for before, after in replacements:
        assert before in source, before
        source = source.replace(before, after)
    outputs['scripts/publish-knowledge-graphs-014e.py'] = source
    source = (R/'scripts/validate-recommendation-advanced-stage.py').read_text()
    replacements = [('014d', '014e'), ('publish-recommendation-advanced-014e', 'publish-knowledge-graphs-014e'),
                    ('render-recommendation-advanced-examples', 'render-knowledge-graph-examples'),
                    ('test_recommendation_advanced_figures', 'test_knowledge_graph_figures'),
                    ('test_recommendation_advanced_figure_bindings', 'test_knowledge_graph_figure_bindings'),
                    ('==81', '==91'), ("'formalTests':81", "'formalTests':91"), (';81 tests', ';91 tests')]
    for before, after in replacements:
        assert before in source, before
        source = source.replace(before, after)
    outputs['scripts/validate-knowledge-graph-stage.py'] = source
    for path, source in outputs.items():
        assert not (R/path).exists(), path
        ast.parse(source)
    for path, source in outputs.items():
        with (R/path).open('x') as f: f.write(source)
    print('Prepared 91 formal checks and exact staged publisher; no registration/freeze.')


if __name__ == '__main__':
    main()
