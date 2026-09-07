import contextlib,io,itertools,platform,random,re,unittest
from pathlib import Path


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'random-seeds.mdx').read_text()


class RandomSeedArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code=re.findall(r'```python\n(.*?)\n```',article_text('en'),re.S)[0]
        cls.ns={'__name__':'article'};exec(cls.code,cls.ns)
        for key in ('task_stream','draw_batch','checkpoint','resume'):setattr(cls,key,staticmethod(cls.ns[key]))

    def test_bilingual_code_output(self):
        before=random.getstate();out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(self.code,{'__name__':'__main__'})
        self.assertEqual(random.getstate(),before)
        for lang in ('en','zh'):
            s=article_text(lang);self.assertEqual(self.code,re.findall(r'```python\n(.*?)\n```',s,re.S)[0])
            self.assertEqual(out.getvalue().strip(),re.findall(r'```text\n(.*?)\n```',s,re.S)[0])
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research'])

    def test_independent_word_to_float_reference(self):
        # Fixed CPython 3.12.4 source specifies the 27+26-bit construction.
        # Consume raw 32-bit words on the reference instance, never its random().
        for seed,stage,key in [(0,'a','b'),(2026,'augment/epoch-1','tile-7'),(2**128-1,'读数','α'),(7,'ab','c')]:
            stream=self.task_stream(seed,stage,key);reference=random.Random(0)
            reference.setstate(stream.getstate())
            expected=[]
            for _ in range(17):
                high=reference.getrandbits(32)//32;low=reference.getrandbits(32)//64
                expected.append(((high<<26)|low)/2**53)
            self.assertEqual(self.draw_batch(stream,17),tuple(expected))
            self.assertEqual(stream.getstate(),reference.getstate())
            self.assertTrue(all(0<=v<1 and (v*2**53).is_integer() for v in expected))

    def test_task_schedule_and_local_consumption(self):
        ids=('A','B','C')
        expected={key:self.draw_batch(self.task_stream(22,'stage',key),4) for key in ids}
        for order in itertools.permutations(ids):
            streams={key:self.task_stream(22,'stage',key) for key in order}
            observed={key:[] for key in ids}
            # Four interleaved single draws per task preserve each private stream.
            for _ in range(4):
                for key in order:observed[key].extend(self.draw_batch(streams[key],1))
            self.assertEqual({key:tuple(v) for key,v in observed.items()},expected)
        a=self.task_stream(22,'stage','A');b=self.task_stream(22,'stage','B')
        self.draw_batch(a,9);self.assertEqual(self.draw_batch(b,4),expected['B'])
        a=self.task_stream(22,'stage','A');self.draw_batch(a,1)
        self.assertEqual(self.draw_batch(a,3),expected['A'][1:])

    def test_snapshot_mixed_methods_and_gaussian_spare(self):
        for prefix in range(5):
            rng=self.task_stream(8,'noise','sample');self.draw_batch(rng,prefix)
            rng.gauss(2,3);saved=self.checkpoint(rng)
            self.assertIsNotNone(saved['state'][2])
            def continue_calls(r):return (r.gauss(2,3),r.randrange(1001),r.random(),r.getrandbits(79),r.gauss(0,1))
            expected=continue_calls(rng)
            self.assertEqual(continue_calls(self.resume(saved)),expected)
            self.assertEqual(continue_calls(self.resume(saved)),expected)
            self.assertEqual(saved['python'],platform.python_version())
        rng=self.task_stream(1,'a','b');before=rng.getstate()
        self.assertEqual(self.draw_batch(rng,0),());self.assertEqual(before,rng.getstate())

    def test_framing_and_input_identity(self):
        # Concatenation would alias these field pairs; the specified length frame does not.
        streams=[self.task_stream(9,*fields) for fields in [('ab','c'),('a','bc'),('é','x'),('e\u0301','x')]]
        self.assertEqual(len({r.getstate() for r in streams}),4)
        self.assertEqual(self.task_stream(9,'a','b').getstate(),self.task_stream(9,'a','b').getstate())
        self.assertNotEqual(self.task_stream(9,'a','b').getstate(),self.task_stream(10,'a','b').getstate())

    def test_invalid_inputs_and_checkpoint_guards(self):
        for seed in (-1,2**128,True,1.0,'1'):
            with self.assertRaises(ValueError):self.task_stream(seed,'a','b')
        for text in ('',None,2,'\ud800'):
            with self.assertRaises(ValueError):self.task_stream(1,text,'b')
            with self.assertRaises(ValueError):self.task_stream(1,'a',text)
        rng=random.Random(1)
        for count in (-1,True,2.0,'2'):
            state=rng.getstate()
            with self.assertRaises(ValueError):self.draw_batch(rng,count)
            self.assertEqual(state,rng.getstate())
        with self.assertRaises(ValueError):self.draw_batch(random.SystemRandom(),1)
        saved=self.checkpoint(rng)
        for bad in (None,{},dict(saved,schema=True),dict(saved,schema=2),dict(saved,python='0'),dict(saved,implementation='other'),dict(saved,extra=1)):
            with self.assertRaises(ValueError):self.resume(bad)


if __name__=='__main__':unittest.main()
