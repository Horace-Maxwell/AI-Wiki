"""Retain the first spacing pass and protect scientific notation during exact prose insertion."""
from pathlib import Path
import hashlib,json,re,shutil,importlib.util
R=Path(__file__).resolve().parents[1];C=R/'editorial/corrections/013g-english-spacing';P=R/'editorial/pending-013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=C/'scientific-notation-revision';assert not out.exists();out.mkdir()
 manifest=json.loads((C/'manifest.json').read_text());names=['scripts/correct-prompting-prose-spacing.py','src/data/reviews.json','editorial/pending-013/quality-review-013g.json']+[n for n in manifest['files'] if n.startswith('src/content/')]
 for name in names:
  dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/name,dest)
 shutil.copyfile(C/'manifest.json',out/'manifest.json');shutil.copyfile(C/'prose.patch',out/'prose.patch')
 p=R/'scripts/correct-prompting-prose-spacing.py';s=p.read_text();s=s.replace("|(?<!\\w)\\d+(?:\\.\\d+)?[eE][+-]?\\d+'","'")
 a=" ranges += [m.span() for m in re.finditer(pattern,text)]";assert a in s;s=s.replace(a,a+"\n ranges += [(m.start()+1,m.end()) for m in re.finditer(r'\\d+(?:\\.\\d+)?[eE][+-]?\\d+',text)]")
 s=s.replace("r'(?<=[A-Za-z%]),(?=\\d)'","r'(?<=[A-Za-z%]),(?=\\d)',r'(?<=[A-Za-z])(?=−\\d)'")
 a=' out=text\n';assert a in s
 s=s.replace(a,""" for phrase in ['as`true`','reject`true`','inJune']:
  for match in re.finditer(re.escape(phrase),text):positions.add(match.start()+(2 if phrase!='reject`true`' else 6))
 out=text
""")
 p.write_text(s)
 spec=importlib.util.spec_from_file_location('corrector',p);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 import difflib
 patch=[]
 for name,item in manifest['files'].items():
  if 'insertedSpaceOffsets' not in item:continue
  original=(R/item['original']).read_text();new,offsets=module.spaced(original)
  assert new.replace(' ','')==original.replace(' ','')
  assert '1 e-6' not in new
  for pattern in [r'^---\n[\s\S]*?\n---',r'```[\s\S]*?```',r'\$\$[\s\S]*?\$\$',r'\$[^$\n]+\$',r'`[^`\n]*`',r'https?://[^\s)]+',r'\d+(?:\.\d+)?[eE][+-]?\d+']:
   assert re.findall(pattern,original)==re.findall(pattern,new),(name,pattern)
  (R/name).write_text(new);item['insertedSpaceOffsets']=offsets;item['after']=sha(R/name)
  patch.extend(difflib.unified_diff(original.splitlines(True),new.splitlines(True),fromfile=name+' (frozen)',tofile=name))
 reviews_path=R/'src/data/reviews.json';reviews=json.loads(reviews_path.read_text());qpath=P/'quality-review-013g.json';quality=json.loads(qpath.read_text())
 for t in module.TOPICS:
  reviews[t]['files']['en']=sha(R/f'src/content/articles/en/{t}.mdx');quality['topics'][t]['files']=reviews[t]['files']
 reviews_path.write_text(json.dumps(reviews,ensure_ascii=False,indent=2)+'\n');qpath.write_text(json.dumps(quality,ensure_ascii=False,indent=2)+'\n')
 for name in ['src/data/reviews.json','editorial/pending-013/quality-review-013g.json']:manifest['files'][name]['after']=sha(R/name)
 (C/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n');(C/'prose.patch').write_text(''.join(patch))
 (out/'reason.md').write_text('# 空格修订的直接复核\n\n逐条查看初次160插入点时发现，原文is1e-6的科学计数法因前接单词，未被带词边界的保护表达式捕获，误插成1 e-6。保留初次全部产物，科学计数法内部现单独保护、允许其前方空格；再补明确的负数前、as/reject与行内true间、in June空格。所有数字串、公式、代码、URL和行内字面值逐项相同。此处是实际复核后的修正，不宣称初次排版已通过最终验收。\n')
 print('Scientific notation intact; final prose inserts spaces only, with all protected tokens unchanged.')
if __name__=='__main__':main()
