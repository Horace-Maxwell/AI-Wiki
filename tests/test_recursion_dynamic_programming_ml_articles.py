from pathlib import Path
from itertools import combinations,product
from math import comb
import contextlib,io,random,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'recursion-dynamic-programming.mdx').read_text()


def load():
    text=article_text('en');code=re.search(r'```python\n(.*?)\n```',text,re.S).group(1)
    ns={'__name__':'article'};exec(code,ns);return ns,code


def words_count(r,c,blocked):
    total=0
    for down_positions in combinations(range(r+c),r):
        down=set(down_positions);a=b=0;valid=(0,0) not in blocked
        for index in range(r+c):
            if index in down:a+=1
            else:b+=1
            valid &= (a,b) not in blocked
        total+=valid
    return total


def prefix_oracle(rows,columns,blocked):
    calls=0;attempted=set()
    for length in range(rows+columns-1):
        for word in product((0,1),repeat=length):
            r=c=0;valid=True
            for step in word:
                if (r,c) in blocked:valid=False;break
                if step==0:r+=1
                else:c+=1
                if r>=rows or c>=columns:valid=False;break
            if valid:
                calls+=1;attempted.add((r,c))
    edges=sum((r+1<rows)+(c+1<columns) for r,c in attempted
              if (r,c) not in blocked and (r,c)!=(rows-1,columns-1))
    return calls,len(attempted),1+edges-len(attempted)


class RecursionDPArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.ns,cls.code=load()

    def check_grid(self,rows,columns,blocked):
        expected=tuple(tuple(words_count(r,c,blocked) for c in range(columns)) for r in range(rows))
        calls,states,hits=prefix_oracle(rows,columns,blocked)
        recursive=self.ns['count_recursive'](rows,columns,blocked)
        memo=self.ns['count_memoized'](rows,columns,blocked)
        table=self.ns['count_table'](rows,columns,blocked)
        rolling=self.ns['count_rolling'](rows,columns,blocked)
        self.assertEqual(recursive,{'count':expected[-1][-1],'calls':calls})
        self.assertEqual(memo,{'count':expected[-1][-1],'states':states,'hits':hits})
        self.assertEqual(table,{'count':expected[-1][-1],'updates':rows*columns,'table':expected})
        self.assertEqual(rolling,{'count':expected[-1][-1],'updates':rows*columns})

    def test_all_two_by_three_obstacle_patterns(self):
        cells=tuple(product(range(2),range(3)))
        for bits in range(64):self.check_grid(2,3,{cell for i,cell in enumerate(cells) if bits>>i&1})

    def test_small_word_and_prefix_oracles(self):
        rng=random.Random(674)
        for rows,cols in ((1,1),(1,5),(5,1),(3,3),(3,4),(4,4)):
            for _ in range(4):
                blocked={cell for cell in product(range(rows),range(cols)) if rng.randrange(5)==0}
                self.check_grid(rows,cols,blocked)

    def test_main_counts_and_closed_form(self):
        obstacles=((1,2),(3,3))
        table=self.ns['count_table'](5,6,obstacles)
        # Inclusion-exclusion of paths through each obstacle, then both.
        blocked1=comb(3,1)*comb(6,3)
        blocked2=comb(6,3)*comb(3,1)
        both=comb(3,1)*comb(3,2)*comb(3,1)
        self.assertEqual(comb(9,4)-blocked1-blocked2+both,33)
        self.assertEqual(table['count'],33)
        for rows,cols in ((1,1),(1,30),(30,1),(8,9),(30,30)):
            expected=comb(rows+cols-2,rows-1)
            self.assertEqual(self.ns['count_memoized'](rows,cols)['count'],expected)
            self.assertEqual(self.ns['count_rolling'](rows,cols)['count'],expected)
        self.assertEqual(self.ns['count_rolling'](30,30)['count'],30067266499541040)

    def test_problem_snapshot_and_fresh_cache(self):
        blocked=[[1,2],[3,3]];before=[cell[:] for cell in blocked]
        first=self.ns['count_memoized'](5,6,blocked)
        self.assertEqual(blocked,before)
        self.assertEqual(self.ns['count_memoized'](5,6,iter(blocked)),first)
        self.assertEqual(self.ns['count_memoized'](5,6,blocked+blocked),first)
        self.assertEqual(self.ns['count_memoized'](5,6)['count'],126)
        blocked.append([0,0]);self.assertEqual(self.ns['count_memoized'](5,6,blocked),{'count':0,'states':1,'hits':0})
        self.assertEqual(self.ns['count_memoized'](5,6,before),first)

    def test_boundary_and_scan_order(self):
        for name in ('count_recursive','count_memoized','count_table','count_rolling'):
            fn=self.ns[name]
            self.assertEqual(fn(1,1)['count'],1)
            self.assertEqual(fn(1,1,((0,0),))['count'],0)
            self.assertEqual(fn(3,4,((2,3),))['count'],0)
        # A wrong right-to-left in-place update loses paths from the current row.
        wrong=[1,0,0]
        for _ in range(2):
            for c in range(2,0,-1):wrong[c]+=wrong[c-1]
        self.assertEqual(wrong[-1],1)
        self.assertEqual(self.ns['count_rolling'](2,3)['count'],3)
        barrier=tuple((1,c) for c in range(4))
        self.assertEqual(self.ns['count_memoized'](3,4,barrier)['count'],0)

    def test_input_contract(self):
        for name in ('count_recursive','count_memoized','count_table','count_rolling'):
            fn=self.ns[name]
            for r,c,b in ((0,1,()),(31,1,()),(True,3,()),(3,2.0,()),
                          (3,3,None),(3,3,((0,),)),(3,3,((0,True),)),
                          (3,3,((-1,0),)),(3,3,((3,0),)),(3,3,((0,0),(0,4)))):
                with self.assertRaises(ValueError):fn(r,c,b)
        with self.assertRaises(ValueError):self.ns['count_recursive'](10,10)
        self.assertGreater(self.ns['count_memoized'](10,10)['count'],0)

    def test_bilingual_code_output_structure(self):
        en,zh=article_text('en'),article_text('zh')
        self.assertEqual(self.code,re.search(r'```python\n(.*?)\n```',zh,re.S).group(1))
        out=io.StringIO()
        with contextlib.redirect_stdout(out):self.ns['main']()
        for text in (en,zh):
            self.assertEqual(out.getvalue(),re.search(r'```text\n(.*?)\n```',text,re.S).group(1)+'\n')
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',text),
                ['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',en,re.S),re.findall(r'\$\$(.*?)\$\$',zh,re.S))


if __name__=='__main__':unittest.main()
