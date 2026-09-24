"""Retain reviewed drafts, then make workspace costs and a support-choice exercise explicit."""
from pathlib import Path
import hashlib
import json
import shutil

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-015'
A = P / 'draft-revisions-015a/teaching-details'
assert not A.exists()
A.mkdir(parents=True)
edits = {
    ('dueling-dqn', 'en'): [('Batching multiplies the main forward/backward work by B.',
        'Batching multiplies the main forward/backward work by B; intermediate activations require O(B(h+m)) storage besides inputs and parameters.')],
    ('dueling-dqn', 'zh'): [('主要批前向/反向成本再乘B。',
        '主要批前向/反向成本再乘B；除输入和参数外，中间激活存储为O(B(h+m))。')],
    ('distributional-rl', 'en'): [
        ('Projection costs O(N): each input atom contributes to at most two outputs.',
         'Projection costs O(N) time and O(N) working space: each input atom contributes to at most two outputs.'),
        ('3. With reward 3 and discount 0.5, can projection preserve the unclipped mean 3 on a support ending at 2?',
         '3. With reward 3 and discount 0.5, can projection preserve the unclipped mean 3 on a support ending at 2? What support change could avoid this clipping, and what is the tradeoff at fixed atom count?'),
        ('This is a representational limit, not an optimizer failure.',
         'This is a representational limit, not an optimizer failure. Extending the support to include both transformed positions 2 and 4 avoids this particular clipping; keeping the atom count fixed widens spacing and reduces resolution.')],
    ('distributional-rl', 'zh'): [
        ('投影为O(N)，每个输入原子至多贡献给两个输出；',
         '投影时间与工作空间均为O(N)，每个输入原子至多贡献给两个输出；'),
        ('3. 奖励3、折扣0.5时，支持上限为2，投影还能保留未截断均值3吗？',
         '3. 奖励3、折扣0.5时，支持上限为2，投影还能保留未截断均值3吗？怎样改变支持可避免这次截断？固定原子数又有什么代价？'),
        ('这是表示范围限制，不是优化器失败。',
         '这是表示范围限制，不是优化器失败。把支持扩大到同时包含变换后位置2、4，可避免这次截断；但原子数固定时，间距扩大，分辨率降低。')],
}
changes = []
for (topic, lang), replacements in edits.items():
    for name in [lang+'.body', lang+'.mdx'] + (['zh.body.template'] if lang == 'zh' else []):
        path = P / 'drafts-015a' / topic / name
        text = path.read_text()
        for old, new in replacements:
            assert text.count(old) == 1
            text = text.replace(old, new)
        dst = A / topic / name
        dst.parent.mkdir(exist_ok=True)
        shutil.copy2(path, dst)
        path.write_text(text)
        changes.append(dict(file=str(path.relative_to(R)), before=hashlib.sha256(dst.read_bytes()).hexdigest(),
                            after=hashlib.sha256(path.read_bytes()).hexdigest()))
(A / 'reason.json').write_text(json.dumps(dict(
    reason='Make dense-network activation and projection workspace explicit; extend the clipping exercise into a concrete support/resolution design choice.',
    scope='Paired explanatory additions only; code, display equations, numerical outputs, metadata and sources unchanged.',
    reviewer='Single AI author self-check', changes=changes), ensure_ascii=False, indent=2)+'\n')
print('Teaching details added with prior versions retained.')
