"""Repair the actual staged learning-objective failure before freezing.

Preserve every affected input, old checkpoints and failed-stage logs. Bodies,
programs, source objects and figures are unchanged. New validation is required.
"""
from pathlib import Path
import hashlib
import json
import shutil

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    dest = P/'contract-revisions-014e/objectives'; assert not dest.exists()
    assert 'Missing learning objectives knowledge-graphs' in (P/'stage-014e-initial-6.txt').read_text()
    objective = {
        'knowledge-graphs': ('Distinguish missing, refuted and conflicting claims, and explain why a workplace path does not establish residence.', '区分缺失、否定和冲突陈述，解释为什么工作地点路径不能证明居住地。'),
        'rdf-sparql': ('Predict empty-pattern and projection cardinalities, then account for intermediate rows and sorting in query cost.', '预测空模式与投影的结果数量，并在查询成本中计入中间行和排序。'),
        'entity-linking': ('Calculate the candidate-recall ceiling and report coverage separately from accepted-link accuracy.', '计算候选召回率给出的上限，分别报告覆盖率和已接受链接准确率。'),
        'knowledge-graph-completion': ('Compute three tie conventions and MRR, and identify why training corruptions can contain true but missing edges.', '计算三种并列约定和MRR，指出为什么训练损坏池可能包含缺失真边。'),
        'transe': ('Run norm-distance margin training, accumulate repeated entity roles and check the entity constraint after updates.', '运行范数距离间隔训练，累加实体的重复角色贡献，并在更新后检查实体约束。'),
        'knowledge-graph-embeddings': ('Prove the symmetric logistic-loss lower bound and check real-component gradients against numerical and complex arithmetic.', '证明对称评分的逻辑损失下界，用数值差分和复数运算核对实分量梯度。'),
    }
    inputs = [P/'settings-014e.json']+[P/f'drafts-014e/{t}/metadata.json' for t in objective]+[R/'scripts/publish-knowledge-graphs-014e.py', R/'scripts/validate-knowledge-graph-stage.py']
    records = {}
    for path in inputs:
        saved = dest/path.relative_to(R); saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, saved)
        records[str(path.relative_to(R))] = dict(before=sha(path), preserved=str(saved.relative_to(R)))
    settings = json.loads((P/'settings-014e.json').read_text())
    for topic, (en, zh) in objective.items():
        assert len(settings[topic]['objectives']) == 1
        settings[topic]['objectives'].append(dict(en=en, zh=zh))
        path = P/f'drafts-014e/{topic}/metadata.json'; metadata = json.loads(path.read_text())
        assert len(metadata[topic]['objectives']) == 1
        metadata[topic]['objectives'] = settings[topic]['objectives']
        path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+'\n')
    (P/'settings-014e.json').write_text(json.dumps(settings, ensure_ascii=False, indent=2)+'\n')
    path = R/'scripts/publish-knowledge-graphs-014e.py'; text = path.read_text()
    assert text.count('checkpoint-014e-integrated.json') == 1
    path.write_text(text.replace('checkpoint-014e-integrated.json', 'checkpoint-014e-integrated-objectives.json'))
    path = R/'scripts/validate-knowledge-graph-stage.py'; text = path.read_text()
    assert 'stage-014e-initial-' in text and 'schema-stage-014e.json' in text
    path.write_text(text.replace('stage-014e-initial-', 'stage-014e-reviewed-').replace('schema-stage-014e.json', 'schema-stage-014e-reviewed.json'))
    for name, row in records.items(): row['after'] = sha(R/name)
    with (P/'objective-repair-014e.json').open('x') as f:
        json.dump(dict(reason='Real stage content validation requires at least two learning objectives; each added objective describes existing substantive article material.', date='2026-09-23', files=records, scope='No body/code/math/source/figure changes. Initial draft/figure/integrated checkpoint inputs retain their original meaning; new checks required for current metadata.'), f, ensure_ascii=False, indent=2); f.write('\n')
    print('Six concrete second objectives recorded; failed inputs preserved; no publication.')


if __name__ == '__main__':
    main()
