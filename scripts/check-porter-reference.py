"""Compare an original repository Porter program with supplied reference data.

No download or upstream execution. Unsupported input is counted, not silently
normalized into a different test. Keep the data version and checksums alongside
the fresh report. A vocabulary comparison is not a proof for every possible word.
"""
from pathlib import Path
import argparse,hashlib,json,re,sys,time,types

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('vocabulary',type=Path);parser.add_argument('output',type=Path)
parser.add_argument('--program',type=Path,default=ROOT/'editorial/pending-010/preflight-010z/stemming_lemmatization.py')
parser.add_argument('--report',type=Path,required=True);args=parser.parse_args()
if args.report.exists():raise ValueError('Preserve the earlier report; choose a new path')
program=args.program.resolve()
if not program.is_relative_to(ROOT):raise ValueError('Repository program required')
code=program.read_text()
if program.suffix=='.mdx':
    blocks=re.findall(r'```python\n(.*?)\n```',code,re.S)
    if len(blocks)!=1:raise ValueError('One complete article program required')
    code=blocks[0]+'\n'
module=types.ModuleType('porter_checked');exec(compile(code,str(program),'exec'),module.__dict__)
voc_bytes=args.vocabulary.read_bytes();out_bytes=args.output.read_bytes()
words=voc_bytes.decode('utf-8').splitlines();expected=out_bytes.decode('utf-8').splitlines()
if not words or len(words)!=len(expected):raise ValueError('Equal nonempty line counts required')
started=time.perf_counter();unsupported=[];mismatches=[];supported=0
for number,(word,target) in enumerate(zip(words,expected),1):
    if re.fullmatch('[a-z]*',word) is None:unsupported.append({'line':number,'word':word});continue
    supported+=1;actual=module.stem(word)
    if actual!=target:mismatches.append({'line':number,'word':word,'expected':target,'actual':actual})
if not supported:raise ValueError('No supported reference inputs')
report={'status':'passed' if not mismatches else 'failed','python':sys.version.split()[0],
        'totalRows':len(words),'supportedRows':supported,'unsupportedRows':len(unsupported),
        'mismatchCount':len(mismatches),'mismatches':mismatches,'unsupportedExamples':unsupported[:10],
        'seconds':time.perf_counter()-started,'program':str(program.relative_to(ROOT)),
        'programSHA256':hashlib.sha256(code.encode()).hexdigest(),
        'vocabularySHA256':hashlib.sha256(voc_bytes).hexdigest(),'referenceOutputSHA256':hashlib.sha256(out_bytes).hexdigest(),
        'scope':'Supplied versioned data on accepted lowercase-ASCII inputs; no upstream code execution, universal proof, lemma correctness or retrieval benchmark.'}
with args.report.open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({k:report[k] for k in ['status','totalRows','supportedRows','unsupportedRows','mismatchCount','seconds']}))
raise SystemExit(bool(mismatches))
