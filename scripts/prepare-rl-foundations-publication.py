"""Prepare six 014g production-only suites and guarded candidate publication."""
from pathlib import Path
import ast
import json
import re

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
DETAILS={
'reinforcement-learning':('Checked independent trace returns, stochastic branches, terminal versus cutoff flags, interface-only learning, seeds, counts and held-out evaluation. Three predefined rules, not general Q-learning; the model oracle is not used by the learner.','独立复算轨迹回报、随机分支、终止/截断、仅接口学习、种子、计数与独立评估。只搜索三条预定义规则，不冒充完整Q-learning；模型参照不参与学习。'),
'rewards-returns':('Checked finite backward returns against direct sums, discount endpoints, variable-length shift reversal, positive scaling, potential telescoping including nonzero endpoints, bootstrap cutoff and a tight geometric tail.','有限逆推对照直接求和，核折扣端点、变长平移反转、正缩放、含非零终点的势望远镜和、截断自举及紧几何尾界。'),
'policies-values':('Checked all deterministic policy values against independent rational elimination, v as the policy average of q, discounted occupancy by independent distribution accumulation, terminal mass and whole-policy versus per-visit mixing.','所有确定性策略值对照独立分数消元，核v为q的策略平均、占据分布独立累计、终止质量、整策略与逐到访混合。'),
'policy-evaluation':('Checked fixed-policy linear solves against fraction oracles, synchronous and in-place sweep order, each current residual certificate, zero discount, initial values and explicit budget failure. In-place updates retain the old diagonal component rather than performing exact row solves.','线性解对照分数参照，核同步/原地扫描顺序、每次当前残差证书、零折扣、初值及预算失败。原地保留旧对角分量，不冒充精确逐行求解。'),
'policy-iteration':('Checked every deterministic starting rule, the full two-improvement chain, value monotonicity, exact-tie incumbents, tolerance counterexample and residual bound. Floating-point tolerance is distinct from the exact finite-policy theorem.','核全部确定性初始规则、两次改进链、价值单调性、精确同分保留、容差反例及残差界；区分浮点容差与精确有限策略定理。'),
'value-iteration':('Checked full optimality backups, enumerated policy optimum, discount endpoints, unchanged early actions with changing values, every residual certificate, greedy-policy loss bound and budget failure. The policy-loss bound is derived in the article, not attributed to an unread source theorem.','核完整最优备份、枚举策略最优值、折扣端点、早期动作相同但值改变、每次残差证书、贪心损失界及预算失败；策略损失界在正文推导，不归到未读来源定理。'),
}


def node(path,name):
    text=(R/path).read_text();n=next(n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name)
    return ast.get_source_segment(text,n)


def main():
    settings=json.loads((P/'settings-014g.json').read_text());topics=tuple(settings);outputs={}
    base=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
    publication=node('tests/test_two_tower_models_ml_articles.py','PublicationChecks');count=12
    helper_path='editorial/pending-014/preflight-014g/test_rl_foundations.py'
    helpers='\n\n'.join(node(helper_path,n) for n in ['rational_value','check_model_validation'])
    for topic,data in settings.items():
        lines=len((P/f"preflight-014g/{data['module']}.py").read_text().splitlines())
        head,n=re.subn(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",base);assert n==1
        head=head.replace('pending-011','pending-014')+'\nimport random\narticle_module=m\n'
        # Replace name nodes only: dictionary keys such as 'values' must stay unchanged.
        class ModuleBinding(ast.NodeTransformer):
            def visit_Name(self,n):
                return ast.copy_location(ast.Name(id='article_module',ctx=n.ctx),n) if n.id==data['module'] else n
        algorithm=ast.unparse(ModuleBinding().visit(ast.parse(node(helper_path,data['testClass']))))
        source=head+'\n'+helpers+'\n\n'+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
        count+=sum(n.name.startswith('test_') for c in ast.parse(source).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
        outputs[f'tests/test_{topic.replace("-","_")}_ml_articles.py']=source
    assert count==96,count
    outputs['tests/test_rl_foundations_figure_bindings_ml_articles.py']='''"""Production RL figures; never use draft fallback."""
class ProductionRLFoundationFigures(__import__('test_rl_foundations_figures').RLFoundationFigures):
    production=True
'''
    source=(R/'scripts/publish-retrieval-evaluation-014f.py').read_text();start,end=source.index('METHODS='),source.index('\ndef sha')
    locators={t:d.get('sourceLocators',{}) for t,d in settings.items()}
    methods={t:'Single AI author. Scoped reading: '+' '.join(locators[t].get(s['id'],s['note']['en']) for s in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,d in settings.items()}
    checks={t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics}
    source=source[:start]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS='+repr(locators)+'\n'+source[end:]
    source=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),source,count=1,flags=re.M)
    replacements=[('014f','014g'),('retrieval-evaluation','rl-foundations'),('retrieval_evaluation','rl_foundations'),("evidence['totalTests']==36","evidence['totalTests']==84"),("len(browser['results'])==12","len(browser['results'])==36"),("acceptance['formalTests']==40","acceptance['formalTests']==96"),('len(rows)==5 and len(seen)==5 and not reused',"len(rows)==3 and len(seen)==4 and reused=={'rl-draft-2015'}"),('both teaching programs','all six teaching programs'),('9 numeric/geometry tests and12 responsive cases passed. Four selected current captures visually checked: two identical to viewed images and two re-viewed final captures; title and paragraph-wrap revisions retained.','12 numeric/geometry tests and36 responsive cases passed. Twelve selected current captures visually checked: eight byte-identical to viewed initial images and four reviewed final images; line-wrap revisions retained.'),('9数值/几何与12响应式组合通过；4张当前选定图实看，其中2张与此前所看字节相同、2张最终图重新实看，标题与分段修订已保全','12数值/几何与36响应式组合通过；12张当前选定图实看，其中8张与初图字节相同、4张最终图重新实看，分行修订已保全'),('Registered two topics and five new sources;','Registered six topics and three new sources;')]
    for a,b in replacements:assert a in source,a;source=source.replace(a,b)
    outputs['scripts/publish-rl-foundations-014g.py']=source
    source=(R/'scripts/validate-retrieval-evaluation-stage.py').read_text().replace('014f','014g').replace('retrieval-evaluation','rl-foundations').replace('retrieval_evaluation','rl_foundations').replace('==40','==96').replace("'formalTests':40","'formalTests':96").replace(';40 tests',';96 tests')
    outputs['scripts/validate-rl-foundations-stage.py']=source
    for name,source in outputs.items():assert not (R/name).exists(),name;ast.parse(source)
    for name,source in outputs.items():
        with (R/name).open('x') as f:f.write(source)
    print('96 formal candidate checks and source-scoped publisher prepared; no publication.')


if __name__=='__main__':main()
