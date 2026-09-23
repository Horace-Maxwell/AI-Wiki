"""Materialize four standalone programs from reviewed original 014g fragments.

The interaction and returns programs are already standalone. No upstream code.
"""
from pathlib import Path
import ast

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'


def main():
    templates=P/'program-templates-014g';prefix=(templates/'mdp-core.txt').read_text();outputs={}
    for name in ['values','evaluation','policy_iteration','value_iteration']:
        path=P/'preflight-014g'/(name+'.py');assert not path.exists()
        outputs[path]=prefix+(templates/(name+'.txt')).read_text();ast.parse(outputs[path])
    for path,text in outputs.items():
        with path.open('x') as f:f.write(text)
    print('Four self-contained MDP programs prepared; no manuscript or publication.')


if __name__=='__main__':main()
