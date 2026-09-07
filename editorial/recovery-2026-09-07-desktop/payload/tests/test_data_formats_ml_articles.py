import contextlib,csv,io,json,re,unittest
from decimal import Decimal,localcontext
from fractions import Fraction
from pathlib import Path


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'data-formats.mdx').read_text()


def rational_text(text):
    sign=-1 if text.startswith('-') else 1
    text=text.removeprefix('-');whole,sep,fraction=text.partition('.')
    return Fraction(sign*int(whole+fraction),10**len(fraction))


class DataFormatArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code=re.findall(r'```python\n(.*?)\n```',article_text('en'),re.S)[0]
        cls.ns={'__name__':'article'};exec(cls.code,cls.ns);cls.Record=cls.ns['Record']
        for name in ('encode_csv','decode_csv','encode_json','decode_json'):setattr(cls,name,staticmethod(cls.ns[name]))

    def test_bilingual_code_and_output(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(self.code,{'__name__':'__main__'})
        for lang in ('en','zh'):
            s=article_text(lang);self.assertEqual(self.code,re.findall(r'```python\n(.*?)\n```',s,re.S)[0])
            self.assertEqual(out.getvalue().strip(),re.findall(r'```text\n(.*?)\n```',s,re.S)[0])
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research'])

    def test_handwritten_wire_fixtures(self):
        rows=(self.Record('0007',Decimal('12.30'),'x,y'),self.Record('0008',None,''))
        csv_wire='id,reading_present,reading,note\r\n0007,1,12.30,"x,y"\r\n0008,0,,\r\n'
        json_wire='{"records":[{"id":"0007","note":"x,y","reading":"12.30"},{"id":"0008","note":"","reading":null}],"schema":1}'
        self.assertEqual(self.encode_csv(rows),csv_wire);self.assertEqual(self.encode_json(rows),json_wire)
        self.assertEqual(self.decode_csv(csv_wire),rows);self.assertEqual(self.decode_json(json_wire),rows)
        hand='{"schema":1,"records":[{"reading":null,"note":"","id":"\\u0030008"},{"reading":"12.30","note":"x,y","id":"0007"}]}'
        self.assertEqual(self.decode_json(hand),rows[::-1])
        quoted='"id","reading_present","reading","note"\n"0007","1","12.30","x,y"\n"0008","0","",""\n'
        self.assertEqual(self.decode_csv(quoted),rows)

    def test_independent_rational_values_and_wire_types(self):
        values=[None,Decimal('0'),Decimal('-0.00'),Decimal('9007199254740993.01'),
                Decimal('1E+3'),Decimal('1E-20'),Decimal('9'*80),Decimal(('9'*60)+'E+20')]
        notes=['',',','"','line 1\nline 2','\r\n','中文','e\u0301','é']
        rows=tuple(self.Record(f'{i:04}',v,note) for i,(v,note) in enumerate(zip(values,notes)))
        csv_rows=list(csv.DictReader(io.StringIO(self.encode_csv(rows),newline='')))
        json_rows=json.loads(self.encode_json(rows))['records']
        for source,c,j in zip(rows,csv_rows,json_rows):
            self.assertEqual(c['id'],source.identity);self.assertEqual(j['id'],source.identity)
            self.assertEqual(c['note'],source.note);self.assertEqual(j['note'],source.note)
            if source.reading is None:
                self.assertEqual(c['reading_present'],'0');self.assertEqual(c['reading'],'');self.assertIsNone(j['reading'])
            else:
                self.assertEqual(c['reading_present'],'1');self.assertIs(type(j['reading']),str)
                expected=Fraction(*source.reading.as_integer_ratio())
                self.assertEqual(rational_text(c['reading']),expected)
                self.assertEqual(rational_text(j['reading']),expected)
        for encode,decode in ((self.encode_csv,self.decode_csv),(self.encode_json,self.decode_json)):
            got=decode(encode(rows));self.assertEqual(got,rows)
            self.assertIs(type(got[3].reading),Decimal)
            self.assertEqual(encode(got),encode(rows))
        self.assertNotEqual(self.decode_json(self.encode_json((rows[4],)))[0].reading.as_tuple(),rows[4].reading.as_tuple())

    def test_context_independence_and_missing_zero_empty(self):
        rows=(self.Record('A',Decimal('123456789.123456789'),'a'),self.Record('B',None,''),self.Record('C',Decimal('-0.00'),''))
        wires=self.encode_csv(rows),self.encode_json(rows)
        with localcontext() as ctx:
            ctx.prec=2;ctx.capitals=0;ctx.Emax=5;ctx.Emin=-5
            self.assertEqual((self.encode_csv(rows),self.encode_json(rows)),wires)
            self.assertEqual(self.decode_csv(wires[0]),rows);self.assertEqual(self.decode_json(wires[1]),rows)
        for encode,decode in ((self.encode_csv,self.decode_csv),(self.encode_json,self.decode_json)):
            self.assertEqual(decode(encode(())),())
            restored=decode(encode(rows));self.assertIsNone(restored[1].reading)
            self.assertEqual(restored[2].reading,0);self.assertEqual(restored[2].note,'')
        self.assertNotEqual(Decimal(float(Decimal('9007199254740993.01'))),Decimal('9007199254740993.01'))

    def test_json_contract_rejections(self):
        bad=['{"schema":1,"schema":1,"records":[]}', '{"schema":true,"records":[]}',
             '{"schema":2,"records":[]}', '{"schema":1,"records":{},"extra":0}',
             '{"schema":1,"records":[{"id":"a","note":"","reading":NaN}]}',
             '{"schema":1,"records":[{"id":"a","\\u0069d":"b","note":"","reading":null}]}']
        base={'id':'a','reading':None,'note':''}
        for row in [dict(base,reading=0),dict(base,reading=''),dict(base,reading='NaN'),
                    dict(base,reading='1e3'),dict(base,reading='+1'),dict(base,reading='01'),dict(base,reading=' 1'),
                    dict(base,id=7),dict(base,note=None),{'id':'a','note':''},dict(base,extra=0)]:
            bad.append(json.dumps({'schema':1,'records':[row]}))
        bad.append(json.dumps({'schema':1,'records':[base,base]}))
        for text in bad:
            with self.assertRaises(ValueError):self.decode_json(text)

    def test_csv_and_encoder_contract_rejections(self):
        header='id,reading_present,reading,note\r\n'
        for body in ['a,0,12.5,\r\n','a,1,,\r\n','a,true,0,\r\n','a,1,01,\r\n',
                     'a,1,1e3,\r\n','a,0,\r\n','a,0,,,extra\r\n','\r\n','a,0,,\r\na,0,,\r\n','"unfinished']:
            with self.assertRaises(ValueError):self.decode_csv(header+body)
        for row in [self.Record('',None,''),self.Record(1,None,''),self.Record('a',1.0,''),
                    self.Record('a',Decimal('NaN'),''),self.Record('a',Decimal('Infinity'),''),
                    self.Record('a',Decimal('1E-21'),''),self.Record('a',Decimal('9'*80+'E+1'),''),
                    self.Record('a',None,'\ud800')]:
            for encode in (self.encode_csv,self.encode_json):
                with self.assertRaises(ValueError):encode([row])
        for encode in (self.encode_csv,self.encode_json):
            with self.assertRaises(ValueError):encode([self.Record('a',None,'x'*4097)])
            with self.assertRaises(ValueError):encode([self.Record('x'*4097,None,'')])
            with self.assertRaises(ValueError):encode(iter(()))
            with self.assertRaises(ValueError):encode([('a',None,'')])


    def test_text_boundary_and_csv_parser_configuration(self):
        row=self.Record('标'*4096,Decimal('0'),'a'*4096)
        self.assertEqual(self.decode_csv(self.encode_csv([row])),(row,))
        self.assertEqual(self.decode_json(self.encode_json([row])),(row,))
        limit=csv.field_size_limit()
        try:
            csv.field_size_limit(1024)
            with self.assertRaises(ValueError):self.encode_csv(())
            with self.assertRaises(ValueError):self.decode_csv('id,reading_present,reading,note\r\n')
            self.assertEqual(csv.field_size_limit(),1024)
        finally:csv.field_size_limit(limit)


if __name__=='__main__':unittest.main()
