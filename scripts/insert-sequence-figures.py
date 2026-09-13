"""One-time insertion of validated 011c figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={'machine-translation': ('The lexical model counts repeated source positions, updates a hand example and gives two output word orders equal probability. All calculations condition on output length; this is one translation component.', '词汇模型对重复源位置计数，更新手算例子，并给两种输出词序相同概率。全部计算以输出长度为条件，仅展示翻译的一个组件。'), 'seq2seq': ('A complete encoder-decoder learns 15 invented training reversals. The figure shows actual loss endpoints, three predictions and EOS status; length-4 generalization has not been measured.', '完整编码器—解码器学习15条虚构训练反转。图示真实损失端点、三个预测和EOS状态，尚未测量长度4泛化。'), 'teacher-forcing': ('Shifted targets and padding masks keep the answer out of its own input. A separate training example compares loss endpoints and full versus detached recurrent gradients.', '移位目标和补齐掩码避免把当前答案提前输入。另一个训练例子比较损失端点，以及完整和截断循环梯度的差异。'), 'exposure-bias': ('Exact two-state calculations show accumulation, recovery and a periodic boundary. A separate sampled-prefix counterexample changes the fitted conditional objective; these are teaching models, not language benchmarks.', '精确两态计算展示累积、恢复和周期边界。独立采样前缀反例改变了拟合的条件目标；这些是教学模型，不是语言基准。')}
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011c.json';patch=P/'figure-insertion-011c.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011c'/topic/(lang+'.mdx');before=path.read_text();assert 'data-sequence-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/nlp/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-sequence-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/nlp/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/nlp/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 8 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
