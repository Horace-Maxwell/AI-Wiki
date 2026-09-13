"""One-time English prose spacing pass with protected syntax and old drafts.

Only 011l English prose spans are edited. Formulas, program, frontmatter,
HTML tags, link targets and reference identifiers must remain byte-identical.
"""
from pathlib import Path
import hashlib,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011l';V=P/'draft-revisions-011l/english-spacing'
protected=re.compile(r'```[\s\S]*?```|\$\$[\s\S]*?\$\$|\$[^$\n]+\$|`[^`\n]+`|<[^>]+>|^\[[^\]]+\]:[^\n]*|\]\[[^\]]+\]|\]\([^\)]+\)',re.M)
def sha(b):return hashlib.sha256(b).hexdigest()
def prose(text):
    text=re.sub(r'\b([A-Za-z]+)(\d+)',lambda m:m[0] if m[0] in ['L1','F0','Tacotron1','Tacotron2'] else m[1]+' '+m[2],text)
    text=re.sub(r'(?<=[A-Za-z])(?=\.[0-9]|[−±][0-9])',' ',text)
    text=re.sub(r'(?<=\d)(?=kHz\b|Hz\b|ms\b)',' ',text)
    text=re.sub(r'(?<=\d),(?=\d)',', ',text)
    text=re.sub(r'(?<![\w.])\.(?=\d)','0.',text)
    text=re.sub(r'(?<=[A-Za-z])(?=\[[0-9])',' ',text)
    return text
def main():
    assert not V.exists(),'Preserve the previous spacing pass';V.mkdir(parents=True);rows=[]
    for topic in ['text-to-speech','vocoder','wavenet','tacotron']:
        path=D/topic/'en.mdx';original=path.read_bytes();text=original.decode();front=re.match(r'^---\n.*?\n---\n',text,re.S)[0];body=text[len(front):]
        result=[];end=0
        for match in protected.finditer(body):result.extend([prose(body[end:match.start()]),match[0]]);end=match.end()
        result.append(prose(body[end:]));edited=front+''.join(result)
        assert protected.findall(body)==protected.findall(edited[len(front):]);assert edited.startswith(front)
        (V/(topic+'.en.mdx')).write_bytes(original);path.write_text(edited)
        rows.append(dict(topic=topic,before=sha(original),after=sha(edited.encode()),protectedSpans=len(protected.findall(body))))
    (V/'changes.json').write_text(json.dumps(dict(scope='English prose spacing only; preserved original drafts and all protected syntax',files=rows),indent=2)+'\n')
    (V/'REASON.md').write_text('# 英文正文数字间距\n\n初稿存在the2016、code50、0.5ms等粘连。仅处理英文普通正文跨度：数字前空格、单位前空格、列表逗号空格和小数前导零；保留L1/F0/Tacotron1/Tacotron2标记。frontmatter、公式、完整程序、HTML标签、链接目标和引用ID逐字保全。原四篇英文MDX与SHA在此，中文内容、数学数字和程序行为未变。初始.body保留写作输入，不能重跑compose覆盖最终MDX；后续检查针对编辑后的实际稿。\n')
    print('Edited four English prose files; protected syntax verified unchanged.')
if __name__=='__main__':main()
