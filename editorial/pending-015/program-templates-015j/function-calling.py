"""Original fixed-contract dispatcher; fictional inventory, no network or model.

Only this small contract is checked, not arbitrary JSON Schema. The ledger and
stock update are sequential in-memory operations: process crashes, concurrency,
external payments and durable transactions are deliberately outside this model.
"""
import copy
import hashlib
import json
import re


def reject_constants(value):
    raise ValueError('non-JSON constant: '+value)


def unique_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('duplicate object key: '+key)
        result[key]=value
    return result


def decode(raw):
    if not isinstance(raw,str) or len(raw)>4096:raise ValueError('request length/type')
    return json.loads(raw,parse_constant=reject_constants,object_pairs_hook=unique_pairs)


def validate(call):
    if type(call) is not dict or set(call)!={'call_id','name','arguments'}:
        raise ValueError('exact request fields required')
    ident,name,args=call['call_id'],call['name'],call['arguments']
    if type(ident) is not str or not re.fullmatch(r'[A-Za-z0-9_-]{1,32}',ident):
        raise ValueError('invalid call ID')
    if name not in ('inventory','reserve') or type(args) is not dict:
        raise ValueError('unknown function or non-object arguments')
    fields={'sku'} if name=='inventory' else {'sku','quantity'}
    if set(args)!=fields:raise ValueError('missing or extra argument')
    if type(args['sku']) is not str or not re.fullmatch(r'[A-Z]{1,12}',args['sku']):
        raise ValueError('invalid SKU syntax')
    if name=='reserve' and (type(args['quantity']) is not int or not 1<=args['quantity']<=9):
        raise ValueError('quantity must be a Python JSON integer token from1to9')
    # This fixed interface is deliberately narrower than JSON Schema integer:
    # JSON Schema also accepts1.0, whereas this program requires an integer token.
    return call


def request(ident,name,**arguments):
    return json.dumps(dict(call_id=ident,name=name,arguments=arguments))


class Dispatcher:
    def __init__(self):
        self.stock={'BOOK':5,'PEN':8}
        self.permissions={'reader':{'inventory'},'buyer':{'inventory','reserve'}}
        self.ledger={}
        self.effects=0

    def invoke(self,principal,raw,lose_response=False):
        # principal is supplied by the trusted application, never read from JSON.
        call=validate(decode(raw));name,args=call['name'],call['arguments']
        if name not in self.permissions.get(principal,set()):raise PermissionError(name)
        key=(principal,call['call_id'])
        canonical=json.dumps([name,args],sort_keys=True,separators=(',',':'))
        fingerprint=hashlib.sha256(canonical.encode()).hexdigest()
        if key in self.ledger:
            old,result=self.ledger[key]
            if old!=fingerprint:raise ValueError('call ID reused with different request')
            return dict(call_id=call['call_id'],replayed=True,result=copy.deepcopy(result))
        sku=args['sku']
        if sku not in self.stock:result={'ok':False,'error':'unknown SKU'}
        elif name=='inventory':result={'ok':True,'available':self.stock[sku]}
        elif args['quantity']>self.stock[sku]:result={'ok':False,'error':'insufficient stock'}
        else:
            self.stock[sku]-=args['quantity'];self.effects+=1
            result={'ok':True,'reserved':args['quantity'],'remaining':self.stock[sku]}
        # In this single-process simulation nothing can interrupt these two steps.
        self.ledger[key]=(fingerprint,copy.deepcopy(result))
        if lose_response:raise TimeoutError('simulated loss after effect and receipt recorded')
        return dict(call_id=call['call_id'],replayed=False,result=copy.deepcopy(result))


def correlate(expected,responses):
    if len(set(expected))!=len(expected):raise ValueError('duplicate expected ID')
    by_id={}
    for response in responses:
        ident=response['call_id']
        if ident not in expected or ident in by_id:raise ValueError('unexpected/duplicate response')
        by_id[ident]=response
    if set(by_id)!=set(expected):raise ValueError('missing response')
    return [by_id[ident] for ident in expected]


def experiment():
    server=Dispatcher();events=[]
    cases=[('extra-field','buyer',request('bad-extra','reserve',sku='BOOK',quantity=2,admin=True)),
           ('boolean-quantity','buyer',request('bad-bool','reserve',sku='BOOK',quantity=True)),
           ('valid-but-unauthorized','reader',request('denied','reserve',sku='BOOK',quantity=2)),
           ('valid-but-unknown-sku','buyer',request('unknown','reserve',sku='CHAIR',quantity=2))]
    for label,user,raw in cases:
        try:events.append(dict(case=label,response=server.invoke(user,raw)))
        except (ValueError,PermissionError) as error:events.append(dict(case=label,error=type(error).__name__))
    raw=request('reserve-1','reserve',sku='BOOK',quantity=2)
    try:server.invoke('buyer',raw,lose_response=True)
    except TimeoutError:events.append(dict(case='lost-after-commit',stock=server.stock.copy(),effects=server.effects))
    events.append(dict(case='retry-same-ID',response=server.invoke('buyer',raw),effects=server.effects))
    try:server.invoke('buyer',request('reserve-1','reserve',sku='BOOK',quantity=1))
    except ValueError:events.append(dict(case='changed-request-same-ID',error='ValueError'))
    # A different ID is a new operation, not a retry, even with identical arguments.
    events.append(dict(case='same-arguments-new-ID',response=server.invoke('buyer',request('reserve-2','reserve',sku='BOOK',quantity=2))))
    jobs=[request('read-book','inventory',sku='BOOK'),request('read-pen','inventory',sku='PEN')]
    responses=[server.invoke('reader',raw) for raw in jobs]
    ordered=correlate(['read-book','read-pen'],list(reversed(responses)))
    return dict(fictional=True,events=events,ordered_reads=ordered,stock=server.stock,
                successful_effects=server.effects,ledger_entries=len(server.ledger),
                limitations=['No model, network, durable storage or concurrent execution.',
                             'Same-ID replay returns the recorded receipt, not a fresh stock query.',
                             'A syntactically valid request is not necessarily authorized or useful.'])


if __name__=='__main__':print(json.dumps(experiment(),indent=2))
