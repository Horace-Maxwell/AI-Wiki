"""Preserve initial 015a text and clarify the random table choice in Double Q-learning."""
from pathlib import Path
import hashlib
import json
import shutil

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-015'
D = P / 'drafts-015a/double-dqn'
A = P / 'draft-revisions-015a/random-table-choice'
assert not A.exists()
A.mkdir(parents=True)
edits = {
    'en': ('The 2010 tabular algorithm instead alternates which of two tables is updated using separate estimation roles.',
           'The 2010 tabular algorithm instead randomly chooses which of two tables to update, using separate selection and evaluation roles.'),
    'zh': ('2010年的表格算法则交替更新两个表中的一个，并分配不同估计角色；',
           '2010年的表格算法则随机选择更新两个表中的一个，分别承担选择与评价角色；'),
}
changes = []
for lang, (old, new) in edits.items():
    names = [lang + '.body', lang + '.mdx'] + (['zh.body.template'] if lang == 'zh' else [])
    for name in names:
        path = D / name
        text = path.read_text()
        assert text.count(old) == 1
        shutil.copy2(path, A / name)
        path.write_text(text.replace(old, new))
        changes.append(dict(file=str(path.relative_to(R)),
                            before=hashlib.sha256((A / name).read_bytes()).hexdigest(),
                            after=hashlib.sha256(path.read_bytes()).hexdigest()))
record = dict(reason='Alternates / 交替 could imply a deterministic schedule. The scoped 2010 algorithm randomly chooses the table to update.',
              source='Double Q-learning2010 PDF2–4 algorithm narrative; prior scoped reading in source-evidence-015a.md',
              scope='One paired prose clarification; formulas, code, quiz, examples, exercise answers and references unchanged.',
              reviewer='Single AI author self-check; not independent peer review', changes=changes)
(A / 'reason.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
print('Initial Double DQN wording retained; random table choice clarified in both languages.')
