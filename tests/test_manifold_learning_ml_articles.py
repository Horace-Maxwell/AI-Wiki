from pathlib import Path
import contextlib,copy,heapq,io,json,math,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'manifold-learning.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
N={'__name__':'article'};exec(CODE,N)
U=((0,2),(0,1),(0,0),(1,0),(2,0),(2,1),(2,2))


def heap_distances(points,radius):
    # Independent single-source priority-queue search, not Floyd's recurrence.
    result=[]
    for start in range(len(points)):
        distances=[math.inf]*len(points);distances[start]=0;heap=[(0,start)]
        while heap:
            cost,i=heapq.heappop(heap)
            if cost!=distances[i]:continue
            for j,(x,y) in enumerate(points):
                d=math.hypot(x-points[i][0],y-points[i][1])
                if i!=j and d<=radius and cost+d<distances[j]:
                    distances[j]=cost+d;heapq.heappush(heap,(cost+d,j))
        result.append(distances)
    return result


class ManifoldLearningTests(unittest.TestCase):
    def assertMatrixClose(self,a,b,tolerance=1e-8):
        self.assertEqual(len(a),len(b))
        for row,expected in zip(a,b):
            self.assertEqual(len(row),len(expected))
            for x,y in zip(row,expected):self.assertAlmostEqual(x,y,delta=tolerance)

    def test_path_metric_and_closed_spectrum(self):
        for n in range(3,9):
            points=tuple((i,0) for i in range(n));r=N['isomap'](points,1,1)
            t=[i-(n-1)/2 for i in range(n)]
            self.assertMatrixClose(r['graph_distances'],[[abs(i-j) for j in range(n)] for i in range(n)])
            self.assertMatrixClose(r['gram'],[[a*b for b in t] for a in t])
            self.assertAlmostEqual(r['eigenvalues'][0],n*(n*n-1)/12,delta=1e-8)
            self.assertTrue(all(abs(v)<1e-8 for v in r['eigenvalues'][1:]))
            self.assertMatrixClose([[sum(a*b for a,b in zip(u,v)) for v in r['embedding']] for u in r['embedding']],r['gram'])
            self.assertLess(r['distance_rmse'],1e-9)

    def test_complete_graph_matches_coordinate_covariance(self):
        for points in [U,((0,0),(2,0),(0,1),(2,1)),((0,0),(1,2),(3,1),(-1,4),(2,3))]:
            r=N['isomap'](points,100,2);n=len(points)
            mean=[sum(p[k] for p in points)/n for k in range(2)]
            centered=[(p[0]-mean[0],p[1]-mean[1]) for p in points]
            a=sum(x*x for x,y in centered);b=sum(x*y for x,y in centered);c=sum(y*y for x,y in centered)
            # Nonzero n-by-n Gram eigenvalues are the roots of this 2-by-2
            # coordinate scatter characteristic polynomial.
            discriminant=math.hypot(a-c,2*b)
            expected=((a+c+discriminant)/2,(a+c-discriminant)/2)
            for x,y in zip(r['eigenvalues'][:2],expected):self.assertAlmostEqual(x,y,delta=1e-8)
            gram=[[sum(x*y for x,y in zip(p,q)) for q in centered] for p in centered]
            self.assertMatrixClose(r['gram'],gram)
            self.assertMatrixClose([[math.dist(p,q) for q in r['embedding']] for p in r['embedding']],[[math.dist(p,q) for q in points] for p in points])

    def test_graph_oracle_and_shortcut(self):
        for points,radius in [(U,1),(U,2),(U,3),(((0,0),(1,0),(1,1),(0,1)),1)]:
            r=N['isomap'](points,radius,1)
            self.assertMatrixClose(r['graph_distances'],heap_distances(points,radius))
            self.assertLess(r['eigen_residual'],1e-10);self.assertLess(r['orthogonality_error'],1e-10)
        first=N['isomap'](U,1);second=N['isomap'](U,2)
        self.assertEqual((len(first['edges']),len(second['edges'])),(6,13))
        self.assertEqual((first['graph_distances'][0][-1],second['graph_distances'][0][-1]),(6,2))
        self.assertEqual(second['negative_eigenvalues'],3)
        self.assertGreater(second['distance_rmse'],0.8)

    def test_cycle_fourier_spectrum_and_exact_error(self):
        # The four-cycle distance-square matrix is circulant with first row
        # (0,1,4,1). Fourier modes give centered eigenvalues (2,2,0,-1).
        r=N['isomap'](((0,0),(1,0),(1,1),(0,1)),1,2)
        for got,want in zip(r['eigenvalues'],(2,2,0,-1)):self.assertAlmostEqual(got,want,delta=1e-9)
        self.assertEqual(r['negative_eigenvalues'],1)
        self.assertAlmostEqual(r['relative_strain'],1/3,delta=1e-9)
        self.assertAlmostEqual(r['distance_rmse'],math.sqrt(2/3)*(math.sqrt(2)-1),delta=1e-9)

        square=((0,0),(1,0),(1,1),(0,1));order=(1,2,3,0)
        first=N['isomap'](square,1,1)
        second=N['isomap'](tuple(square[i] for i in order),1,1)
        self.assertAlmostEqual(math.dist(first['embedding'][0],first['embedding'][2]),2,delta=1e-9)
        self.assertAlmostEqual(math.dist(second['embedding'][order.index(0)],second['embedding'][order.index(2)]),0,delta=1e-9)
        for model in (first,second):self.assertAlmostEqual(model['relative_strain'],math.sqrt(5)/3,delta=1e-9)

    def test_contracts_and_preservation(self):
        points=[list(p) for p in U];before=copy.deepcopy(points);N['isomap'](points,1)
        self.assertEqual(points,before)
        for p,r,d in [([],1,1),([(0,0)]*3,1,1),(U,0.9,1),(U,0,1),(U,True,1),(U,10**1000,1),
                       (U,1,True),(U,1,7),(U,1,2),(U,math.inf,1),([(0,0),(1,0),(0,True)],1,1),
                       ([(0,0),(1,0),(0,float('nan'))],1,1),([(0,0),(1,0),(0,10**1000)],1,1),
                       ([(0,0),(1,0),(0,1,2)],1,1)]:
            with self.assertRaises(ValueError):N['isomap'](p,r,d)

    def test_bilingual_program_structure_and_stdout(self):
        docs=[article_text(lang) for lang in ('en','zh')]
        self.assertEqual(CODE,re.search(r'```python\n(.*?)\n```',docs[1],re.S)[1])
        self.assertEqual(*[re.findall(r'\$\$.*?\$\$',s,re.S) for s in docs])
        for doc in docs:
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',doc),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(doc.count('<details>'),4)
            self.assertEqual(json.loads(doc.split('---',2)[1])['review'],'checked')
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        for doc in docs:self.assertEqual(out.getvalue(),re.search(r'```text\n(.*?)\n```',doc,re.S)[1]+'\n')


if __name__=='__main__':unittest.main()
