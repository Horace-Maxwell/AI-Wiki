#!/usr/bin/env python3
"""Recover specific missing reading copies after fetch-paper-text.py.

Only published works in the paper list, only on explicit request. Never
overwrite existing text or alter a checked guide. Inspect the printed page
numbers and rerun check-paper-guides.py after any change of edition.
"""
import argparse
import html
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
PAPERS = {row['id']: row for row in json.loads((ROOT/'editorial/papers/list.json').read_text())}
ALTERNATES = {
    'bootstrap-methods': 'https://blogs.helsinki.fi/bk-club/files/2012/05/Efron_Bootstrap_AS1979.pdf',
    'regression-shrinkage-selection-lasso': 'https://faculty.cc.gatech.edu/~isbell/reading/papers/lasso.pdf',
    'greedy-function-approximation': 'https://www.cse.iitb.ac.in/~soumen/readings/papers/Friedman1999GreedyFuncApprox.pdf',
    'rich-feature-hierarchies-accurate-object': 'https://www.cv-foundation.org/openaccess/content_cvpr_2014/papers/Girshick_Rich_Feature_Hierarchies_2014_CVPR_paper.pdf',
    'you-only-look-once': 'https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/Redmon_You_Only_Look_CVPR_2016_paper.pdf',
    'pointnet': 'https://www.graphics.stanford.edu/courses/cs233-18-spring/ReferencedPapers/Qi_PointNet_Deep_Learning_CVPR_2017_paper.pdf',
    'masked-autoencoders-are-scalable-vision': 'https://arxiv.org/pdf/2111.06377',
    'highly-accurate-protein-structure-prediction': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8371605/',
}
SCANS = ('formal-basis-heuristic-determination-minimum', 'lines-planes-closest-fit-systems',
         'simple-statistical-gradient-following-algorithms', 'rapidly-exploring-random-trees',
         'learning-representations-back-propagating-errors')


def pages_of(file, scan):
    if not file.read_bytes()[:1024].lstrip().startswith(b'%PDF'):
        raw = re.sub(r'(?is)<(script|style|nav|header|footer).*?</\1>', ' ', file.read_text(errors='replace'))
        return [html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', raw)))]
    parts = subprocess.check_output(['pdftotext', '-layout', file, '-']).decode(errors='replace').split('\f')
    if not scan and len(''.join(parts).strip()) >= 5000:
        return parts
    print('  Running OCR, verify image against the recognized text', flush=True)
    for n in range(1, len(parts)):
        cmd = ['pdftoppm','-f',str(n),'-l',str(n),'-gray','-r','243','-singlefile',file]
        image = subprocess.check_output(cmd)
        parts[n-1] = subprocess.check_output(['tesseract','stdin','stdout','-l','eng'], input=image).decode().strip()
    return parts


def obtain(pid):
    target = ROOT/'.paper-text'/f'{pid}.txt'
    if target.exists():
        # Some scans have a broken font map. Archive the raw extraction first.
        body = target.read_text()
        if pid in SCANS and len(re.findall(r'[\x00-\x08\x0e-\x1f]',body))>100:
            archive=target.with_suffix('.font-map.txt')
            if archive.exists():
                print(pid,'check the previous font map before retrying')
                return False
            target.rename(archive)
        else:
            print(pid, 'present, unchanged')
            return True
    row = PAPERS[pid]
    url = ALTERNATES.get(pid) or row.get('text') or row['url']
    print(pid, url, flush=True)
    with TemporaryDirectory() as tmp:
        file = Path(tmp)/'reading-copy'
        subprocess.run(['curl','--fail','--silent','--show-error','--location','--max-time','75',
                        '--proto','=https','--output',file,url],check=True)
        pages = pages_of(file, pid in SCANS or pid=='bootstrap-methods')
        result = ''.join(f'=== page {n} ===\n{body}\n' for n,body in enumerate(pages,1) if body.strip())
    if len(result)<5000:
        print('  No usable text')
        return False
    target.parent.mkdir(exist_ok=True)
    with target.open('x') as out:
        out.write(result)
    print(' ',len(result),'characters',flush=True)
    return True


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    choices=[*ALTERNATES,*SCANS]
    parser.add_argument('ids',nargs='+',choices=choices+['missing'])
    args=parser.parse_args()
    failed=[]
    for pid in choices if args.ids==['missing'] else (pid for pid in args.ids if pid!='missing'):
        try:
            if not obtain(pid):
                failed.append(pid)
        except subprocess.CalledProcessError:
            failed.append(pid)
    if failed:
        raise SystemExit('Unavailable: '+', '.join(failed))
