import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


def make_notebook():
    sources=[('setup','values = [1, 3, 8]\nscale = 2'),
             ('compute','result = scale * sum(values) / len(values)\nprint(result)'),
             ('check','assert result == 8.0')]
    return {'nbformat':4,'nbformat_minor':5,
            'metadata':{'kernelspec':{'name':'python3','display_name':'Python 3',
                                      'language':'python'}},
            'cells':[{'id':cell_id,'cell_type':'code','metadata':{},
                      'source':text,'execution_count':None,'outputs':[]}
                     for cell_id,text in sources]}


def save_new(path):
    with Path(path).open('x',encoding='utf-8') as handle:
        json.dump(make_notebook(),handle,ensure_ascii=False,indent=2)
        handle.write('\n')


if __name__ == '__main__':
    if len(sys.argv) == 2:
        save_new(sys.argv[1])
        print('wrote unexecuted notebook:',sys.argv[1])
    elif len(sys.argv) == 1:
        with TemporaryDirectory() as directory:
            path=Path(directory)/'demo.ipynb'
            save_new(path)
            notebook=json.loads(path.read_text())
            print('cell IDs:',[cell['id'] for cell in notebook['cells']])
            print('execution counts:',[cell['execution_count'] for cell in notebook['cells']])
            print('stored output count:',sum(len(cell['outputs']) for cell in notebook['cells']))
    else:
        raise SystemExit('usage: notebook_example.py [new-output.ipynb]')
