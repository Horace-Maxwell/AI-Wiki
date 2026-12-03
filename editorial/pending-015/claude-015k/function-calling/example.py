"""Original JSON-RPC-shaped tool dispatcher with fictional inventory; no model, network or real order."""
import copy
import hashlib
import json
import random

SCHEMAS = {
    'inventory.get': {'type': 'object', 'properties': {'sku': {'type': 'string'}},
                      'required': ['sku'], 'additionalProperties': False},
    'inventory.reserve': {'type': 'object',
                          'properties': {'sku': {'type': 'string'},
                                         'quantity': {'type': 'integer', 'minimum': 1, 'maximum': 9},
                                         'key': {'type': 'string'}},
                          'required': ['sku', 'quantity', 'key'], 'additionalProperties': False},
}
SIDE_EFFECTS = {'inventory.reserve'}
PERMISSIONS = {'reader': {'inventory.get'}, 'buyer': {'inventory.get', 'inventory.reserve'}}


def is_type(value, name):
    """JSON types; Python bool is excluded from numbers, and integer means zero fractional part."""
    number = isinstance(value, (int, float)) and not isinstance(value, bool)
    return {'object': isinstance(value, dict), 'string': isinstance(value, str),
            'number': number, 'integer': number and float(value).is_integer()}[name]


def check(value, schema, path='params'):
    """Subset only: type, properties, required, additionalProperties false, minimum, maximum."""
    if not is_type(value, schema['type']):
        return ['%s: expected %s' % (path, schema['type'])]
    errors = []
    if schema['type'] == 'object':
        for name in schema.get('required', []):
            if name not in value:
                errors.append('%s: missing %s' % (path, name))
        for name, child in value.items():
            if name in schema.get('properties', {}):
                errors += check(child, schema['properties'][name], path + '.' + name)
            elif schema.get('additionalProperties') is False:
                errors.append('%s: unexpected %s' % (path, name))
    if 'minimum' in schema and value < schema['minimum']:
        errors.append('%s: below minimum' % path)
    if 'maximum' in schema and value > schema['maximum']:
        errors.append('%s: above maximum' % path)
    return errors


def strict_pairs(pairs):
    seen = {}
    for name, value in pairs:
        if name in seen:
            raise ValueError('duplicate key')
        seen[name] = value
    return seen


def reject_constant(name):
    raise ValueError('non-JSON constant ' + name)


def error(ident, code, message):
    return {'jsonrpc': '2.0', 'error': {'code': code, 'message': message}, 'id': ident}


class Server:
    def __init__(self):
        self.stock, self.ledger, self.effects = {'BOOK': 5, 'PEN': 8}, {}, 0

    def handle_text(self, text, principal, confirmed=False):
        try:
            message = json.loads(text, object_pairs_hook=strict_pairs, parse_constant=reject_constant)
        except ValueError:
            return error(None, -32700, 'Parse error')
        if isinstance(message, list):
            if not message:
                return error(None, -32600, 'Invalid Request')
            replies = [self.handle(item, principal, confirmed) for item in message]
            return [reply for reply in replies if reply is not None] or None
        return self.handle(message, principal, confirmed)

    def handle(self, request, principal, confirmed):
        ident = request.get('id') if isinstance(request, dict) else None
        valid_id = 'id' not in request if isinstance(request, dict) else False
        valid_id = valid_id or ident is None or isinstance(ident, str) or is_type(ident, 'number')
        if (not isinstance(request, dict) or request.get('jsonrpc') != '2.0'
                or not isinstance(request.get('method'), str) or not valid_id
                or not isinstance(request.get('params', {}), (dict, list))):
            return error(ident if valid_id else None, -32600, 'Invalid Request')
        reply = self.dispatch(request, principal, confirmed)
        return None if 'id' not in request else dict(reply, jsonrpc='2.0', id=ident)

    def dispatch(self, request, principal, confirmed):
        method, params = request['method'], request.get('params', {})
        if method not in SCHEMAS:
            return {'error': {'code': -32601, 'message': 'Method not found'}}
        problems = check(params, SCHEMAS[method])
        if problems:
            return {'error': {'code': -32602, 'message': 'Invalid params', 'data': problems}}
        if method not in PERMISSIONS.get(principal, set()):
            return {'error': {'code': 1001, 'message': 'Permission denied'}}
        if method in SIDE_EFFECTS and not confirmed:
            return {'error': {'code': 1002, 'message': 'Confirmation required'}}
        if params['sku'] not in self.stock:
            return {'error': {'code': 1003, 'message': 'Unknown SKU'}}
        if method == 'inventory.get':
            return {'result': {'available': self.stock[params['sku']]}}
        quantity = int(params['quantity'])
        digest = hashlib.sha256(json.dumps([params['sku'], quantity], sort_keys=True).encode()).hexdigest()
        slot = (principal, params['key'])
        if slot in self.ledger:
            old, receipt = self.ledger[slot]
            if old != digest:
                return {'error': {'code': 1004, 'message': 'Key reused with different arguments'}}
            return {'result': dict(copy.deepcopy(receipt), replayed=True)}
        if quantity > self.stock[params['sku']]:
            return {'error': {'code': 1005, 'message': 'Insufficient stock'}}
        self.stock[params['sku']] -= quantity
        self.effects += 1
        receipt = {'reserved': quantity, 'remaining': self.stock[params['sku']], 'replayed': False}
        self.ledger[slot] = (digest, copy.deepcopy(receipt))
        return {'result': receipt}


def call(ident, method, **params):
    return json.dumps({'jsonrpc': '2.0', 'method': method, 'params': params, 'id': ident})


def code(reply):
    return reply['error']['code'] if 'error' in reply else 'ok'


def experiment():
    server, log = Server(), []
    # Synthetic stand-ins for model-proposed calls, including malformed ones.
    proposals = [
        ('truncated JSON', 'buyer', '{"jsonrpc": "2.0", "method": "inventory.get", "params": {"sku"', True),
        ('NaN literal', 'buyer', '{"jsonrpc":"2.0","method":"inventory.get","params":{"sku":NaN},"id":1}', True),
        ('duplicate key', 'buyer', '{"jsonrpc":"2.0","method":"inventory.get","params":{"sku":"BOOK","sku":"PEN"},"id":2}', True),
        ('invented method', 'buyer', call(3, 'inventory.delete', sku='BOOK'), True),
        ('boolean quantity', 'buyer', call(4, 'inventory.reserve', sku='BOOK', quantity=True, key='k0'), True),
        ('extra argument', 'buyer', call(5, 'inventory.reserve', sku='BOOK', quantity=1, key='k0', admin=True), True),
        ('reader may not reserve', 'reader', call(6, 'inventory.reserve', sku='BOOK', quantity=1, key='k0'), True),
        ('no user confirmation', 'buyer', call(7, 'inventory.reserve', sku='BOOK', quantity=1, key='k0'), False),
        ('unknown SKU', 'buyer', call(8, 'inventory.reserve', sku='CHAIR', quantity=1, key='k0'), True),
        ('quantity 2.0 is a JSON Schema integer', 'buyer', call(9, 'inventory.reserve', sku='PEN', quantity=2.0, key='k1'), True),
    ]
    for label, who, text, confirmed in proposals:
        log.append({'case': label, 'code': code(server.handle_text(text, who, confirmed))})
    first = call(10, 'inventory.reserve', sku='BOOK', quantity=2, key='k2')
    server.handle_text(first, 'buyer', True)  # Response deliberately discarded: simulated loss.
    log.append({'case': 'lost response after commit', 'stock': dict(server.stock), 'effects': server.effects})
    retry = server.handle_text(call(11, 'inventory.reserve', sku='BOOK', quantity=2, key='k2'), 'buyer', True)
    log.append({'case': 'retry with same key, new id', 'code': code(retry), 'result': retry['result'],
                'effects': server.effects})
    changed = server.handle_text(call(12, 'inventory.reserve', sku='BOOK', quantity=1, key='k2'), 'buyer', True)
    log.append({'case': 'same key, changed quantity', 'code': code(changed)})
    fresh = server.handle_text(call(13, 'inventory.reserve', sku='BOOK', quantity=2, key='k3'), 'buyer', True)
    log.append({'case': 'same arguments, new key', 'code': code(fresh), 'result': fresh['result']})
    batch = [json.loads(call('a', 'inventory.get', sku='BOOK')), json.loads(call('b', 'inventory.get', sku='PEN')),
             {'jsonrpc': '2.0', 'method': 'inventory.get', 'params': {'sku': 'PEN'}}, {'foo': 'bar'}]
    replies = server.handle_text(json.dumps(batch), 'reader')
    random.Random(1).shuffle(replies)
    by_id = {reply['id']: reply for reply in replies if reply['id'] is not None}
    return {'synthetic': True, 'log': log,
            'batch': {'sent': len(batch), 'replies': len(replies), 'arrival_order': [r['id'] for r in replies],
                      'matched': {k: by_id[k]['result'] for k in ('a', 'b')},
                      'uncorrelated_errors': sum(r['id'] is None for r in replies)},
            'final_stock': server.stock, 'successful_effects': server.effects, 'ledger_entries': len(server.ledger)}


if __name__ == '__main__':
    print(json.dumps(experiment(), indent=1))
