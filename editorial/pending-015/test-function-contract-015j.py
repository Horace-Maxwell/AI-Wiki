"""Independent conservation, rejection, response association and retry checks."""
from pathlib import Path
import copy,importlib.util,itertools,json,unittest
p=Path(__file__).resolve().parent/'program-templates-015j/function-calling.py'
s=importlib.util.spec_from_file_location('contract',p);M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
class Contract(unittest.TestCase):
 def test_lost_receipt_does_not_duplicate_effect(self):
  d=M.Dispatcher();raw=M.request('r','reserve',sku='BOOK',quantity=2)
  with self.assertRaises(TimeoutError):d.invoke('buyer',raw,True)
  for _ in range(5):self.assertTrue(d.invoke('buyer',raw)['replayed'])
  self.assertEqual((d.stock['BOOK'],d.effects,len(d.ledger)),(3,1,1))
 def test_all_positive_reservation_sequences_conserve_inventory(self):
  for values in itertools.product(range(1,5),repeat=3):
   d=M.Dispatcher();accepted=0
   for i,n in enumerate(values):
    r=d.invoke('buyer',M.request(str(i),'reserve',sku='BOOK',quantity=n))['result']
    if r['ok']:accepted+=n
    self.assertEqual(d.stock['BOOK']+accepted,5);self.assertGreaterEqual(d.stock['BOOK'],0)
 def test_invalid_quantity_does_not_mutate(self):
  for quantity in (True,False,0,-1,10,1.0,'2',None,[],{}):
   d=M.Dispatcher()
   with self.assertRaises(ValueError):d.invoke('buyer',M.request('bad','reserve',sku='BOOK',quantity=quantity))
   self.assertEqual((d.stock['BOOK'],d.effects,d.ledger),(5,0,{}))
 def test_unauthorized_role_cannot_mutate_or_supply_principal(self):
  d=M.Dispatcher()
  with self.assertRaises(PermissionError):d.invoke('reader',M.request('x','reserve',sku='BOOK',quantity=1))
  call=json.loads(M.request('x','reserve',sku='BOOK',quantity=1));call['principal']='buyer'
  with self.assertRaises(ValueError):d.invoke('reader',json.dumps(call))
  self.assertEqual(d.effects,0)
 def test_duplicate_json_keys_and_non_json_constants_rejected(self):
  for raw in ('{"name":"a","name":"b"}','{"a":NaN}','{"a":Infinity}','{"a":-Infinity}'):
   with self.assertRaises(ValueError):M.decode(raw)
 def test_unknown_fields_or_function_do_not_execute(self):
  d=M.Dispatcher()
  for raw in (M.request('x','delete',sku='BOOK'),M.request('x','inventory',sku='BOOK',quantity=1),M.request('x','reserve',sku='BOOK')):
   with self.assertRaises(ValueError):d.invoke('buyer',raw)
  self.assertEqual((d.effects,d.ledger),(0,{}))
 def test_semantic_error_not_structural_error(self):
  d=M.Dispatcher();call=M.request('x','reserve',sku='CHAIR',quantity=1)
  self.assertEqual(d.invoke('buyer',call)['result'],{'ok':False,'error':'unknown SKU'})
  self.assertEqual(d.effects,0);self.assertEqual(len(d.ledger),1)
 def test_same_id_different_request_fails(self):
  d=M.Dispatcher();d.invoke('buyer',M.request('x','reserve',sku='BOOK',quantity=1))
  with self.assertRaises(ValueError):d.invoke('buyer',M.request('x','reserve',sku='BOOK',quantity=2))
  self.assertEqual(d.stock['BOOK'],4)
 def test_new_id_is_new_effect(self):
  d=M.Dispatcher()
  for i in ('one','two'):d.invoke('buyer',M.request(i,'reserve',sku='BOOK',quantity=2))
  self.assertEqual((d.stock['BOOK'],d.effects),(1,2))
 def test_response_order_not_call_order(self):
  rows=[dict(call_id=x,result=x) for x in ('a','b','c')]
  for order in itertools.permutations(rows):self.assertEqual(M.correlate(['a','b','c'],order),rows)
  for bad in (rows[:2],rows+[rows[0]],[dict(call_id='wrong')]):
   with self.assertRaises(ValueError):M.correlate(['a','b','c'],bad)
 def test_recorded_receipt_is_immutable_to_caller_and_not_fresh(self):
  d=M.Dispatcher();raw=M.request('r','inventory',sku='BOOK');response=d.invoke('reader',raw)
  response['result']['available']=-9
  d.invoke('buyer',M.request('buy','reserve',sku='BOOK',quantity=2))
  self.assertEqual(d.invoke('reader',raw)['result']['available'],5)
  self.assertEqual(d.invoke('reader',M.request('fresh','inventory',sku='BOOK'))['result']['available'],3)
 def test_authorization_rechecked_on_replay(self):
  d=M.Dispatcher();raw=M.request('r','reserve',sku='BOOK',quantity=1);d.invoke('buyer',raw)
  d.permissions['buyer'].remove('reserve')
  with self.assertRaises(PermissionError):d.invoke('buyer',raw)
if __name__=='__main__':unittest.main()
