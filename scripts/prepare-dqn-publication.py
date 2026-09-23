"""Prepare 59 formal checks and a guarded publisher for the final three 014j topics."""
from pathlib import Path
import ast
import json
import re

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-014'
DETAILS = {
    'dqn': ('Checked nonlinear two-hidden-layer network, all106 parameter finite differences, selected-action half-squared loss, terminal masking and actual next observation, four-state backward oracle and gradient-clock target copies. Eight fixed seeds include four early-exit failures; path probability is conditional on fixed action preferences, not an exact diagnosis or Atari reproduction.',
            '核双隐藏层非线性网络、106参数有限差分、所选动作半平方损失、终止屏蔽与实际下一观测、四状态逆推及梯度步复制。八固定种子保留四次提前退出失败，路径概率以固定动作偏好为条件，不当精确诊断或Atari复现。'),
    'experience-replay': ('Checked ring capacity, valid size, overwrite/time order, immutable scalar records, with/without-replacement protocols, exhaustive27 triples and cache-mean expectation. Conditional empirical sampling is not fresh independent environment data; Lin1992 reading supports historical attribution at abstract scope only.',
                          '核环形容量、有效大小、覆盖与时间顺序、不可变标量行、有/无放回、穷举27三元组及缓存均值期望。条件经验抽样不当新独立环境数据；Lin1992只在摘要范围支持历史归属。'),
    'target-networks': ('Checked independent parameter storage, online-only semi-gradient, hard-copy after-update clock, tau/rho convention, Fraction-based Polyak recurrence, terminal target and variance identity. Prescribed scalar path is not a learning curve; one fixed-batch descent step is not a convergence proof.',
                        '核独立参数存储、仅在线半梯度、更新后硬复制时钟、tau/rho约定、分数Polyak递推、终止目标和方差恒等式。规定标量路径不是学习曲线，固定批次一次下降不是收敛证明。'),
}


def node(path, name):
    text = (R / path).read_text()
    n = next(n for n in ast.parse(text).body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name)
    return ast.get_source_segment(text, n)


def main():
    settings = json.loads((P / 'settings-014j.json').read_text())
    topics = tuple(settings)
    outputs = {}
    base = (R / 'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
    publication = node('tests/test_two_tower_models_ml_articles.py', 'PublicationChecks')
    helper = 'editorial/pending-014/preflight-014j/test_prototypes.py'
    count = 11
    for topic, data in settings.items():
        lines = len((P / f'preflight-014j/{data["module"]}.py').read_text().splitlines())
        head, n = re.subn(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",
                         f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}", base)
        assert n == 1
        head = head.replace('pending-011', 'pending-014') + '\nimport random\nfrom dataclasses import FrozenInstanceError\narticle_module=m\n'

        class Binding(ast.NodeTransformer):
            def visit_Name(self, item):
                return ast.copy_location(ast.Name(id='article_module', ctx=item.ctx), item) if item.id == data['module'] else item

        algorithm = ast.unparse(Binding().visit(ast.parse(node(helper, data['testClass']))))
        extra = ast.unparse(Binding().visit(ast.parse(node(helper, 'row')))) if topic == 'experience-replay' else ''
        source = head + '\n' + extra + '\n' + algorithm + '\n\n' + publication + "\n\nif __name__=='__main__':unittest.main()\n"
        count += sum(n.name.startswith('test_') for c in ast.parse(source).body if isinstance(c, ast.ClassDef) for n in c.body if isinstance(n, ast.FunctionDef))
        outputs[f'tests/test_{topic.replace("-", "_")}_ml_articles.py'] = source
    assert count == 59
    outputs['tests/test_dqn_figure_bindings_ml_articles.py'] = '''"""Production DQN figures; never fall back to manuscripts."""
class ProductionDQNFigures(__import__('test_dqn_figures').DQNFigures):
    production=True
'''
    source = (R / 'scripts/publish-bandit-014i.py').read_text().replace('014i', '014j').replace('bandit', 'dqn')
    start, end = source.index('METHODS='), source.index('\ndef sha')
    methods = {t: 'Single AI author. Scoped reading: ' + ' '.join(s['note']['en'] for s in d['sources']) +
               f" {d['formulas']} paired equations and four explained exercises. " + DETAILS[t][0] for t, d in settings.items()}
    source = source[:start] + 'METHODS=' + repr(methods) + '\nCHECKS=' + repr({t: [dict(en=DETAILS[t][0], zh=DETAILS[t][1])] for t in topics}) + '\nSOURCE_LOCATORS={}\n' + source[end:]
    source = re.sub(r'^TOPICS=.*$', 'TOPICS=' + repr(topics), source, count=1, flags=re.M)
    replacements = [
        ("evidence['totalTests']==82", "evidence['totalTests']==53"),
        ("len(browser['results'])==30", "len(browser['results'])==18"),
        ("acceptance['formalTests']==92", "acceptance['formalTests']==59"),
        ("len(rows)==4 and len(seen)==5 and reused=={'rl-draft-2015'}", "len(rows)==5 and len(seen)==5 and not reused"),
        ('all five teaching programs', 'all three teaching programs'),
        ('Registered five topics and four new sources', 'Registered three topics and five new sources'),
        ('12 numeric/geometry tests and30 responsive cases', '11 numeric/geometry tests and18 responsive cases'),
        ('Ten selected current captures inspected: seven final captures directly viewed, three byte-identical to directly viewed earlier captures; actual byte identity checked.', 'All six selected current captures directly viewed.'),
        ('12数值/几何与30响应式组合通过；10张当前选定图核看，7张最终图直接查看，3张与此前所看图字节一致并实际核对', '11数值/几何与18响应式组合通过；六张选定当前截图均直接实看'),
    ]
    for old, new in replacements:
        assert old in source, old
        source = source.replace(old, new)
    outputs['scripts/publish-dqn-014j.py'] = source
    source = (R / 'scripts/validate-bandit-stage.py').read_text().replace('014i', '014j').replace('bandit', 'dqn')
    source = source.replace('==92', '==59').replace("'formalTests':92", "'formalTests':59").replace(';92 tests', ';59 tests')
    outputs['scripts/validate-dqn-stage.py'] = source
    for path, text in outputs.items():
        assert not (R / path).exists(), path
        ast.parse(text)
    for path, text in outputs.items():
        with (R / path).open('x') as f:
            f.write(text)
    print('59 formal checks and guarded publisher prepared; no publication.')


if __name__ == '__main__':
    main()
