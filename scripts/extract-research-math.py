"""Offline reading aid: retain each arXiv math element's TeX alttext once.

Input explicit cached HTML files. Create fresh .math.txt files beside them;
never execute HTML or claim that extraction is substantive reading.
"""
from pathlib import Path
import argparse,importlib.util
spec=importlib.util.spec_from_file_location('pages',Path(__file__).with_name('cache-research-pages.py'));pages=importlib.util.module_from_spec(spec);spec.loader.exec_module(pages)
class MathText(pages.TextOnly):
 def __init__(self):super().__init__();self.in_math=False
 def handle_starttag(self,tag,attrs):
  if tag=='math':
   assert not self.in_math;tex=dict(attrs).get('alttext');assert tex is not None,'Math lacks TeX alttext'
   self.parts.append('$'+tex+'$');self.in_math=True
  elif not self.in_math:super().handle_starttag(tag,attrs)
 def handle_endtag(self,tag):
  if tag=='math':self.in_math=False
  elif not self.in_math:super().handle_endtag(tag)
 def handle_data(self,data):
  if not self.in_math:super().handle_data(data)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('html',nargs='+',type=Path);a=p.parse_args()
 for path in a.html:
  parser=MathText();parser.feed(path.read_text());assert not parser.in_math
  target=path.with_suffix('.math.txt')
  with target.open('x') as f:f.write(parser.result())
  print(target.name)
