import contextlib
import csv
from dataclasses import FrozenInstanceError
import io
import json
from pathlib import Path
import platform
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'python-ai.mdx').read_text()


def make_csv(records):
    out=io.StringIO(newline='')
    writer=csv.writer(out);writer.writerow(['id','split','x','label']);writer.writerows(records)
    return out.getvalue()


class PythonAIArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code=re.findall(r'```python\n(.*?)\n```',article_text('en'),re.S)[0]
        cls.ns={'__name__':'article_example'};exec(cls.code,cls.ns)
        cls.audit=staticmethod(cls.ns['run_csv'])
        cls.records=list(csv.reader(io.StringIO(cls.ns['DEMO'])))[1:]

    def test_bilingual_program_and_output(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(self.code,{'__name__':'__main__'})
        for lang in ('en','zh'):
            body=article_text(lang)
            self.assertEqual(self.code,re.findall(r'```python\n(.*?)\n```',body,re.S)[0])
            self.assertEqual(out.getvalue().strip(),re.findall(r'```text\n(.*?)\n```',body,re.S)[0])
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',body),['intuition','theory','implementation','limitations','exercises','research'])
        report=self.audit(self.ns['DEMO'])
        self.assertEqual(report['environment'],{'implementation':platform.python_implementation(),'python':platform.python_version()})
        self.assertEqual(report['data_sha256'],'4a2eee47775972711683780c7d5ae0175bbd41da82f2140463919792932a07c1')
        self.assertEqual(report['fit_sha256'],'501384826a6994a6b7a55a14b745bcb6080b10da463ae76a8de2b10c72f7002d')

    def test_independent_label_set_and_prefix_reference(self):
        cases=[self.records,[(i,s,x,'0') for i,s,x,y in self.records],
               [(i,s,x,'1') for i,s,x,y in self.records],
               [('a','train',0,0),('b','train',10,1),('c','test',5,1)]]
        for rows in cases:
            rows=[(i,s,int(x),int(y)) for i,s,x,y in rows]
            for candidates in [(2,4,6),(9,1),(-10,0,10)]:
                a=self.audit(make_csv(rows),candidates)
                # Count label sets to either side of each threshold, independently of predictions.
                train=[r for r in rows if r[1]=='train'];test=[r for r in rows if r[1]=='test']
                positives={r[0] for r in train if r[3]==1};negatives={r[0] for r in train if r[3]==0}
                errors=[]
                for t in sorted(set(candidates)):
                    below={r[0] for r in train if r[2]<t}
                    errors.append((len(positives & below)+len(negatives-below),t))
                chosen=min(errors)[1];baseline=int(len(positives)>len(negatives))
                self.assertEqual(a['candidate_errors'],[[t,e] for e,t in errors])
                self.assertEqual(a['model'],{'threshold':chosen,'baseline_label':baseline})
                for name,part in [('train',train),('test',test)]:
                    ids={r[0] for r in part};pos={r[0] for r in part if r[3]}
                    for prefix,predpos in [('',{r[0] for r in part if r[2]>=chosen}),('baseline_',ids if baseline else set())]:
                        tn=len(ids-pos-predpos);fp=len(predpos-pos);fn=len(pos-predpos);tp=len(pos&predpos)
                        self.assertEqual(a[prefix+name],{'count':len(ids),'confusion':[tn,fp,fn,tp],'errors':fp+fn})

    def test_held_out_changes_do_not_fit(self):
        original=self.audit(self.ns['DEMO'])
        variants=[[(i,s,x,str(1-int(y)) if s=='test' else y) for i,s,x,y in self.records],
                  [(i,s,'1000000' if s=='test' else x,y) for i,s,x,y in self.records],
                  self.records+[['z','test','-1000000','1']]]
        for rows in variants:
            changed=self.audit(make_csv(rows))
            for key in ('model','candidate_errors','train','baseline_train','train_ids','fit_sha256','configuration'):
                self.assertEqual(original[key],changed[key])
            self.assertNotEqual(original['data_sha256'],changed['data_sha256'])
        self.assertEqual(self.audit(make_csv(variants[0]))['test']['errors'],3)
        changed=[list(r) for r in self.records];changed[0][3]='1'
        self.assertNotEqual(original['fit_sha256'],self.audit(make_csv(changed))['fit_sha256'])

    def test_semantic_serialization_and_fresh_state(self):
        a=self.audit(self.ns['DEMO'])
        self.assertEqual(a,self.audit(make_csv(self.records[::-1]),(6,4,2,4)))
        quote=io.StringIO(newline='');w=csv.writer(quote,quoting=csv.QUOTE_ALL)
        w.writerow(['id','split','x','label'])
        w.writerows((i,s,f'{int(x):+07d}',y) for i,s,x,y in self.records)
        self.assertEqual(a,self.audit(quote.getvalue()))
        self.assertEqual(a,json.loads(json.dumps(a,allow_nan=False)))
        a['model']['threshold']=999;a['train_ids'].clear()
        self.assertEqual(self.audit(self.ns['DEMO'])['model']['threshold'],4)
        self.assertEqual(len(self.audit(self.ns['DEMO'])['train_ids']),6)
        row=self.ns['_parse'](self.ns['DEMO'])[0]
        with self.assertRaises(FrozenInstanceError):row.label=1

    def test_errors_fail_instead_of_dropping_records(self):
        bad=[None,'','id,split,x,label\n','id,x,split,label\na,0,train,0\n',
             self.ns['DEMO']+'\n',self.ns['DEMO']+'a,test,0,0\n',self.ns['DEMO']+'"bad\n']
        for fields in [('z','test','NaN','0'),('z','test','1.0','0'),('z','test','1000001','0'),
                       ('z','test','0','True'),('z','validation','0','0'),(' z','test','0','0'),
                       ('z','test','0'),('z','test','0','0','extra')]:
            bad.append(self.ns['DEMO']+','.join(fields)+'\n')
        for text in bad:
            with self.assertRaises(ValueError):self.audit(text)
        for records in [self.records[:6],self.records[6:]]:
            with self.assertRaises(ValueError):self.audit(make_csv(records))
        for thresholds in [None,[],(),{2,4},(True,),('4',),(4.0,),(1000001,)]:
            with self.assertRaises(ValueError):self.audit(self.ns['DEMO'],thresholds)

    def test_threshold_boundary_baseline_and_training_tie(self):
        rows=[('a','train',0,0),('b','train',10,1),('c','test',5,1)]
        a=self.audit(make_csv(rows),(9,1))
        self.assertEqual(a['model'],{'threshold':1,'baseline_label':0})
        self.assertEqual(a['test']['errors'],0);self.assertEqual(a['baseline_test']['errors'],1)
        b=self.audit(make_csv([('a','train',4,1),('b','test',4,1)]),(4,5))
        self.assertEqual(b['model'],{'threshold':4,'baseline_label':1})
        self.assertEqual(b['test']['confusion'],[0,0,0,1])


if __name__=='__main__':unittest.main()
