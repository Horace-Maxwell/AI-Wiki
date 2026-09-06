from pathlib import Path
from collections import defaultdict
from contextlib import closing,redirect_stdout
from fractions import Fraction
import io,re,sqlite3,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'sql-ai.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)
NS={'__name__':'article'};exec(CODE,NS)


def sweep(predictions,sensors,tickets):
    # A release-time sweep, not per-prediction SQL joins or grouping.
    events=[(max(a,b),1,entity,0,value) for _,entity,a,b,value in sensors]
    events += [(max(a,b),1,entity,1,0) for _,entity,a,b in tickets]
    events += [(at,0,entity,pid,0) for pid,entity,at in predictions]
    events.sort()  # Predictions precede releases at the same time.
    state=defaultdict(lambda:[0,0,0]);out=[]
    for at,kind,entity,tag,value in events:
        n,total,count=state[entity]
        if kind==0:
            out.append((tag,entity,at,n,total if n else None,
                        float(Fraction(total,n)) if n else None,count))
        elif tag==0:
            state[entity][0]+=1;state[entity][1]+=value
        else:state[entity][2]+=1
    return sorted(out)


class SQLArticles(unittest.TestCase):
    def test_independent_release_sweep(self):
        p,s,t,y=NS['fixture']()
        cases=[(p,s,t),(p,[],t),([],s,t),
          ([('a','x',2),('b','x',3),('c','x',4)],
           [('z','x',3,1,-4),('y','x',1,3,6)],[]),
          ([('p','x',1000000)], [], []),
          (p,s+[('new','lamp',0,0,0)],t+[('late','press',1,19)])]
        count=0
        for p,s,t in cases:
            with closing(NS['database'](p,s,t)) as con:
                self.assertEqual(NS['features'](con),sweep(p,s,t));count+=1
                # Insert order has no semantic effect for these integer sums.
            with closing(NS['database'](list(reversed(p)),list(reversed(s)),list(reversed(t)))) as con:
                self.assertEqual(NS['features'](con),sweep(p,s,t))
        self.assertEqual(count,6)

    def test_empty_history_and_filter_placement(self):
        with closing(NS['database'](*NS['fixture']())) as con:
            left=con.execute('''SELECT COUNT(*),COUNT(s.sensor_id),AVG(s.value)
              FROM predictions p LEFT JOIN sensors s
              ON s.entity=p.entity AND s.occurred_at<p.prediction_at
              AND s.available_at<p.prediction_at WHERE p.prediction_id='p3' ''').fetchone()
            self.assertEqual(left,(1,0,None))
            dropped=con.execute('''SELECT p.prediction_id FROM predictions p
              LEFT JOIN sensors s ON s.entity=p.entity
              WHERE p.prediction_id='p3' AND s.occurred_at<p.prediction_at
              AND s.available_at<p.prediction_at''').fetchall()
            self.assertEqual(dropped,[])

    def test_equal_values_are_distinct_events(self):
        p=[('p','x',10)];s=[('a','x',1,1,5),('b','x',2,2,5)]
        t=[('t1','x',1,1),('t2','x',2,2)]
        with closing(NS['database'](p,s,t)) as con:
            self.assertEqual(NS['features'](con),[('p','x',10,2,10,5.0,2)])
            self.assertEqual(con.execute('SELECT SUM(DISTINCT value) FROM sensors').fetchone(),(5,))

    def test_labels_unread_and_future_invariance(self):
        p,s,t,y=NS['fixture']()
        reads=[]
        with closing(NS['database'](p,s,t,y)) as con:
            def authorizer(action,a,b,db,trigger):
                if action==sqlite3.SQLITE_READ:
                    reads.append(a)
                    if a=='targets':return sqlite3.SQLITE_DENY
                return sqlite3.SQLITE_OK
            con.set_authorizer(authorizer)
            earlier=NS['features'](con)[0]
            self.assertNotIn('targets',reads)
        changed=s[:2]+[(a,b,c,d,-v) for a,b,c,d,v in s[2:]]
        with closing(NS['database'](p,changed,t,[(pid,1-v,known) for pid,v,known in y])) as con:
            self.assertEqual(NS['features'](con)[0],earlier)
            self.assertNotEqual(NS['features'](con)[1][4],124)

    def test_parameter_values_do_not_become_sql(self):
        entity="x' OR 1=1 --"
        with closing(NS['database']([('p',entity,2),('q','x',2)],[],[])) as con:
            self.assertEqual([r[0] for r in NS['features'](con,entity)],['p'])
            self.assertEqual(NS['features'](con,'unknown'),[])
            self.assertEqual(len(NS['features'](con)),2)

    def test_transaction_rollback_and_foreign_keys(self):
        with closing(NS['database'](*NS['fixture']())) as con:
            before=NS['features'](con)
            with self.assertRaises(sqlite3.IntegrityError):
                with con:
                    con.execute('INSERT INTO sensors VALUES(?,?,?,?,?)',('new','press',0,0,99))
                    con.execute('INSERT INTO targets VALUES(?,?,?)',('p1',0,100))
            self.assertEqual(NS['features'](con),before)
            self.assertEqual(con.execute('SELECT COUNT(*) FROM sensors WHERE sensor_id=?',('new',)).fetchone(),(0,))
        with self.assertRaises(sqlite3.IntegrityError):NS['database']([],[],[],[('missing',0,1)])
        with self.assertRaises(sqlite3.IntegrityError):NS['database']([('p','x',1),('p','y',2)],[],[])

    def test_input_contract(self):
        for args in [([('p','x',True)],[],[]),([('','x',1)],[],[]),
          ([('p','x',-1)],[],[]),([('p','x',1000001)],[],[]),
          ([('p','x',1)], [('s','x',0,0,1001)], []),
          ([('p','x',1)], [], [], [('p',True,2)]),
          ([('p','x',1)], [], [], [('p',0,1)]),
          ([('p','x',1,2)],[],[]),((),(r for r in []),())]:
            with self.assertRaises(ValueError):NS['database'](*args)
        with closing(NS['database']([('p','x',1000000)], [('s','x',0,0,-1000)],[])) as con:
            self.assertEqual(NS['features'](con)[0][4:6],(-1000,-1000.0))

    def test_bilingual_program_and_output(self):
        en,zh=article_text('en'),article_text('zh')
        self.assertEqual(CODE,re.search(r'```python\n(.*?)\n```',zh,re.S).group(1))
        out=io.StringIO()
        with redirect_stdout(out):NS['main']()
        for article in (en,zh):
            self.assertEqual(out.getvalue(),re.search(r'```text\n(.*?)\n```',article,re.S).group(1)+'\n')
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',article),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(article.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',en,re.S),re.findall(r'\$\$(.*?)\$\$',zh,re.S))


if __name__=='__main__':unittest.main()
