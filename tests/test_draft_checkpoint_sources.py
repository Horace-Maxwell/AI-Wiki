"""The actual checkpoint collector must survive removing interpreter caches."""
from pathlib import Path
import hashlib,importlib.util,shutil,tempfile,unittest
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('checkpoint',R/'scripts/record-draft-group-checkpoint.py')
checkpoint=importlib.util.module_from_spec(spec);spec.loader.exec_module(checkpoint)
class DurableCheckpoint(unittest.TestCase):
 def test_clean_checkout_keeps_all_evidence_dependencies(self):
  with tempfile.TemporaryDirectory(prefix='aiwiki-checkpoint-') as tmp:
   source=Path(tmp)/'source';source.mkdir();cache=source/'__pycache__';cache.mkdir()
   payload={'example.py':b'print(6)\n','example.stdout.json':b'6\n','zh.mdx':'一个完整正文\n'.encode(),'figure.svg':b'<svg/>\n'}
   for name,value in payload.items():(source/name).write_bytes(value)
   (cache/'example.cpython-312.pyc').write_bytes(b'nonportable-bytecode')
   (source/'stray.pyo').write_bytes(b'legacy-optimized-cache')
   manifest={str(f.relative_to(source)):hashlib.sha256(f.read_bytes()).hexdigest() for f in checkpoint.durable_tree(source)}
   self.assertEqual(set(manifest),set(payload))
   # Recreate only durable source artifacts, as on a fresh checkout.
   restored=Path(tmp)/'restored';restored.mkdir()
   for name in payload:shutil.copyfile(source/name,restored/name)
   for name,digest in manifest.items():self.assertEqual(hashlib.sha256((restored/name).read_bytes()).hexdigest(),digest)
   self.assertEqual(set(manifest),{str(f.relative_to(restored)) for f in checkpoint.durable_tree(restored)})
if __name__=='__main__':unittest.main()
