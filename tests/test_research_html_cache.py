"""Regression cases from actual Oxford legacy HTML and a bare image alt."""
from pathlib import Path
import importlib.util,unittest
spec=importlib.util.spec_from_file_location('cache',Path(__file__).resolve().parents[1]/'scripts/cache-research-pages.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class ResearchHTMLCacheChecks(unittest.TestCase):
 def test_legacy_meta_in_content_attribute(self):
  body=b'<meta content="text/html; charset=iso-8859-1" http-equiv="content-type"><p>fa\xe7ade</p>'
  text,encoding,source=m.decode_html(body);self.assertIn('façade',text);self.assertEqual((encoding,source),('iso-8859-1','meta'))
 def test_http_encoding_takes_precedence(self):
  text,encoding,source=m.decode_html(b'<meta charset="utf-8"><p>\x80</p>','cp1252');self.assertIn('€',text);self.assertEqual(source,'http')
 def test_utf8_default_and_bom(self):
  for prefix in [b'',b'\xef\xbb\xbf']:
   text,_,source=m.decode_html(prefix+'<p>语音</p>'.encode());self.assertEqual(text,'<p>语音</p>');self.assertEqual(source,'default')
 def test_bare_alt_is_empty_without_losing_adjacent_text(self):
  p=m.TextOnly();p.feed('<p>before<img alt><img alt="diagram"><script>hidden</script>after</p>');self.assertEqual(p.result(),'beforediagramafter\n')
 def test_unknown_or_invalid_encoding_fails_instead_of_dropping_bytes(self):
  with self.assertRaises(LookupError):m.decode_html(b'<meta charset="not-a-codec">abc')
  with self.assertRaises(UnicodeDecodeError):m.decode_html(b'bad\xff')
if __name__=='__main__':unittest.main()
