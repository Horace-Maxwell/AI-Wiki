"""Preserve failed formal candidates and remove a test-local alias collision."""
from pathlib import Path
import json,hashlib,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def main():
 out=P/'publication-revisions-013g/module-binding';assert not out.exists();out.mkdir(parents=True)
 paths=[R/'scripts/prepare-prompting-publication.py',R/'scripts/validate-prompting-stage.py',R/'tests/test_prompt_engineering_ml_articles.py'];records={}
 for p in paths:
  shutil.copyfile(p,out/p.name);records[str(p.relative_to(R))]=hashlib.sha256(p.read_bytes()).hexdigest()
 p=paths[0];s=p.read_text();s=s.replace("algorithm=re.sub(r'\\b'+aliases[t]+r'\\.', 'm.',algorithm)","algorithm=re.sub(r'\\b'+aliases[t]+r'\\.', 'article_module.' if t=='prompt-engineering' else 'm.',algorithm)\n  if t=='prompt-engineering':h+='\\narticle_module=m\\n'")
 assert s!=p.read_text();p.write_text(s)
 p=paths[2];s=p.read_text();a=s.index('class Prompts');b=s.index('class PublicationChecks',a);s=s[:a]+'article_module=m\n\n'+s[a:b].replace('m.','article_module.')+s[b:];p.write_text(s)
 p=paths[1];s=p.read_text().replace('stage-013g-initial-','stage-013g-corrected-');p.write_text(s)
 (out/'manifest.json').write_text(json.dumps(dict(reason='Initial formal61 checks had2 errors because the generated module alias m collided with a local candidate-count loop variable. The independent prototype used pp and was unaffected. Only the generated prompt test uses article_module; no article/program/asset edits. Initial stage and logs retained. Apply refused before any production/frozen writes when the missing passed stage report was requested.',before=records),indent=2)+'\n')
 print('Formal test module collision fixed; manuscripts and programs unchanged.')
if __name__=='__main__':main()
