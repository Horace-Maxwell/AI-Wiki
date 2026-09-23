"""Create six standalone original programs, refusing to replace any prototype."""
from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'

def main():
    templates=P/'program-templates-014h';dest=P/'preflight-014h';assert not dest.exists()
    original=(P/'preflight-014g/interaction.py').read_text();tree=ast.parse(original)
    arcade=ast.get_source_segment(original,next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Arcade'))
    outputs={}
    for name in ['monte_carlo','td_prediction','sarsa','n_step','traces','td_lambda']:
        text='"""Original '+name+' teaching example; synthetic episodes, not benchmark reproduction."""\nimport json\nimport math\nimport random\n\n\n'+(templates/'validation.txt').read_text()
        if name in ['monte_carlo','td_prediction','sarsa']:text+=arcade+'\n\n\n'
        if name=='monte_carlo':text+=(templates/'sampling.txt').read_text()
        text+=(templates/(name+'.txt')).read_text()+"\n\nif __name__=='__main__':\n    print(json.dumps(demo(),indent=2,allow_nan=False))\n"
        ast.parse(text);outputs[name]=text
    dest.mkdir()
    for name,text in outputs.items():
        with (dest/(name+'.py')).open('x') as f:f.write(text)
    print('Six standalone programs created; no manuscripts or publication.')

if __name__=='__main__':main()
