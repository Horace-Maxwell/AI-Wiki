"""Bounded JSON ingestion and a single authored invoice contract; not a general schema engine."""
from decimal import Decimal,InvalidOperation
from fractions import Fraction
import json

CATALOG={'notebook':Decimal('3.50'),'clip':Decimal('0.10')}
KEYS={'item','quantity','unit_price','total','currency'}
SCHEMA={'$schema':'https://json-schema.org/draft/2020-12/schema','type':'object','required':sorted(KEYS),'additionalProperties':False,'properties':{
 'item':{'type':'string','minLength':1},'quantity':{'type':'integer','minimum':1,'maximum':10},
 'unit_price':{'type':'number','minimum':0,'maximum':10000},'total':{'type':'number','minimum':0,'maximum':100000},'currency':{'enum':['USD','EUR']}}}


def parse(text):
    if not isinstance(text,str) or len(text.encode('utf-8'))>4096:raise ValueError('JSON text limited to4096 UTF-8 bytes')
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:raise ValueError('duplicate object name')
            result[key]=value
        return result
    def decimal_value(value):
        try:result=Decimal(value)
        except InvalidOperation as exc:raise ValueError('unrepresentable decimal') from exc
        if len(result.as_tuple().digits)>256 or abs(result.as_tuple().exponent)>256:
            raise ValueError('decimal precision or exponent outside ingestion profile')
        return result
    def forbidden(value):raise ValueError('non-JSON numeric constant')
    try:result=json.loads(text,parse_float=decimal_value,parse_constant=forbidden,object_pairs_hook=pairs)
    except (json.JSONDecodeError,RecursionError) as exc:raise ValueError('invalid or over-nested JSON') from exc
    stack=[(result,1)]
    while stack:
        value,depth=stack.pop()
        if isinstance(value,(dict,list)):
            if depth>16:raise ValueError('container depth limited to16')
            children=value.values() if isinstance(value,dict) else value
            stack.extend((child,depth+1) for child in children)
    return result


def number(value):
    return type(value) is int or isinstance(value,Decimal) and value.is_finite()


def schema_valid(obj):
    if not isinstance(obj,dict) or set(obj)!=KEYS:return False
    if not isinstance(obj['item'],str) or not obj['item'] or obj['currency'] not in ['USD','EUR']:return False
    q=obj['quantity']
    if not number(q) or not 1<=q<=10 or q!=int(q):return False
    return all(number(obj[k]) and 0<=obj[k]<=limit for k,limit in [('unit_price',10000),('total',100000)])


def inspect(text):
    try:obj=parse(text)
    except ValueError:return dict(parse=False,schema=False,arithmetic=False,evidence=False)
    schema=schema_valid(obj)
    arithmetic=schema and Fraction(obj['quantity'])*Fraction(obj['unit_price'])==Fraction(obj['total'])
    evidence=arithmetic and obj['item'] in CATALOG and Decimal(obj['unit_price'])==CATALOG[obj['item']] and obj['currency']=='USD'
    return dict(parse=True,schema=bool(schema),arithmetic=bool(arithmetic),evidence=bool(evidence))


def bounded_retry(candidates,limit=2):
    if type(limit) is not int or not 1<=limit<=5:raise ValueError('retry budget1..5 required')
    if not isinstance(candidates,(list,tuple)):raise ValueError('finite candidate list required')
    attempts=[]
    for candidate in candidates[:limit]:
        result=inspect(candidate);attempts.append(result)
        if result['evidence']:return dict(accepted=True,attempts=len(attempts),checks=attempts)
    return dict(accepted=False,attempts=len(attempts),checks=attempts)


def demo():
    good='{"item":"notebook","quantity":2,"unit_price":3.50,"total":7.00,"currency":"USD"}'
    cases={'valid':good,'syntax':good[:-1]+',}','duplicate':good[:-1]+',"quantity":1}',
      'nan':good.replace('3.50','NaN'),'missing':good.replace(',"currency":"USD"',''),
      'extra':good[:-1]+',"approved":true}','boolean':good.replace('"quantity":2','"quantity":true'),
      'fraction':good.replace('"quantity":2','"quantity":2.5'),'wrong_total':good.replace('7.00','7.01'),
      'wrong_currency':good.replace('USD','GBP'),'unknown_item':good.replace('notebook','pencil'),
      'wrong_price':good.replace('3.50','4.00').replace('7.00','8.00'),
      'exact_decimal':'{"item":"clip","quantity":3.0,"unit_price":0.10,"total":0.30,"currency":"USD"}',
      'unsupported_evidence_currency':good.replace('USD','EUR')}
    results={k:inspect(v) for k,v in cases.items()};counts={k:sum(v[k] for v in results.values()) for k in ['parse','schema','arithmetic','evidence']}
    return dict(cases=cases,results=results,counts=counts,total_cases=len(cases),retry_success=bounded_retry([cases['syntax'],good]),retry_exhausted=bounded_retry([cases['syntax'],cases['wrong_total'],good]),schema=SCHEMA)

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
