"""One-time scoped prose fixes; preserve initial drafts and protected syntax."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[1];D=R/'editorial/pending-011/drafts-011m';B=R/'editorial/pending-011/draft-revisions-011m/prose-definitions'
B.mkdir(parents=True,exist_ok=False)
changes=[('neural-audio-codecs','zh','AW\u200b\u200bC1','AWC1'),('speech-metrics','zh','下面的算术平均先固定这些听者和片段：','设听者数为$L$、片段数为$M$；这里的$M$是片段数，不是前面WER的句数。下面的算术平均先固定这些听者和片段：'),('speech-metrics','en','The following arithmetic mean first fixes these listeners and clips:','Let $L$ count listeners and $M$ count clips; this $M$ denotes clips, not the sentence count used earlier for WER. The following arithmetic mean first fixes these listeners and clips:')]
for topic,lang,old,new in changes:
    p=D/topic/(lang+'.mdx');raw=p.read_text();assert raw.count(old)==1,(topic,lang,old)
    with (B/(topic+'.'+lang+'.mdx')).open('x') as out:out.write(raw)
    revised=raw.replace(old,new)
    for pattern in [r'^---\n.*?\n---\n',r'```.*?```',r'^\$\$\n.*?\n\$\$$',r'https://[^\s)]+']:
        assert re.findall(pattern,raw,re.S|re.M)==re.findall(pattern,revised,re.S|re.M),pattern
    p.write_text(revised)
(B/'REASON.md').write_text('''# 011m正文修正

2026-09-13。首次44项中编解码身份检查发现中文AWC1含两个零宽字符（43通过/1失败）；保留旧稿并移除。逐节双语检查另补评分公式L为听者数、M为片段数，明确此M不同于WER句数。正文display公式、程序、引用URL和frontmatter未变；内联定义只在评分两种语言同步增加。其他段落未批量替换。初始.body与compose只供溯源，不可重跑覆盖修正版。最终采用reviewed报告，不用initial散列冒充修后通过。
''')
print('Applied three scoped corrections; originals preserved.')
