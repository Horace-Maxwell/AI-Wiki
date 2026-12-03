"""Synthetic, in-process MCP-style session (spec version 2025-11-25 rules, simplified).

No model, no network, no real MCP SDK: a scripted client talks to a scripted
server through a list of newline-delimited JSON strings, the way the stdio
transport frames messages. The code checks a subset of the published rules.
"""
import json
import math

SERVER_VERSIONS = ['2025-11-25', '2025-06-18', '2025-03-26']   # newest first
TOOLS = [{'name': f'tool_{i}', 'inputSchema': {'type': 'object'}} for i in range(5)]
PAGE = 2


def negotiate(requested, server_versions):
    """Echo the requested version if supported, otherwise offer the newest supported one."""
    return requested if requested in server_versions else server_versions[0]


def classify(text):
    """Return (kind, message, problem) for one stdio line."""
    if '\n' in text:
        return 'reject', None, 'embedded newline breaks stdio framing'
    try:
        msg = json.loads(text)
    except json.JSONDecodeError:
        return 'reject', None, 'parse error (-32700)'
    if isinstance(msg, list):
        return 'reject', None, 'batch array (removed from MCP in 2025-06-18)'
    if not isinstance(msg, dict) or msg.get('jsonrpc') != '2.0':
        return 'reject', None, 'not a JSON-RPC 2.0 object (-32600)'
    has_id = 'id' in msg
    if 'method' in msg:
        if not has_id:
            return 'notification', msg, None
        if msg['id'] is None or isinstance(msg['id'], bool) or not isinstance(msg['id'], (str, int)):
            return 'reject', None, 'request id must be string or integer, never null (-32600)'
        return 'request', msg, None
    if has_id and (('result' in msg) != ('error' in msg)):
        return 'response', msg, None
    return 'reject', None, 'response needs exactly one of result/error (-32600)'


class Server:
    def __init__(self):
        self.state = 'new'
        self.seen_ids = set()
        self.version = None
        self.log = []

    def error(self, mid, code, text):
        return {'jsonrpc': '2.0', 'id': mid, 'error': {'code': code, 'message': text}}

    def ok(self, mid, result):
        return {'jsonrpc': '2.0', 'id': mid, 'result': result}

    def handle(self, line):
        kind, msg, problem = classify(line)
        if kind == 'reject':
            self.log.append(('rejected', problem))
            return None
        if kind == 'notification':
            if msg['method'] == 'notifications/initialized' and self.state == 'initializing':
                self.state = 'operating'
            self.log.append(('notification', msg['method']))
            return None
        if kind == 'response':
            return None
        mid, method = msg['id'], msg['method']
        if mid in self.seen_ids:
            self.log.append(('rejected', f'id {mid!r} reused in this session'))
            return self.error(mid, -32600, 'duplicate request id')
        self.seen_ids.add(mid)
        if method == 'ping':
            return self.ok(mid, {})
        if method == 'initialize':
            if self.state != 'new':
                return self.error(mid, -32600, 'already initialized')
            self.version = negotiate(msg['params']['protocolVersion'], SERVER_VERSIONS)
            self.state = 'initializing'
            return self.ok(mid, {'protocolVersion': self.version,
                                 'capabilities': {'tools': {'listChanged': True}},
                                 'serverInfo': {'name': 'toy-server', 'version': '0.1'}})
        if self.state == 'new':
            return self.error(mid, -32600, 'initialize first')
        if method == 'tools/list':
            start = int(msg.get('params', {}).get('cursor', '0'))
            page = TOOLS[start:start + PAGE]
            result = {'tools': [t['name'] for t in page]}
            if start + PAGE < len(TOOLS):
                result['nextCursor'] = str(start + PAGE)
            return self.ok(mid, result)
        if method == 'tools/call':
            name = msg['params'].get('name')
            args = msg['params'].get('arguments', {})
            if name not in {t['name'] for t in TOOLS}:
                return self.error(mid, -32602, f'Unknown tool: {name}')
            if not isinstance(args.get('n'), int) or isinstance(args.get('n'), bool) or args['n'] < 0:
                return self.ok(mid, {'content': [{'type': 'text', 'text': 'n must be a non-negative integer'}],
                                     'isError': True})
            return self.ok(mid, {'content': [{'type': 'text', 'text': str(args['n'] ** 2)}],
                                 'structuredContent': {'square': args['n'] ** 2}, 'isError': False})
        return self.error(mid, -32601, f'Method not found: {method}')


def send(server, msg, trace):
    line = json.dumps(msg) if not isinstance(msg, str) else msg
    trace.append(('C->S', line))
    reply = server.handle(line)
    if reply is not None:
        trace.append(('S->C', json.dumps(reply)))
    return reply


def session(client_version, client_supported):
    server, trace = Server(), []
    early = send(server, {'jsonrpc': '2.0', 'id': 0, 'method': 'tools/list'}, trace)
    init = send(server, {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
                         'params': {'protocolVersion': client_version, 'capabilities': {},
                                    'clientInfo': {'name': 'toy-client', 'version': '0.1'}}}, trace)
    agreed = init['result']['protocolVersion']
    if agreed not in client_supported:
        return server, trace, early, agreed, 'client disconnects'
    send(server, {'jsonrpc': '2.0', 'method': 'notifications/initialized'}, trace)
    return server, trace, early, agreed, 'operating'


print('== 1. Version negotiation ==')
cases = [('2025-11-25', ['2025-11-25']),
         ('2026-01-01', ['2026-01-01', '2025-11-25']),
         ('2026-01-01', ['2026-01-01', '2025-06-18']),
         ('2025-03-26', ['2025-03-26'])]
for requested, supported in cases:
    srv, tr, early, agreed, outcome = session(requested, supported)
    print(f'client asks {requested}, supports {supported} -> server answers {agreed}: {outcome}')
print('request sent before initialize ->', early['error'])

print('\n== 2. A full toy session ==')
srv, trace, _, _, _ = session('2025-11-25', ['2025-11-25'])
next_id, cursor, names, pages = 2, None, [], 0
while True:
    params = {} if cursor is None else {'cursor': cursor}
    r = send(srv, {'jsonrpc': '2.0', 'id': next_id, 'method': 'tools/list', 'params': params}, trace)
    next_id += 1
    pages += 1
    names += r['result']['tools']
    cursor = r['result'].get('nextCursor')
    if cursor is None:
        break
print(f'tools/list pages: {pages} (ceil({len(TOOLS)}/{PAGE}) = {math.ceil(len(TOOLS) / PAGE)}), tools: {names}')
calls = [('tool_3', {'n': 7}), ('tool_3', {'n': -1}), ('tool_9', {'n': 2})]
for name, args in calls:
    r = send(srv, {'jsonrpc': '2.0', 'id': next_id, 'method': 'tools/call',
                   'params': {'name': name, 'arguments': args}}, trace)
    next_id += 1
    if 'error' in r:
        print(f'tools/call {name} {args}: protocol error {r["error"]["code"]} {r["error"]["message"]}')
    else:
        print(f'tools/call {name} {args}: isError={r["result"]["isError"]} '
              f'text={r["result"]["content"][0]["text"]!r}')
r = send(srv, {'jsonrpc': '2.0', 'id': next_id, 'method': 'resources/list'}, trace)
print('resources/list (capability not declared) ->', r['error']['code'], r['error']['message'])
kinds = {}
for direction, line in trace:
    k = classify(line)[0]
    kinds[(direction, k)] = kinds.get((direction, k), 0) + 1
print('message counts:', {f'{d} {k}': n for (d, k), n in sorted(kinds.items())}, 'total', len(trace))

print('\n== 3. Malformed inputs caught by the classifier ==')
bad = [
    '{"jsonrpc": "2.0", "id": null, "method": "ping"}',
    '[{"jsonrpc": "2.0", "id": 20, "method": "ping"}]',
    '{"jsonrpc": "2.0", "id": 21, "result": {}, "error": {"code": 1, "message": "x"}}',
    '{"jsonrpc": "2.0", "id": 22,\n "method": "ping"}',
    '{"jsonrpc": "1.0", "id": 23, "method": "ping"}',
    '{"jsonrpc": "2.0", "id": 2, "method": "ping"}',
]
for line in bad:
    before = len(srv.log)
    reply = srv.handle(line)
    problem = srv.log[-1][1] if len(srv.log) > before else 'accepted'
    shown = line.replace('\n', '\\n')
    print(f'{shown:<84} -> {problem}' + (f' [reply code {reply["error"]["code"]}]' if reply else ''))

print('\n== 4. Timeout and cancellation race (one-way latency l, timeout T) ==')
l, T = 0.2, 3.0
durations = [0.5, 1.0, 2.0, 2.5, 2.7, 2.9, 3.2, 4.0, 6.0, 9.0]
zones = {'answered in time': 0, 'finished but client gave up': 0, 'cancelled while running': 0}
for d in durations:
    if d + 2 * l <= T:
        zones['answered in time'] += 1
    elif d <= T:
        zones['finished but client gave up'] += 1
    else:
        zones['cancelled while running'] += 1
print(f'boundaries: d <= T-2l = {T - 2 * l:.1f} answered; {T - 2 * l:.1f} < d <= T = {T:.1f} wasted; d > {T:.1f} cancelled')
print('durations', durations, '->', zones)

print('\n== 5. MCP task status transitions (2025-11-25, experimental) ==')
ALLOWED = {'working': {'input_required', 'completed', 'failed', 'cancelled'},
           'input_required': {'working', 'completed', 'failed', 'cancelled'}}


def valid_path(path):
    if path[0] != 'working':
        return False, 'must start in working'
    for a, b in zip(path, path[1:]):
        if b not in ALLOWED.get(a, set()):
            return False, f'{a} -> {b} not allowed'
    return True, 'ok'


for p in [['working', 'input_required', 'working', 'completed'],
          ['working', 'cancelled'],
          ['working', 'completed', 'working'],
          ['input_required', 'completed'],
          ['working', 'failed', 'cancelled']]:
    print(' -> '.join(p), ':', valid_path(p))
