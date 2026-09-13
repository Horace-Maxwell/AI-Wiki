"""One-time prerequisite and AP definition repair, preserving original inputs."""
from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[1]
D=R/'editorial/pending-011/drafts-011n/music-information-retrieval'
B=R/'editorial/pending-011/draft-revisions-011n/prerequisites-definitions'
B.mkdir(parents=True,exist_ok=False)
p=D/'metadata.json';raw=p.read_text();data=json.loads(raw)
assert data['music-information-retrieval']['prerequisites']==['stft','inner-product','norms']
(B/'metadata.json').write_text(raw)
data['music-information-retrieval']['prerequisites'][1]='inner-products'
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
changes={
 'en':('Given a complete ranking, let $\\chi(r)$ indicate whether rank $r$ is relevant and let $R$ count all relevant documents.', 'Given a complete ranking of $M$ candidate documents, let $\\chi(r)$ indicate whether rank $r$ is relevant and let $R$ count all relevant documents. Here $M$ counts documents, whereas in the earlier DTW equations it counted frames within one document.'),
 'zh':('给一份完整排序，令$\\chi(r)$表示第$r$项是否相关，$R$是相关文档总数。', '给一份含$M$个候选文档的完整排序，令$\\chi(r)$表示第$r$项是否相关，$R$是相关文档总数。这里$M$数文档个数，前面DTW式中的$M$则数一个文档内的帧数。')
}
for lang,(old,new) in changes.items():
 p=D/(lang+'.mdx');raw=p.read_text();assert raw.count(old)==1
 (B/('music-information-retrieval.'+lang+'.mdx')).write_text(raw)
 revised=raw.replace(old,new)
 for pattern in [r'^---\n.*?\n---\n',r'```.*?```',r'^\$\$\n.*?\n\$\$$',r'https://[^\s)]+']:
  assert re.findall(pattern,raw,re.S|re.M)==re.findall(pattern,revised,re.S|re.M)
 p.write_text(revised)
(B/'REASON.md').write_text('''# 011n先修与符号定义修正

2026-09-13。初始44项中MIR元数据引用了不存在的inner-product（43通过/1失败）。改为目录及双语正文均已存在的inner-products。逐节AI自查另发现AP式的M未定义，现两语均说明M为候选文档数，与DTW的文档内帧数区分。旧metadata及两篇MDX保留于此；frontmatter、显示公式、完整代码、引用URL不变。初始.body和compose保留，不可重跑覆盖最终稿。采用重新实际运行的reviewed报告，初始失败不得改写为成功。
''')
print('Applied prerequisite and bilingual AP definition repairs; originals preserved.')
