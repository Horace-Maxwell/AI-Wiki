import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-protocols')
TOOLS = ns['TOOLS']
PAGE = ns['PAGE']
Server = ns['Server']

n_tools = len(TOOLS)                      # 5
pages = math.ceil(n_tools / PAGE)         # 3

srv = Server()
early = srv.handle(json.dumps({'jsonrpc': '2.0', 'id': 0, 'method': 'tools/list'}))
early_code = abs(early['error']['code'])  # 32600 (displayed with minus)

srv.handle(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
                       'params': {'protocolVersion': '2025-11-25'}}))
srv.handle(json.dumps({'jsonrpc': '2.0', 'method': 'notifications/initialized'}))

ok_res = srv.handle(json.dumps({'jsonrpc': '2.0', 'id': 5, 'method': 'tools/call',
                                'params': {'name': 'tool_3', 'arguments': {'n': 7}}}))
sq_val = int(ok_res['result']['content'][0]['text'])  # 49

terr = srv.handle(json.dumps({'jsonrpc': '2.0', 'id': 6, 'method': 'tools/call',
                              'params': {'name': 'tool_3', 'arguments': {'n': -1}}}))
assert terr['result']['isError'] is True

perr = srv.handle(json.dumps({'jsonrpc': '2.0', 'id': 7, 'method': 'tools/call',
                              'params': {'name': 'tool_9', 'arguments': {'n': 2}}}))
proto_code = abs(perr['error']['code'])   # 32602

OUT = R / 'public' / 'anim' / 'agent-protocols'
dims = {}


def scene_session_handshake_and_errors():
    sc = Scene(bi('Handshake first, then split the two errors',
                  '先谈妥会话，再分流两类错误'), h=252)

    # Three role boxes at top (y=12..44)
    sc.rect('r-mod', 14, 12, 96, 32, fill='#172136', stroke=PURPLE, sw=1.6, rx=6, o=0)
    sc.text('t-mod', 62, 33, bi('AI Model', '语言模型'), size=13, color=WHITE, weight=600, o=0)

    sc.rect('r-cli', 142, 12, 116, 32, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('t-cli', 200, 33, bi('Host / Client', '宿主 / 客户端'), size=13, color=WHITE, weight=600, o=0)

    sc.rect('r-srv', 286, 12, 100, 32, fill='#172136', stroke=TEAL, sw=1.6, rx=6, o=0)
    sc.text('t-srv', 336, 33, bi('Tool Server', '工具服务器'), size=13, color=WHITE, weight=600, o=0)

    # Lane 1 (y=82): Premature call before initialize -> rejected
    sc.arrow('a-early', 206, 82, 330, 82, color=RED, sw=2.0, o=0)
    sc.text('l-early', 270, 72,
            bi('Call before init: rejected ✗', '未握手先调用：直接拒绝 ✗'),
            size=13, color=RED, weight=600, o=0)

    # Lane 2 (y=126/132): 1-round handshake + 3-page tool discovery
    sc.arrow('a-init', 206, 126, 330, 126, color=TEAL, sw=2.0, o=0)
    sc.arrow('a-init2', 330, 132, 206, 132, color=TEAL, sw=2.0, o=0)
    sc.text('l-init', 270, 116,
            bi(f'Handshake + {pages} list pages ✓', f'单轮握手 + {pages} 页工具列表 ✓'),
            size=13, color=TEAL, weight=600, o=0)

    # Lane 3 (y=176): Tool execution error (bad argument -1) flows through Host to AI Model
    sc.arrow('a-terr-s', 330, 176, 206, 176, color=PURPLE, sw=2.2, o=0)
    sc.arrow('a-terr-m', 194, 176, 68, 176, color=PURPLE, sw=2.2, o=0)
    sc.text('l-terr-s', 278, 166,
            bi('Tool error (−1)', '参数错(−1)结果'),
            size=13, color=PURPLE, weight=600, o=0)
    sc.text('l-terr-m', 126, 166,
            bi(f'Model fixes → {sq_val} ✓', f'模型自纠 → {sq_val} ✓'),
            size=13, color=PURPLE, weight=600, o=0)

    # Lane 4 (y=220): Protocol error (unknown tool) stops at Host / Client
    sc.arrow('a-perr', 330, 220, 208, 220, color=RED, sw=2.2, o=0)
    sc.rect('stop-c', 195, 212, 7, 16, fill=RED, rx=2, o=0)
    sc.text('l-perr', 278, 210,
            bi(f'Unknown tool (−{proto_code})', f'未知工具 (−{proto_code})'),
            size=13, color=RED, weight=600, o=0)
    sc.text('l-stop', 116, 224,
            bi('Stops at host ✗', '宿主拦截，不进模型'),
            size=13, color=RED, weight=600, o=0)

    # Step 1: Parties + premature request rejected
    sc.change(bi('In a made-up session, the model is not on the wire: client and server talk, and asking for tools before handshake is rejected.',
                 '在虚构会话中，语言模型并不直接上链通信；客户端与服务器未完成初始化握手前请求工具会被拒绝。'), {
        'r-mod': {'o': 1}, 't-mod': {'o': 1},
        'r-cli': {'o': 1}, 't-cli': {'o': 1},
        'r-srv': {'o': 1}, 't-srv': {'o': 1},
        'a-early': {'o': 1, 'stroke': YELLOW}, 'l-early': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: 1-round initialize + 3 pages of tools/list (5 tools, 2 per page)
    sc.change(bi(f'Initialization agrees on version and capabilities in one round; listing {n_tools} tools at {PAGE} per page then takes {pages} round trips.',
                 f'初始化用单轮协商敲定版本与能力（不兼容则断开）；随后按每页 {PAGE} 个列出 {n_tools} 个工具共需 {pages} 次往返。'), {
        'a-early': {'stroke': RED, 'o': 0.55}, 'l-early': {'fill': RED, 'o': 0.75},
        'a-init': {'o': 1, 'stroke': YELLOW}, 'a-init2': {'o': 1, 'stroke': YELLOW},
        'l-init': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Tool execution error (negative input) travels as normal data to the model
    sc.change(bi(f'A bad tool input (minus one) returns inside a normal result marked as an error, reaching the model so it can retry (7 gives {sq_val}).',
                 f'工具输入有误（如负数 −1）会装在带错误标记的正常结果里传给模型，方便模型改成 7 并算出 {sq_val}。'), {
        'a-init': {'stroke': TEAL}, 'a-init2': {'stroke': TEAL}, 'l-init': {'fill': TEAL},
        'a-terr-s': {'o': 1, 'stroke': YELLOW}, 'a-terr-m': {'o': 1, 'stroke': YELLOW},
        'l-terr-s': {'o': 1, 'fill': YELLOW}, 'l-terr-m': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Protocol error (unknown tool) stops at the client/host
    sc.change(bi(f'Calling an unknown tool name returns a protocol error (−{proto_code}) that stops at the host: the request itself broke session rules.',
                 f'调用不存在的工具名则返回协议层错误（−{proto_code}）并停在宿主客户端：这是请求本身违背了会话约定。'), {
        'a-terr-s': {'stroke': PURPLE}, 'a-terr-m': {'stroke': PURPLE},
        'l-terr-s': {'fill': PURPLE}, 'l-terr-m': {'fill': PURPLE},
        'a-perr': {'o': 1, 'stroke': YELLOW}, 'stop-c': {'o': 1, 'fill': YELLOW},
        'l-perr': {'o': 1, 'fill': YELLOW}, 'l-stop': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy session, a protocol settles version and tool discovery first, then separates model-fixable faults from wire errors.',
                 '在这个玩具会话里，协议先解决版本握手与工具发现，再把模型可纠正的业务报错与底层协议错误分开。'), {
        'a-perr': {'stroke': RED}, 'stop-c': {'fill': RED},
        'l-perr': {'fill': RED}, 'l-stop': {'fill': RED},
    })

    return sc


dims['session-handshake-and-errors'] = scene_session_handshake_and_errors().write(OUT, 'session-handshake-and-errors')
print(json.dumps(dims))
