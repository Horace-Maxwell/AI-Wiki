"""Insert identical English display equations into fresh Chinese body templates.

This only copies explicitly numbered math blocks; it does not translate prose,
modify code, or overwrite any existing body. Validate every file before writing.
"""
from pathlib import Path
import argparse,json,re

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--settings',required=True,type=Path);p.add_argument('--drafts',required=True,type=Path);a=p.parse_args();outputs={}
 for topic,data in json.loads(a.settings.read_text()).items():
  folder=a.drafts/topic;en=(folder/'en.body').read_text();template=(folder/'zh.body.template').read_text();eq=re.findall(r'^\$\$\n(.*?)\n\$\$$',en,re.M|re.S)
  assert len(eq)==data['formulas'],topic
  assert re.findall(r'@@EQ(\d+)@@',template)==[str(i) for i in range(len(eq))],topic
  output=re.sub(r'@@EQ(\d+)@@',lambda m:'$$\n'+eq[int(m[1])]+'\n$$',template)
  assert '@@EQ' not in output and output.count('@@PROGRAM@@')==1
  path=folder/'zh.body';assert not path.exists(),('Refusing overwrite',path);outputs[path]=output
 for path,output in outputs.items():
  with path.open('x') as f:f.write(output)
 print(f'{len(outputs)} paired math bodies materialized; prose review remains required.')
if __name__=='__main__':main()
