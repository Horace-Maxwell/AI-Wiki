"""Cache explicit HTTPS HTML sources as raw HTML and plain text, without scripts.

An extraction is a reading aid, not a claim of fact verification. Images and
layout need separate inspection. Fresh reports preserve prior evidence.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import urllib.request


class TextOnly(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.parts=[];self.blocked=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):self.blocked+=1
        if not self.blocked:
            if tag in ('p','div','li','br','h1','h2','h3','h4','tr','pre'):self.parts.append('\n')
            if tag=='img':self.parts.append((dict(attrs).get('alt') or ''))
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.blocked=max(0,self.blocked-1)
        if not self.blocked and tag in ('p','div','li','h1','h2','h3','h4','tr','pre'):self.parts.append('\n')
    def handle_data(self,data):
        if not self.blocked:self.parts.append(data)
    def result(self):return '\n'.join(s.strip() for s in ''.join(self.parts).splitlines() if s.strip())+'\n'



def decode_html(body,header_charset=None):
    """Honor HTTP then in-document charset; decode strictly without losing text."""
    encoding=header_charset;origin='http'
    if not encoding:
        meta=re.search(br'<meta[^>]*charset\s*=\s*["\']?\s*([A-Za-z0-9._-]+)',body[:16384],re.I)
        encoding=meta.group(1).decode('ascii') if meta else ('utf-8-sig' if body.startswith(b'\xef\xbb\xbf') else 'utf-8')
        origin='meta' if meta else 'default'
    return body.decode(encoding),encoding,origin


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--cache',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    assert not a.report.exists(),'Use a fresh report';rows=json.loads(a.manifest.read_text());seen=set()
    for row in rows:
        assert re.fullmatch(r'[a-z0-9-]+',row['id']) and row['id'] not in seen and row['url'].startswith('https://');seen.add(row['id'])
    a.cache.mkdir(parents=True,exist_ok=True)
    def fetch(row):
        r=dict(row);raw=a.cache/(row['id']+'.html');txt=a.cache/(row['id']+'.txt');url=a.cache/(row['id']+'.url')
        try:
            reused=raw.exists()
            if reused:assert url.exists() and url.read_text().strip()==row['url'],'Cache identity mismatch'
            else:
                request=urllib.request.Request(row['url'],headers={'User-Agent':'AI-Wiki editorial research'})
                with urllib.request.urlopen(request,timeout=45) as response:
                    body=response.read(8_000_001);charset=response.headers.get_content_charset();content_type=response.headers.get_content_type()
                assert len(body)<=8_000_000 and content_type in ('text/html','application/xhtml+xml'),'Expected bounded HTML source'
                html,encoding,encoding_source=decode_html(body,charset)
                r.update(decodedEncoding=encoding,encodingSource=encoding_source,responseBytesSHA256=hashlib.sha256(body).hexdigest())
                with raw.open('x') as out:out.write(html)
                with url.open('x') as out:out.write(row['url']+'\n')
            html=raw.read_text()
            if not txt.exists():
                parser=TextOnly();parser.feed(html);text=parser.result();assert text.strip(),'No extracted text'
                with txt.open('x') as out:out.write(text)
            r.update(status='cached',reused=reused,path=str(raw.resolve()),textPath=str(txt.resolve()),sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),textSHA256=hashlib.sha256(txt.read_bytes()).hexdigest())
        except Exception as e:r.update(status='failed',error=str(e))
        return r
    with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(fetch,rows))
    report=dict(retrievedAtUTC=datetime.now(timezone.utc).isoformat(),scope='Decoded HTML saved as UTF-8 and static text extraction only; not rendered page or factual verification.',sources=results)
    with a.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
    print(json.dumps([dict(id=r['id'],status=r['status'],error=r.get('error')) for r in results]))
    if any(r['status']!='cached' for r in results):raise SystemExit(1)
if __name__=='__main__':main()
