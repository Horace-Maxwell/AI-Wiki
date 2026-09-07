from pathlib import Path
import contextlib,io,json
p=Path(__file__).parent;code=(p/'example.py').read_text().strip();out=io.StringIO()
with contextlib.redirect_stdout(out):exec(code,{'__name__':'__main__'})
for lang,title,desc in [('en','Data formats: preserve types, missingness and decimal values','Define one record protocol, round-trip it through CSV and JSON, and reject silent changes of meaning.'),('zh','数据格式：保留类型、缺失和十进制数值','定义一种记录协议，通过 CSV 与 JSON 往返，拒绝悄悄改变数据含义。')]:
 body=(p/f'{lang}.body').read_text().replace('@@CODE@@','```python\n'+code+'\n```').replace('@@OUTPUT@@','```text\n'+out.getvalue().strip()+'\n```')
 front={'topic':'data-formats','locale':lang,'title':title,'description':desc,'kind':'engineering','level':'beginner','sources':['python-csv-3-12','python-json-3-12','python-decimal-3-12','rfc8259-json'],'version':1,'review':'written'}
 (p/f'{lang}.mdx').write_text('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n\n'+body)
