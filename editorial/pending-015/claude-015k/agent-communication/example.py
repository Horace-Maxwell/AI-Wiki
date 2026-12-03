"""Original deterministic Contract Net simulation with FIPA-style message fields.
No network, no language model: every participant is a scripted rule."""
import json

PROTOCOL = 'fipa-contract-net'
ROLE_SENDS = {
    'initiator': {'cfp', 'accept-proposal', 'reject-proposal', 'cancel', 'not-understood'},
    'participant': {'propose', 'refuse', 'inform', 'failure', 'not-understood'},
}
ALLOWED_REPLIES = {
    'cfp': {'propose', 'refuse', 'not-understood'},
    'propose': {'accept-proposal', 'reject-proposal', 'not-understood'},
    'accept-proposal': {'inform', 'failure', 'not-understood'},
    'reject-proposal': set(),
}


def message(performative, sender, receiver, time, conversation_id='cn-1', **extra):
    msg = dict(performative=performative, sender=sender, receiver=receiver, time=time,
               protocol=PROTOCOL, conversation_id=conversation_id)
    msg.update(extra)
    return msg


def violations(trace, roles, conversation_id='cn-1'):
    """Return (index, reason) pairs for messages breaking the protocol rules used here."""
    found, sent = [], {}
    for index, msg in enumerate(trace):
        act = msg.get('performative')
        if not act:
            found.append((index, 'missing performative'))
            continue
        role = roles.get(msg.get('sender'))
        if act not in ROLE_SENDS.get(role, set()):
            found.append((index, f'{role} may not send {act}'))
        if msg.get('protocol') == PROTOCOL and msg.get('conversation_id') != conversation_id:
            found.append((index, 'wrong or missing conversation-id'))
        target = msg.get('in_reply_to')
        if target is not None:
            earlier = sent.get(target)
            if earlier is None or earlier['receiver'] != msg['sender']:
                found.append((index, 'in-reply-to names no message sent to this agent'))
            elif act not in ALLOWED_REPLIES.get(earlier['performative'], set()):
                found.append((index, f'{act} is not a reply to {earlier["performative"]}'))
        if 'reply_with' in msg:
            sent[msg['reply_with']] = msg
    return found


def contract_net(bids, deadline=10, horizon=1000):
    """bids: name -> (kind, arrival_time, price). kind is propose/refuse/confused/silent."""
    trace = [message('cfp', 'buyer', name, 0, reply_with=f'cfp-{name}', reply_by=deadline,
                     ontology='translation', content='translate 5 pages') for name in bids]
    replies = []
    for name, (kind, arrival, price) in bids.items():
        if kind == 'silent':
            continue
        act = {'propose': 'propose', 'refuse': 'refuse', 'confused': 'not-understood'}[kind]
        extra = {'content': price} if kind == 'propose' else {}
        replies.append(message(act, name, 'buyer', arrival, in_reply_to=f'cfp-{name}',
                               reply_with=f'{act}-{name}', **extra))
    replies.sort(key=lambda m: (m['time'], m['sender']))
    trace.extend(replies)
    close = deadline if deadline is not None else max([m['time'] for m in replies] + [horizon])
    if deadline is None and any(kind == 'silent' for kind, _, _ in bids.values()):
        return dict(trace=trace, winner=None, blocked=True, close_time=horizon)
    on_time = [m for m in replies if m['performative'] == 'propose' and m['time'] <= close]
    late = [m for m in replies if m['performative'] == 'propose' and m['time'] > close]
    winner = min(on_time, key=lambda m: (m['content'], m['sender'])) if on_time else None
    for m in on_time:
        act = 'accept-proposal' if m is winner else 'reject-proposal'
        trace.append(message(act, 'buyer', m['sender'], close, in_reply_to=m['reply_with'],
                             reply_with=f'{act}-{m["sender"]}', content=m['content']))
    for m in late:
        trace.append(message('reject-proposal', 'buyer', m['sender'], max(close, m['time']),
                             in_reply_to=m['reply_with'], reply_with=f'late-{m["sender"]}',
                             content='late'))
    if winner:
        trace.append(message('inform', winner['sender'], 'buyer', close + 5,
                             in_reply_to=f'accept-proposal-{winner["sender"]}', content='done'))
    return dict(trace=trace, winner=winner['sender'] if winner else None,
                price=winner['content'] if winner else None, blocked=False, close_time=close)


def inform_feasible(sender_believes_phi, view_of_receiver):
    """Operational inform precondition: B_i phi and not B_i(Bif_j phi or Uif_j phi)."""
    return sender_believes_phi and view_of_receiver == 'unknown'


def suggested_act(sender_believes_phi, view_of_receiver):
    if not sender_believes_phi:
        return 'none'
    return {'unknown': 'inform', 'uncertain': 'confirm', 'believes_not': 'disconfirm',
            'believes': 'none'}[view_of_receiver]


BIDS = {'p1': ('propose', 3, 40), 'p2': ('refuse', 2, None), 'p3': ('propose', 12, 35),
        'p4': ('confused', 4, None), 'p5': ('silent', None, None)}
ROLES = {'buyer': 'initiator', **{name: 'participant' for name in BIDS}}

if __name__ == '__main__':
    run = contract_net(BIDS)
    counts = {}
    for m in run['trace']:
        counts[m['performative']] = counts.get(m['performative'], 0) + 1
    ignore_deadline = min((p, n) for n, (k, _, p) in BIDS.items() if k == 'propose')
    bad = [
        {k: v for k, v in run['trace'][5].items() if k != 'performative'},
        message('accept-proposal', 'p1', 'buyer', 3),
        message('propose', 'p1', 'buyer', 3, conversation_id='cn-9', in_reply_to='cfp-p1'),
        message('propose', 'p2', 'buyer', 3, in_reply_to='cfp-p9'),
        message('inform', 'p1', 'buyer', 3, in_reply_to='cfp-p1'),
    ]
    detected = [violations(run['trace'][:5] + [b], ROLES)[-1:] for b in bad]
    views = ['unknown', 'uncertain', 'believes_not', 'believes']
    print(json.dumps(dict(
        messages=len(run['trace']), by_performative=dict(sorted(counts.items())),
        winner=run['winner'], price=run['price'], close_time=run['close_time'],
        lowest_price_ignoring_deadline=dict(price=ignore_deadline[0], agent=ignore_deadline[1]),
        clean_trace_violations=len(violations(run['trace'], ROLES)),
        injected_errors_detected=sum(bool(d) for d in detected),
        injected_error_reasons=[d[0][1] if d else None for d in detected],
        no_deadline=dict((k, v) for k, v in contract_net(BIDS, deadline=None).items() if k != 'trace'),
        inform_feasible={v: inform_feasible(True, v) for v in views},
        suggested_act={v: suggested_act(True, v) for v in views},
        sender_without_belief=suggested_act(False, 'unknown'),
    ), indent=2))
