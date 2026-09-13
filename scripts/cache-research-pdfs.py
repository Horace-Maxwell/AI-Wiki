"""Cache an explicit trusted PDF manifest without overwriting prior evidence.

Download/text extraction is not a claim that the paper has been read. Original
source files stay in the chosen cache, outside the repository. No upstream code
is executed. Run with manifest --cache DIRECTORY --report NEW_JSON.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.request


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path);parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--report',type=Path,required=True);args=parser.parse_args()
    if args.report.exists():raise SystemExit('Choose a new report path to preserve previous evidence')
    rows=json.loads(args.manifest.read_text());seen=set()
    for row in rows:
        if not re.fullmatch(r'[a-z0-9-]+',row['id']) or row['id'] in seen or not row['url'].startswith('https://'):
            raise SystemExit('Use unique simple IDs and explicit HTTPS URLs')
        seen.add(row['id'])
    cache=args.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    def fetch(row):
        result=dict(row);pdf=cache/(row['id']+'.pdf');text=cache/(row['id']+'.txt')
        try:
            reused=pdf.exists()
            if not reused:
                request=urllib.request.Request(row['url'],headers={'User-Agent':'AI-Wiki editorial research'})
                with urllib.request.urlopen(request,timeout=45) as response:body=response.read(25_000_001)
                if len(body)>25_000_000 or not body.startswith(b'%PDF-'):raise ValueError('Response is not a bounded PDF')
                with pdf.open('xb') as out:out.write(body)
            body=pdf.read_bytes()
            if not body.startswith(b'%PDF-'):raise ValueError('Existing cache entry is not a PDF; preserve and investigate')
            if not text.exists():
                with tempfile.NamedTemporaryFile(dir=cache,suffix='.extracting',delete=False) as temporary:
                    extraction=Path(temporary.name)
                try:
                    subprocess.run(['pdftotext','-layout',str(pdf),str(extraction)],check=True,capture_output=True,timeout=45)
                    with text.open('xb') as out:out.write(extraction.read_bytes())
                finally:extraction.unlink(missing_ok=True)
            result.update(status='cached',reused=reused,path=str(pdf),bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),textPath=str(text),textSHA256=hashlib.sha256(text.read_bytes()).hexdigest())
        except Exception as exc:result.update(status='failed',error=str(exc))
        return result
    with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(fetch,rows))
    report=dict(retrievedAtUTC=datetime.now(timezone.utc).isoformat(),scope='Download and layout extraction only; reading scope must be recorded separately.',sources=results)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
    print(json.dumps([dict(id=r['id'],status=r['status'],reused=r.get('reused'),error=r.get('error')) for r in results]))
    if any(r['status']!='cached' for r in results):raise SystemExit(1)


if __name__=='__main__':main()
