import contextlib
from dataclasses import FrozenInstanceError
from fractions import Fraction
import io
from pathlib import Path
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'algorithms-complexity.mdx').read_text()


class ComplexityArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code=re.findall(r'```python\n(.*?)\n```',article_text('en'),re.S)[0]
        cls.ns={'__name__':'article_example'};exec(cls.code,cls.ns)
        cls.Index=cls.ns['SortedIndex'];cls.audit=staticmethod(cls.ns['audit'])

    def test_bilingual_code_and_stdout(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(self.code,{'__name__':'__main__'})
        for lang in ('en','zh'):
            s=article_text(lang)
            self.assertEqual(self.code,re.findall(r'```python\n(.*?)\n```',s,re.S)[0])
            self.assertEqual(out.getvalue().strip(),re.findall(r'```text\n(.*?)\n```',s,re.S)[0])
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research'])

    def test_semantic_rank_reference_and_counter_aggregation(self):
        cases=[[],[2],[2,2,2],[-3,-1,-1,2,5,8,8,13],[-9,-3,0,5],
               [-(1<<4096),-1,0,1,1<<4096]]
        queries=[-10,-1,0,2,8,20]
        for values in cases:
            report=self.audit(values,queries);index=self.Index(values)
            self.assertEqual(report['validation_comparisons'],max(0,len(values)-1))
            self.assertEqual(report['binary_worst_bound'],len(values).bit_length())
            for target,row in zip(queries,report['rows']):
                # The mathematical rank counts a set of indices, independent of either search.
                want=len({i for i,v in enumerate(values) if v<target})
                self.assertEqual(row[:3],(target,want,min(want+1,len(values))))
                self.assertEqual(index.search(target),(want,row[3]))
                self.assertLessEqual(row[3],len(values).bit_length())
                self.assertTrue(all(v<target for v in values[:want]))
                self.assertTrue(all(v>=target for v in values[want:]))
            self.assertEqual(report['linear_total'],max(0,len(values)-1)+sum(r[2] for r in report['rows']))
            self.assertEqual(report['binary_total'],max(0,len(values)-1)+sum(r[3] for r in report['rows']))

    def test_general_decision_tree_optimal_external_path_reference(self):
        # Minimum sum of leaf depths over ALL full ordered binary trees with L leaves.
        # This optimizes over every split; it neither simulates midpoint queries nor calls search.
        cost={1:0}
        for leaves in range(2,34):
            cost[leaves]=leaves+min(cost[left]+cost[leaves-left] for left in range(1,leaves))
        for n in (0,1,2,4,7,8,16,32):
            values=[2*i for i in range(n)]
            targets=[-1]+[2*i+1 for i in range(n)]
            rows=self.audit(values,targets)['rows']
            self.assertEqual([r[1] for r in rows],list(range(n+1)))
            self.assertEqual(sum(r[3] for r in rows),cost[n+1])
            maximum=max(r[3] for r in rows)
            self.assertEqual(maximum,n.bit_length())
            self.assertGreaterEqual(2**maximum,n+1)
            if n:self.assertLess(2**(maximum-1),n+1)
        rows=self.audit(list(range(0,16,2)),[-1]+list(range(1,16,2)))['rows']
        self.assertEqual(Fraction(sum(r[3] for r in rows),9),Fraction(29,9))
        self.assertEqual(Fraction(sum(r[2] for r in rows),9),Fraction(44,9))

    def test_snapshot_empty_batches_and_no_per_query_preparation(self):
        values=[0,1,1,4];index=self.Index(values);values[:]=[99]
        self.assertEqual(index.values,(0,1,1,4))
        self.assertEqual(index.search(1),(1,3))
        for target in (0,2,9):index.search(target)
        self.assertEqual(index.validation_comparisons,3)
        with self.assertRaises(FrozenInstanceError):index.values=(99,)
        self.assertEqual(self.audit([1,2,3],[])['binary_total'],2)
        self.assertEqual(self.audit([],[])['rows'],())
        self.assertEqual(self.Index([]).search(7),(0,0))
        self.assertEqual(self.Index([2,2,2]).search(2),(0,2))

    def test_reject_invalid_contracts(self):
        for values in (None,{1,2},iter([1,2]),[True],[1.0],[2,1],[0,'1']):
            with self.assertRaises(ValueError):self.Index(values)
        index=self.Index([0,1])
        for target in (True,1.0,'1',None):
            with self.assertRaises(ValueError):index.search(target)
        for method in ('bisect',None,True,[]):
            with self.assertRaises(ValueError):index.search(0,method)
        for queries in (None,{},iter([0]),[True],['0']):
            with self.assertRaises(ValueError):self.audit([0],queries)

    def test_counterexamples_to_changed_output_contracts(self):
        # Two plausible changes answer different questions: any match and right boundary.
        values=[2,2,2];target=2;required=self.Index(values).search(target)[0]
        any_midpoint=len(values)//2
        right_rank=sum(v<=target for v in values)
        self.assertEqual(required,0)
        self.assertNotEqual(any_midpoint,required);self.assertNotEqual(right_rank,required)
        data=list(range(1024))
        self.assertEqual(self.Index(data).search(-1),(0,11))
        self.assertEqual(self.Index(data).validation_comparisons,1023)


if __name__=='__main__':unittest.main()
