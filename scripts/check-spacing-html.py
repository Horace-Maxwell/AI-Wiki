"""Snapshot/compare rendered article structure across the spacing-only build."""
from pathlib import Path
from html.parser import HTMLParser
import argparse,hashlib,json,re
VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
class Prose(HTMLParser):
 def __init__(self,text):
  super().__init__();self.depth=0;self.events=[];self.roots=0;self.feed(text)
 def handle_starttag(self,tag,attrs):
  if not self.depth and 'article-prose' in (dict(attrs).get('class') or '').split():self.depth=1;self.roots+=1;return
  if self.depth:
   self.events.append(['start',tag,attrs])
   if tag not in VOID:self.depth+=1
 def handle_startendtag(self,tag,attrs):
  self.handle_starttag(tag,attrs)
  if tag not in VOID:self.handle_endtag(tag)
 def handle_endtag(self,tag):
  if self.depth:
   self.depth-=1
   if self.depth:self.events.append(['end',tag])
 def handle_data(self,data):
  if self.depth:
   value=re.sub(r'\s','',data)
   if value:self.events.append(['text',value])
def sha(value):return hashlib.sha256(value.encode()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--baseline',type=Path,required=True);p.add_argument('--report',type=Path);a=p.parse_args()
 audit=json.loads(Path('editorial/pending-015/spacing-evidence-015b/ast-audit.json').read_text())
 slugs=sorted({Path(c['path']).stem for c in audit['changes']});result={}
 for slug in slugs:
  for locale in ('en','zh'):
   path=Path(f'dist/{locale}/wiki/{slug}/index.html');text=path.read_text();parsed=Prose(text);assert parsed.roots==1 and parsed.depth==0,path
   result[str(path)]=dict(htmlSHA256=sha(text),structureSHA256=sha(json.dumps(parsed.events)),
        codeAndMathSHA256=sha('\n'.join(re.findall(r'<pre\b.*?</pre>|<math\b.*?</math>',text,re.S))))
 if a.report:
  assert not a.report.exists();before=json.loads(a.baseline.read_text());assert before.keys()==result.keys()
  changed=[]
  for path,values in result.items():
   assert before[path]['structureSHA256']==values['structureSHA256'],('Non-spacing rendered structural change',path)
   assert before[path]['codeAndMathSHA256']==values['codeAndMathSHA256'],('Code or MathML changed',path)
   if before[path]['htmlSHA256']!=values['htmlSHA256']:changed.append(path)
  assert len(changed)==9 and all('/en/' in p for p in changed),changed
  a.report.write_text(json.dumps(dict(status='passed',pages=len(result),changedEnglishPages=changed,scope='Every affected English page and Chinese counterpart. Article DOM token structure/text equal ignoring whitespace; exact code and MathML HTML unchanged. Whole-file differences confined to9 English pages in this18-page set.',files=result),indent=2)+'\n')
  print('18 rendered pages checked; only9 English files changed; code and MathML preserved.')
 else:
  assert not a.baseline.exists();a.baseline.write_text(json.dumps(result,indent=2)+'\n');print('Saved18-page rendered baseline.')
if __name__=='__main__':main()
