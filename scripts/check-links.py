"""Check generated local links and fragment identifiers without network access."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import posixpath
import re

root = Path('dist').resolve()
arity = {'msub': 2, 'msup': 2, 'mfrac': 2, 'mroot': 2, 'munder': 2,
         'mover': 2, 'msubsup': 3, 'munderover': 3}

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.math_stack = []
        self.invalid_math = []
        self.mathml_count = 0
        self.ids=set(); self.links=[]; self.visible=[]; self.ignored=0; self.math_count=0; self.math_error=False
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        if tag in {'pre', 'code', 'script', 'style', 'textarea'}: self.ignored += 1
        if tag == 'math':
            self.mathml_count += 1
        if self.math_stack or tag == 'math':
            if self.math_stack:
                self.math_stack[-1][1] += 1
            self.math_stack.append([tag, 0])
        attrs=dict(attrs)
        classes=(attrs.get('class') or '').split()
        if 'katex-display' in classes: self.math_count += 1
        if 'katex-error' in classes: self.math_error = True
        if 'id' in attrs: self.ids.add(attrs['id'])
        if tag == 'a' and 'href' in attrs: self.links.append(attrs['href'])
    def handle_endtag(self, tag):
        if self.math_stack:
            opening, children = self.math_stack.pop()
            if opening != tag:
                self.invalid_math.append(f'expected </{opening}>, found </{tag}>')
            elif tag in arity and children != arity[tag]:
                self.invalid_math.append(f'<{tag}> expected {arity[tag]} children, got {children}')
        if tag in {'pre', 'code', 'script', 'style', 'textarea'}: self.ignored = max(0, self.ignored-1)
    def handle_data(self, data):
        if self.ignored == 0: self.visible.append(data)

pages={file:Page(file.read_text()) for file in root.rglob('*.html')}
errors=[]
for file, page in pages.items():
    url='/' + file.relative_to(root).as_posix()
    if url.endswith('index.html'): url=url[:-10]
    if page.math_error: errors.append(f'{url}: KaTeX rendering error')
    if page.math_stack or page.invalid_math:
        errors.append(f'{url}: malformed MathML {page.invalid_math[:3] or "unclosed math"}')
    parts=url.strip('/').split('/')
    if len(parts)==3 and parts[1]=='wiki':
        source=Path('src/content/articles')/parts[0]/(parts[2]+'.mdx')
        if source.exists():
            body=re.sub(r'```[\s\S]*?```','',source.read_text())
            expected=len(re.findall(r'^\$\$[\s\S]*?\$\$$',body,re.M))
            if page.math_count != expected:
                errors.append(f'{url}: expected {expected} display equations, rendered {page.math_count}')
    if re.search(r'\*\*(?:答案|参考答案|参考做法|示例|Answer|Example)[：:]\*\*', ''.join(page.visible)):
        errors.append(f'{url}: unrendered answer emphasis in visible text')
    elif re.search(r'\*\*[^*\n]{1,100}\*\*', ''.join(page.visible)):
        errors.append(f'{url}: unrendered strong-emphasis delimiters in visible prose')
    for href in page.links:
        parsed=urlsplit(href)
        if parsed.scheme or parsed.netloc: continue
        target_path=unquote(parsed.path) or url
        if not target_path.startswith('/'):
            target_path=posixpath.normpath(posixpath.join(posixpath.dirname(url),target_path))
        target=root/target_path.lstrip('/')
        if target.is_dir(): target=target/'index.html'
        if not target.exists(): errors.append(f'{url}: missing {href}')
        elif parsed.fragment and target in pages and unquote(parsed.fragment) not in pages[target].ids:
            errors.append(f'{url}: missing fragment {href}')
if errors: raise SystemExit('\n'.join(errors))
print(f'Checked fixed-arity MathML elements in {sum(p.mathml_count for p in pages.values())} formulas.')
print(f'Internal links, fragments, and {sum(p.math_count for p in pages.values())} display equations verified across {len(pages)} HTML pages.')
