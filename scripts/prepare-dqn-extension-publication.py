"""Prepare formal production-bound checks and guarded 015a staging; never publish here."""
from pathlib import Path
import ast
import json
import re

R=Path(__file__).resolve().parents[1]
P=R/'editorial/pending-015'
DETAILS={
    'double-dqn':('Checked online selection/target evaluation, fixed-target all106-parameter finite differences, terminal and tie handling, exact16-case independent estimator arithmetic and unequal-mean underestimation. Distinguish random table updates in2010 from delayed correlated networks. Eight matched seeds retain four failed policies and equal mean returns0.4645; no Atari or general performance claim.',
                  '核在线选择/目标评价、106参数固定目标有限差分、终止/并列、16种独立噪声及不等均值低估。区分2010随机选表与相关延迟网络；八匹配种子保留四次失败，平均回报同为0.4645，不作Atari或普遍提升主张。'),
    'dueling-dqn':('Checked policy-weighted advantage versus arithmetic centering, value=head mean Q not max Q, remaining raw common-shift freedom, both-head shared backpropagation, all46-parameter finite differences and one-action degeneracy. Nine supplied supervised targets and1200 updates test a representation, not faster environment learning; activation storage and valid-action scope explicit.',
                   '核策略加权优势/算术中心化、V等于Q均值而非最大、raw公共平移自由度、双分支共享反传、46参数有限差分及单动作退化。九个固定监督目标、1200更新只测表示，不冒充环境学习加速；写明激活空间和有效动作范围。'),
    'prioritized-replay':('Checked positive raw priority versus sampling probability, half-open sum-tree boundaries, last repeated update, atomic numeric rejection, ring overwrites and finite counts. Raw beta1 IS restores the fixed-buffer uniform gradient expectation; global-max normalization rescales it and random batch normalization needs a different argument. Explicit O(N+B log N) teaching sampler and current rather than historical maximum; no guaranteed first visit.',
                          '核正原始优先级/概率区别、求和树半开边界、重复最后值、数值原子拒绝、环形覆盖和有限计数。原始beta1校正固定缓存均匀梯度期望，全局最大归一化仅缩放，随机批归一化需另论证。教学抽样O(N+B log N)，取当前而非历史最大，不保证首次访问。'),
    'distributional-rl':('Checked return distribution versus parameter posterior, fixed-policy contraction scope versus control, categorical support/softmax, exact-atom and terminal mass, clipping and interpolation moments, cross-entropy/logit finite differences and entropy floor. Forty random projections match an independent triangular-basis oracle. Five-atom fixed-target optimization is not full C51/Atari or a neural convergence proof.',
                         '核回报分布/参数后验、固定策略收缩与控制区别、分类支持/softmax、整数原子/终止质量、截断与插值矩、交叉熵梯度及熵下界。40随机投影与独立三角基一致；五原子固定目标优化不作完整C51/Atari或神经收敛证明。'),
}


def node(path,name):
    text=(R/path).read_text()
    item=next(n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name)
    return ast.get_source_segment(text,item)


def main():
    settings=json.loads((P/'settings-015a.json').read_text());topics=tuple(settings);outputs={}
    base=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
    publication=node('tests/test_two_tower_models_ml_articles.py','PublicationChecks')
    helper='editorial/pending-015/preflight-015a/test_prototypes.py'
    count=14
    for topic,data in settings.items():
        lines=len((P/f'preflight-015a/{data["module"]}.py').read_text().splitlines())
        head,n=re.subn(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",
                       f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",base)
        assert n==1
        head=head.replace('pending-011','pending-015')+'\nimport random\narticle_module=m\n'

        class Binding(ast.NodeTransformer):
            def visit_Name(self,item):
                return ast.copy_location(ast.Name(id='article_module',ctx=item.ctx),item) if item.id==data['module'] else item

        algorithm=ast.unparse(Binding().visit(ast.parse(node(helper,data['testClass']))))
        extra=ast.unparse(Binding().visit(ast.parse(node(helper,'constant_network')))) if topic=='double-dqn' else ''
        source=head+'\n'+extra+'\n'+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
        count+=sum(n.name.startswith('test_') for c in ast.parse(source).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
        outputs[f'tests/test_{topic.replace("-","_")}_ml_articles.py']=source
    assert count==80
    outputs['tests/test_dqn_extension_figure_bindings_ml_articles.py']='''"""Production DQN extension figures; never fall back to manuscripts."""
class ProductionDQNExtensionFigures(__import__('test_dqn_extension_figures').DQNExtensionFigures):
    production=True
'''
    substitutions=[('pending-014','pending-015'),('014j','015a'),
        ('publish-dqn-015a.py','publish-dqn-extension-015a.py'),
        ('render-dqn-examples.py','render-dqn-extension-examples.py'),
        ('check-dqn-manuscript-math.py','check-dqn-extension-manuscript-math.py'),
        ('test_dqn_figures.py','test_dqn_extension_figures.py'),
        ('test_dqn_figure_bindings_ml_articles','test_dqn_extension_figure_bindings_ml_articles')]
    source=(R/'scripts/publish-dqn-014j.py').read_text()
    for old,new in substitutions:source=source.replace(old,new)
    start,end=source.index('METHODS='),source.index('\ndef sha')
    methods={t:'Single AI author. Scoped reading: '+' '.join(s['note']['en'] for s in d['sources'])+
               f" {d['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,d in settings.items()}
    source=source[:start]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics})+'\nSOURCE_LOCATORS={}\n'+source[end:]
    source=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),source,count=1,flags=re.M)
    for old,new in [
        ("evidence['totalTests']==53","evidence['totalTests']==72"),
        ("len(browser['results'])==18","len(browser['results'])==24"),
        ("acceptance['formalTests']==59","acceptance['formalTests']==80"),
        ('len(rows)==5 and len(seen)==5 and not reused','len(rows)==6 and len(seen)==6 and not reused'),
        ('all three teaching programs','all four teaching programs'),
        ('Registered three topics and five new sources','Registered four topics and six new sources'),
        ('11 numeric/geometry tests and18 responsive cases','14 numeric/geometry tests and24 current responsive cases'),
        ('All six selected current captures directly viewed. Browser inputs bound by SHA before integration.',
         'All eight selected current captures directly viewed. Two unchanged groups retain initial captures, two revised groups use new captures; actual assets and manuscripts are SHA bound.'),
        ('11数值/几何与18响应式组合通过；六张选定当前截图均直接实看；浏览器输入由插图前SHA绑定',
         '14数值/几何与24个当前响应式组合通过；八张选定当前截图均实看；两组未变图保留初次捕获，两组改图使用新捕获，实际资产及稿件SHA绑定')]:
        assert old in source,old
        source=source.replace(old,new)
    outputs['scripts/publish-dqn-extension-015a.py']=source
    source=(R/'scripts/validate-dqn-stage.py').read_text()
    for old,new in substitutions:source=source.replace(old,new)
    source=source.replace('==59','==80').replace("'formalTests':59","'formalTests':80").replace(';59 tests',';80 tests')
    old="'scripts/check-dqn-extension-manuscript-math.py','--output'"
    assert old in source
    source=source.replace(old,"'scripts/check-dqn-extension-manuscript-math.py','--production','--output'")
    outputs['scripts/validate-dqn-extension-stage.py']=source
    for path,text in outputs.items():
        assert not (R/path).exists(),path
        ast.parse(text)
    for path,text in outputs.items():
        with (R/path).open('x') as f:f.write(text)
    print('80 formal production-bound checks and guarded publisher prepared; no publication.')


if __name__=='__main__':main()
