from pathlib import Path
from tempfile import TemporaryDirectory
import copy,datetime,hashlib,json,platform,re,subprocess,sys
import nbformat
P=Path(__file__).resolve().parent
code=re.search(r'```python\n(.*?)\n```',(P/'en.mdx').read_text(),re.S)[1]
namespace={'__name__':'notebook_evidence'};exec(code,namespace)
runner=P/'run-notebook.py'
def run(path):return subprocess.run([sys.executable,str(runner),str(path)],capture_output=True,text=True,timeout=60)
def output(nb):return ''.join(o.get('text','') for cell in nb.cells for o in cell.get('outputs',[]) if o.output_type=='stream')
with TemporaryDirectory(prefix='aiwiki-kernel-check-') as directory:
 root=Path(directory);fresh=root/'fresh.ipynb';namespace['save_new'](fresh)
 nbformat.validate(nbformat.read(fresh,as_version=4))
 first=run(fresh);assert first.returncode==0,first.stderr
 executed=root/'fresh.executed.ipynb';good=nbformat.read(executed,as_version=4)
 assert output(good)=='8.0\n'
 assert [cell.execution_count for cell in good.cells]==[1,2,3]
 assert good.metadata.language_info.version==platform.python_version()
 bad=copy.deepcopy(good)
 bad.cells[0].source=bad.cells[0].source.replace('scale = 2','# scale assignment removed')
 assert output(bad)=='8.0\n'
 stale=root/'stale.ipynb';nbformat.write(bad,stale)
 failure=run(stale)
 assert failure.returncode!=0 and 'NameError' in failure.stderr and "name 'scale' is not defined" in failure.stderr
 assert not (root/'stale.executed.ipynb').exists()
 repaired=root/'repaired.ipynb';namespace['save_new'](repaired)
 again=run(repaired);assert again.returncode==0,again.stderr
 repaired_nb=nbformat.read(root/'repaired.executed.ipynb',as_version=4)
 assert output(repaired_nb)=='8.0\n'
 preserved=executed.read_bytes();overwrite=run(fresh)
 assert overwrite.returncode!=0 and 'FileExistsError' in overwrite.stderr
 assert executed.read_bytes()==preserved
 evidence=dict(checkedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),python=platform.python_version(),kernelPython=good.metadata.language_info.version,nbclient='0.10.2',nbformat=nbformat.__version__,executionCounts=[1,2,3],freshOutput=output(good).strip(),staleSavedOutput=output(bad).strip(),freshStaleRun='NameError: scale is not defined',failedRunCreatedResult=False,repairedOutput=output(repaired_nb).strip(),existingResultPreserved=True,runnerSha256=hashlib.sha256(runner.read_bytes()).hexdigest())
 (P/'kernel-check.json').write_text(json.dumps(evidence,indent=2)+'\n')
 print(json.dumps(evidence))
