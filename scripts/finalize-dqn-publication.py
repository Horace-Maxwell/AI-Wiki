"""Record final 014j acceptance only after reading the selected final page captures."""
from pathlib import Path
import hashlib
import importlib.util
import json
import shutil
import subprocess

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-014'
E = P / 'publication-evidence-014j'
BASE = '7137aabfb402921e9b1d95a9f0efa108ee996b7d'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    with path.open('x') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    output = P / 'publication-validation-014j.json'
    assert not output.exists()
    checks = [
        ('types', 'npm run check', 'Result (178 files)'),
        ('content', 'node --import tsx scripts/validate-content.ts --report', '"bilingualTopics": 700'),
        ('algorithms', ".venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'", 'Ran 6061 tests'),
        ('vitest', 'npm test', '60 passed'), ('prose', 'npm run lint:prose', 'Prose scan passed'),
        ('build', 'npm run build', 'Indexed 1400 pages'),
        ('links', '.venv/bin/python scripts/check-links.py', '6074 display equations verified across 1470 HTML pages'),
        ('e2e', 'AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/dqn.spec.ts', '3 passed'),
    ]
    commands = []
    for name, command, marker in checks:
        path = E / (name + '.txt')
        assert marker in path.read_text(), name
        commands.append(dict(command=command, exitCode=0, log=str(path.relative_to(R)), sha256=sha(path)))
    assert 'pass 2' in (E / 'types.txt').read_text()
    assert (E / 'algorithms.txt').read_text().rstrip().endswith('OK')
    coverage = json.loads((R / 'docs/coverage.json').read_text())
    assert coverage['actual']['bilingualTopics'] == 700 and coverage['actual']['articles'] == 1400
    stage = json.loads((P / 'stage-validation-014j.json').read_text())
    assert stage['status'] == 'passed' and stage['formalTests'] == 59
    for name, digest in stage['candidateFiles'].items():
        assert sha(R / name) == digest, name
    source_count = int(subprocess.check_output(['node', '--import', 'tsx', '--input-type=module', '-e',
        "import {sources} from './src/data/sources.ts';console.log(sources.length)"], cwd=R, text=True))
    assert source_count == 1541
    settings = json.loads((P / 'settings-014j.json').read_text())
    screenshots = []
    for topic in settings:
        for suffix in ['zh-article-mobile', 'en-article-desktop', 'zh-article-figure-390']:
            name = f'aiwiki-014j-{topic}-{suffix}.png'
            src, dst = Path('/private/tmp') / name, E / name
            assert src.exists() and not dst.exists()
            shutil.copy2(src, dst)
            screenshots.append(str(dst.relative_to(R)))
    spec = importlib.util.spec_from_file_location('dqn_preparer', R / 'scripts/prepare-dqn-publication.py')
    prep = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prep)
    quality = {}
    teaching = {
        'dqn': '四房间退出与延迟奖励过渡到所选动作梯度；106参数有限差分，四成功四失败保留；1/4096仅为固定动作偏好条件下的路径概率。',
        'experience-replay': '三槽位五写入解释有效大小/时间顺序，27批枚举解释7/9重复概率；全部历史均值2与保留均值3分清。',
        'target-networks': '本次使用与下次准备的目标分列，精确分数核软平均；独立存储/停止梯度与真实一次网络更新对应。',
    }
    for topic, row in settings.items():
        evidence = {
            'independence': '三题分别讲转移到梯度、采样缓存分布、目标参数时机；共享基础不重复主题。',
            'technical_precision': prep.DETAILS[topic][1],
            'understandability': teaching[topic], 'engagement': teaching[topic],
            'reproducibility': '30原型、42实际MDX、11图、53联合和59正式候选检查有重叠；三程序实际执行，无原型回退；另有独立精确算术。',
            'exercises': 'source-evidence-014j-drafts.md逐题列四问答的数值、条件与解释；并非只有选项正确性检查。',
            'bilingual': f'逐节论证、例子、数字、程序、四解释问答与引用对应，{row["formulas"]}公式块字节一致。',
            'sources': '两版DQN方法分别核读；固定Spinning Up相关源码与MIT许可只参考；Farama完整说明；Lin1992仅摘要历史，不当全文方法。原文印刷梯度/方差关系独立推导。',
            'visual': '本题中文手机、英文桌面、中文手机图三张最终截图实看；独立图两张选定捕获直接查看，六响应式组合通过；无整篇逐像素或其他浏览器主张。',
        }
        quality[topic] = dict(status='checked', reviewer='Single AI author, not independent human review',
                             qualityDimensions={k: dict(status='checked', evidence=v) for k, v in evidence.items()},
                             files={l: sha(R / f'src/content/articles/{l}/{topic}.mdx') for l in ['en', 'zh']})
    write(P / 'quality-review-014j.json', dict(date='2026-09-23', scope='Three substantive AI self-checks plus final rendered pages; not whole-edition acceptance.', topics=quality))
    doc = R / 'docs/research/014-dqn-publication.md'
    with doc.open('x') as f:
        f.write('''# 014j：DQN、经验回放、目标网络出版验收

2026-09-23；事实截点2026-09-04。新增三题六篇、18公式对、12解释问答对、三原创程序、12SVG和五有范围Source。累计700题/1400正文、1541Sources、623Python+1Prolog，第14批50/50。

## 内容与证据

DQN用真实1-8-8-2非线性网络连接选中动作损失与半梯度；可逆推的四状态环境保留八种子四成功四失败，不只报告成功轮。回放以三槽位/五写入区别物理与时间顺序，27批枚举得到7/9重复概率，保留均值3不冒充历史均值2。目标网络逐步区分本次使用与下次准备的参数，Fraction核Polyak系数，独立存储与终止屏蔽有实际测试。

[研究](../../editorial/pending-014/source-evidence-014j.md)、[原型](../../editorial/pending-014/prototype-review-014j.md)、[逐篇双语核查](../../editorial/pending-014/source-evidence-014j-drafts.md)给出实际范围。2013v1和2015Methods不混版本；原文梯度符号/方差分解按独立数学核对，未核游戏分数表或复现Atari。Farama说明终止/截断；Spinning Up固定2020提交只读相关段落与MIT许可，未执行/复制上游。Lin1992全文获取失败，仅出版方摘要用于早期归属。所有正文、程序和图均为原创组织，所有审校为单AI作者自查，非独立人工评审。

## 验收与局限

30原型、42实际MDX、11图、53联合及59正式候选检查存在重叠，不能相加当独立覆盖。八项隔离检查通过后冻结18payload，33候选文件与生产一致。全量6061算法检查、60Vitest、178类型文件和2KaTeX守卫通过；最终1400篇搜索索引、1470HTML及6074显示公式通过构建与链接检查。

三条双语E2E覆盖身份/公式/来源、别名及正文词搜索、同题语言切换、先修跳转、键盘锚点、测验、复制回调及390/768/1536布局。9张最终文章截图实看；独立图18组合与6张选定当前截图已核。Browser plugin not available，使用已装Chrome及仓库Playwright；复用4323，最终静态测试4325。复制回调用替身，未重测共享收藏/进度或其他浏览器；以上不是整版验收。

初版DQN集合花括号被MDX识别为JS表达式，保留原九文件后改列举文字；英文数字间距在保护代码/公式/引用的前提下整理。旧失败报告与修订保留。12SVG初次数值和响应式检查通过，冻结后正文未再改。[最终证据](../../editorial/pending-014/publication-validation-014j.json)、[质量记录](../../editorial/pending-014/quality-review-014j.json)、[保全](../../editorial/pending-014/preservation-014j-publication.json)绑定实际文件。私有准确SHA与CI另核，空CI不是成功。

## 未完成目标

仍缺300题/600正文、200实质论文导读及配套深化和整版验收。第15批首先规划Double DQN、dueling架构、优先回放和回报分布建模四题，见[015a](../../editorial/pending-015/intake-015a.md)；目前只有规划，不冒充研究或成稿。默认单代理，任一已知额度窗口剩余≤20%保存并暂停，当前周余60%，另一窗口未返回。
''')
    path = R / 'README.md'
    old = path.read_text()
    assert old.count('697 个主题的 1,394 篇') == 1
    path.write_text(old.replace('697 个主题的 1,394 篇', '700 个主题的 1,400 篇'))
    summary = '第14批DQN、经验回放、目标网络新增六篇、18公式对、12问答对、5新来源和12SVG，本批50/50。59正式候选后冻结18payload；6061算法、60Vitest、178类型文件、1400索引、1470HTML/6074公式及三双语E2E通过，9张最终页面截图实看。见[出版验收](research/014-dqn-publication.md)。累计700题/1400正文，仍缺300题/600正文、200实质导读与配套深化；开始第15批四种DQN扩展。'
    path = R / 'docs/PROGRESS.md'
    old = path.read_text()
    split = old.index('第14批探索与老虎机五题新增')
    first = old[:split]
    for a, b in [('697', '700'), ('1,394', '1,400'), ('620', '623'), ('第14批47/50', '第14批50/50')]:
        first = first.replace(a, b)
    path.write_text(first + summary + '\n\n' + old[split:])
    path = R / 'docs/QA.md'
    path.write_text('# 2026-09-23：014j三题完成，第14批50/50\n\n' + summary + '\n\n单AI自查；保留DQN失败种子和初版MDX修订，不把局部检查当整版完成。\n\n---\n\n' + path.read_text())
    handoff = '''# 014j三题出版验收完成；第14批50/50

累计700题/1400正文、1541Sources、623Python+1Prolog。新增六篇、18公式对、12问答对、五新Source、12SVG；59正式候选后冻结18payload，33候选文件等于生产。6061算法、60Vitest、178类型文件、三双语E2E及9最终截图实看通过。见[验收](../../docs/research/014-dqn-publication.md)。

禁止重跑014j build/configure/materialize/assemble/revise/integrate/prepare/publish覆盖冻结稿。当前候选checkpoint-014j-integrated.json与stage-validation-014j.json，最终publication-validation-014j.json。初版literal失败的九文件/补丁保留，reviewed和integrated报告分别对应各自输入。图figure-inputs-014j-initial.json的MDX哈希为插图前，其余图/数据不变，当前正文由figure-insertion记录可逆插图。18图浏览器组合通过、六选定图直接查看；最终文章九截图另行实看。DQN八种子四失败保留，Lin仅摘要，全部为单AI自查。

基线7137aabfb402921e9b1d95a9f0efa108ee996b7d；旧生产/来源/冻结/恢复payload保全，六旧稿只有可逆插图。复用4323、最终静态4325；私有准确SHA与CI另核，空CI不是成功。

下一阶段见[第15批入口](../pending-015/NEXT.md)及[intake-015a](../pending-015/intake-015a.md)。尚缺300题/600正文、200实质导读及配套深化/整版验收，完整目标继续。默认单代理，任一已知额度窗口剩余≤20%保存并暂停，当前周余60%，另一窗口未返回。

---

'''
    path = P / 'NEXT.md'
    path.write_text(handoff + path.read_text())
    with (R / 'editorial/pending-015/NEXT.md').open('x') as f:
        f.write('''# 第15批：先写四种DQN扩展

第14批50/50完成了记录范围内的写作与验收，全站700题/1400正文；整版仍未完成。前批证据见[014j验收](../../docs/research/014-dqn-publication.md)与[交接](../pending-014/NEXT.md)。

本批正式50题来自docs/batches/015.json。先按[intake-015a.md](intake-015a.md)研究double-dqn、dueling-dqn、prioritized-replay、distributional-rl四题；现只有问题规划，尚无新来源核读、程序或正文，不计完成。原论文/版本与开源固定提交核实后，沿研究→程序→完整中英→计算图→隔离候选→冻结出版→最终验收推进。

不得覆盖前14批冻结稿、源对象或纠错记录；新程序可参考014j原创教学环境，但独立保存。本批仍需完整双语和逐题四解释习题，失败种子不能删掉。200实质论文导读及配套深化也仍未完成。默认单代理，优先复用缓存和健康4323预览；任一已知额度窗口剩余≤20%保存并暂停，最近周余60%，另一窗口未知。
''')
    subprocess.run([str(R / '.venv/bin/python'), 'scripts/verify-publication-group.py', '--baseline', BASE,
                    '--pending', 'editorial/pending-014', '--group', '014j', '--output', 'editorial/pending-014/preservation-014j-publication.json'], cwd=R, check=True)
    files = {Path(__file__), doc, P / 'quality-review-014j.json', P / 'preservation-014j-publication.json',
             P / 'stage-validation-014j.json', P / 'checkpoint-014j-integrated.json', P / 'source-evidence-014j.md',
             P / 'source-evidence-014j-drafts.md', R / 'docs/coverage.json', R / 'tests/e2e/dqn.spec.ts'}
    files.update(E.iterdir())
    files.update(R / name for name in stage['candidateFiles'])
    for topic in settings:
        files.update((R / 'public/examples/generative' / topic).iterdir())
    write(output, dict(status='passed', date='2026-09-23', topics=3, articles=6, pairedEquations=18,
                       exercisePairs=12, newSources=5, svgFiles=12, formalCandidateTests=59,
                       algorithmRegressionTests=6061, vitestTests=60, typeCheckedFiles=178,
                       indexedArticles=1400, htmlPages=1470, displayEquations=6074, bilingualE2EFlows=3,
                       viewedPageScreenshots=screenshots, commands=commands,
                       scope='Exact frozen candidates and final publication;9 selected final page captures actually viewed. Single AI author, not independent human or whole-edition acceptance. Private backup/CI separate.',
                       files={str(p.relative_to(R)): sha(p) for p in sorted(files)}))
    print('Three final bilingual topics accepted;700/1000 total, batch014 complete in recorded scope.')


if __name__ == '__main__':
    main()
