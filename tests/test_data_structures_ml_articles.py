from pathlib import Path
from collections import deque
import contextlib,io,random,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'data-structures.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)
NS={'__name__':'article'};exec(CODE,NS)


class ScanQueue:
    def __init__(self):self.entries=[];self.serial=0
    def put(self,key,priority):
        self.entries=[entry for entry in self.entries if entry[0]!=key]
        s=self.serial;self.serial+=1;self.entries.append((key,priority,s));return s
    def cancel(self,key):
        before=len(self.entries);self.entries=[entry for entry in self.entries if entry[0]!=key]
        return len(self.entries)!=before
    def pop(self):
        if not self.entries:return None
        selected=min(self.entries,key=lambda entry:(entry[1],entry[2]))
        self.entries.remove(selected);return selected


class DataStructuresArticles(unittest.TestCase):
    def invariants(self,q):
        heap=q._heap
        for i,entry in enumerate(heap):
            for child in (2*i+1,2*i+2):
                if child<len(heap):self.assertLessEqual(entry,heap[child])
        live=[(key,p,s) for p,s,key in heap if q._active.get(key)==(p,s)]
        self.assertEqual(sorted(live),sorted((key,p,s) for key,(p,s) in q._active.items()))
        self.assertEqual(len({s for p,s,k in heap}),len(heap))
        self.assertGreaterEqual(len(heap),len(q._active))

    def test_scan_oracle_and_invariants(self):
        rng=random.Random(9002);q=NS['WorkQueue']();ref=ScanQueue();operations=0
        for _ in range(300):
            action=rng.randrange(5);key=rng.choice(('embed','index','rerank','中文','a'))
            if action<2:
                p=rng.randrange(-3,4);self.assertEqual(q.put(key,p),ref.put(key,p))
            elif action==2:self.assertEqual(q.cancel(key),ref.cancel(key))
            elif action==3:self.assertEqual(q.pop(),ref.pop())
            else:
                live,stored=q.sizes();self.assertEqual(q.compact(),stored-live)
                self.assertEqual(q.sizes(),(live,live))
            self.assertEqual(q.sizes()[0],len(ref.entries));self.invariants(q);operations+=1
        while ref.entries:self.assertEqual(q.pop(),ref.pop());self.invariants(q)
        self.assertIsNone(q.pop());self.assertEqual(q.sizes(),(0,0));self.assertEqual(operations,300)

    def test_stale_cancel_and_reinsert(self):
        q=NS['WorkQueue']()
        for p in range(10):q.put('same',p)
        self.assertTrue(q.cancel('same'));self.assertEqual(q.sizes(),(0,10))
        self.assertIsNone(q.pop());self.assertEqual(q.sizes(),(0,0))
        q.put('same',0);q.cancel('same');serial=q.put('same',0)
        self.assertEqual(q.pop(),('same',0,serial));self.assertIsNone(q.pop())

    def test_ties_and_serial_identity(self):
        q=NS['WorkQueue']();q.put('A',3);q.put('B',3);q.put('A',3)
        self.assertEqual(q.pop(),('B',3,1));self.assertEqual(q.pop(),('A',3,2))
        self.assertIsNone(q.pop())
        q.put('z',-10**80);q.put('a',-10**80)
        self.assertEqual(q.pop()[0],'z');self.assertEqual(q.pop()[0],'a')

    def test_compaction_preserves_future_order(self):
        a=NS['WorkQueue']();b=NS['WorkQueue']()
        for q in (a,b):
            for key,p in [('a',4),('b',3),('c',2),('a',0),('b',0),('d',-1)]:q.put(key,p)
            q.cancel('c')
        next_serial=a._next
        self.assertEqual(a.compact(),3);self.assertEqual(a._next,next_serial)
        self.assertEqual(a.compact(),0)
        while True:
            x,y=a.pop(),b.pop();self.assertEqual(x,y)
            if x is None:break
        self.assertEqual(a.compact(),0);self.assertEqual(a.sizes(),(0,0))

    def test_validation_is_before_mutation(self):
        q=NS['WorkQueue']();q.put('valid',2)
        for key,p in [('',0),(False,0),(3,0),([],0),('x',False),('x',1.0),('x',None)]:
            before=(q._heap[:],q._active.copy(),q._next)
            with self.assertRaises(ValueError):q.put(key,p)
            self.assertEqual((q._heap,q._active,q._next),before)
        for key in ('',None,False,[] ):
            with self.assertRaises(ValueError):q.cancel(key)
        self.assertEqual(q.pop(),('valid',2,0));self.assertFalse(q.cancel('absent'))

    def test_container_semantics(self):
        fifo=deque(['x','y']);fifo.append('z');self.assertEqual(fifo.popleft(),'x')
        history=deque(maxlen=2)
        for i in range(4):history.append(i)
        self.assertEqual(tuple(history),(2,3))
        nested=([1,2],)
        with self.assertRaises(TypeError):hash(nested)
        nested[0].append(3);self.assertEqual(nested,([1,2,3],))
        self.assertEqual({('job',7):'ok'}[('job',7)],'ok')
        heap=[1,4,2];self.assertNotEqual(heap,sorted(heap))
        self.assertLessEqual(heap[0],heap[1]);self.assertLessEqual(heap[0],heap[2])

    def test_bilingual_code_output_structure(self):
        en,zh=article_text('en'),article_text('zh')
        self.assertEqual(CODE,re.search(r'```python\n(.*?)\n```',zh,re.S).group(1))
        stream=io.StringIO()
        with contextlib.redirect_stdout(stream):NS['main']()
        for text in (en,zh):
            expected=re.search(r'```text\n(.*?)\n```',text,re.S).group(1)+'\n'
            self.assertEqual(stream.getvalue(),expected)
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',text),
                ['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',en,re.S),re.findall(r'\$\$(.*?)\$\$',zh,re.S))


if __name__=='__main__':unittest.main()
