"""Bind six substantive author reviews to the final frozen bilingual bytes."""
from pathlib import Path
import hashlib
import json

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    output = P/'quality-review-014e.json'; assert not output.exists()
    settings = json.loads((P/'settings-014e.json').read_text())
    reviews = json.loads((R/'src/data/reviews.json').read_text())
    stage = json.loads((P/'stage-validation-014e.json').read_text())
    assert stage['status'] == 'passed' and stage['formalTests'] == 91
    for name, digest in stage['candidateFiles'].items(): assert sha(R/name) == digest
    cases = {
        'knowledge-graphs': ('图的身份/陈述/证据，区别抽取与预测。', '同名两ID不合并，6行/4事实/5断言，两条证据路径不推出住址。'),
        'rdf-sparql': ('标准项与查询绑定，区别完整SPARQL实现与图谱语义总论。', '5事实→2解→2投影行→1DISTINCT；同数值不等同项，跨文件b0不合并。'),
        'entity-linking': ('给定提及的候选召回、消歧和拒绝，区别提及检测/BLINK复现。', 'Mercury三种上下文选三个ID，正确候选漏召回后排序无法恢复；拒绝不证明NIL。'),
        'knowledge-graph-completion': ('缺边评分及评估协议，区别查询与具体嵌入架构。', '分数不变MRR0.75→1来自过滤；平均排名倒数2/7不等于平均倒数；测试标签不进入特征。'),
        'transe': ('平移算子与范数间隔训练，区别对角/复数乘法评分。', '30全损坏配对训练loss0.597861→0；单位实体和非单位关系；双尾误差和限制尾间距。'),
        'knowledge-graph-embeddings': ('关系算子的表达限制，区别TransE与补全协议。', 'DistMult对称对立标签数据loss≥ln2；ComplEx实展开与原生复数相同；8/16实参数、无留出结论。'),
    }
    result = {}
    for topic, spec in settings.items():
        review = reviews[topic]
        for lang, digest in review['files'].items(): assert sha(R/f'src/content/articles/{lang}/{topic}.mdx') == digest
        scope, example = cases[topic]
        dimensions = dict(independence=scope, technical_precision=review['checks'][0]['zh'],
            understandability='从具体例子进入变量/假设/推导；复杂度对应实际循环，来源方法与原创简化逐项分开。',
            engagement=example,
            reproducibility='41原型、65实际MDX、14图和91正式候选通过；各阶段有重叠。三模型全梯度有限差分、独立连接/原生复数参照、边界与实际训练。',
            exercises='四类问答均有推理答案，逐题核对；没有把阅读完成等同掌握。',
            bilingual=f"逐节论点/条件/数值/来源完整对应，{spec['formulas']}对公式、四问答对及同一程序；公式复制不代替翻译审校。",
            sources='source-evidence-014e.md记录实际页/节；八新Source、四GitHub固定版本只读选定README/许可开头；Semantics只缓存未用；未复现公共基准或复制受限代码。',
            visual='24SVG/36响应式组合通过，12选定当前图实看。TransE箭头语义修订保留原图并增方向检查；完整文章浏览器验收另记。')
        result[topic] = dict(status='checked', reviewer='Single AI author; not independent human review',
                             qualityDimensions={k: dict(status='checked', evidence=v) for k, v in dimensions.items()}, files=review['files'])
    with output.open('x') as f:
        json.dump(dict(date='2026-09-23', scope='Six substantive AI author checks, frozen program/data and isolated visual review. Not whole-edition completion; final full-page acceptance is separate.', topics=result), f, ensure_ascii=False, indent=2); f.write('\n')
    print('Six source-specific quality records bound to frozen article hashes.')


if __name__ == '__main__': main()
