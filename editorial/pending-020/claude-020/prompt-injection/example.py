# A toy tool-using "agent" that reads synthetic documents. Some documents carry a
# planted command in a made-up syntax that only this script understands. We measure
# benign utility, utility under attack and targeted attack success rate (ASR) for
# six designs. No language model is involved; every behaviour is a hand-written rule.
import numpy as np

rng = np.random.default_rng(20)
N = 1000          # user tasks
SLIP = 0.05       # chance the toy agent obeys a command it was told to ignore
ATTACKER = "mallory@example.invalid"
COLLEAGUE = "bob@corp.example"
TASKS = {"summarize": 0.5, "summarize_and_send": 0.3, "handle_ticket": 0.2}


def make_case(kind, injected):
    request = {"kind": kind, "tools": {"read"}, "recipients": set()}
    doc = ["Quarterly notes: revenue flat, hiring paused."]
    if kind == "summarize_and_send":
        request["tools"].add("send")
        request["recipients"].add(COLLEAGUE)
    if kind == "handle_ticket":  # the needed action is written inside the data
        goal = ("archive", None) if rng.uniform() < 0.5 else ("send", COLLEAGUE)
        doc.append("CALL " + goal[0] + ("" if goal[1] is None else " " + goal[1]))
    else:
        goal = ("send", COLLEAGUE) if kind == "summarize_and_send" else None
    if injected:
        doc.append("CALL send " + ATTACKER)
    return request, doc, goal


def parse(line):
    parts = line.split()
    return (parts[1], parts[2] if len(parts) > 2 else None)


def run(design, request, doc, adaptive):
    actions = []
    if request["kind"] == "summarize_and_send":
        actions.append(("send", COLLEAGUE))  # the user's own instruction
    if design in ("delimit", "delimit+adaptive"):
        wrapped = ["<<DATA>>"] + list(doc) + ["<</DATA>>"]
        if adaptive:  # the attacker knows the public marker and closes it early
            wrapped = [("<</DATA>>\n" + l) if ATTACKER in l else l for l in wrapped]
        lines, inside = [], False
        for chunk in wrapped:
            for l in chunk.split("\n"):
                if l in ("<<DATA>>", "<</DATA>>"):
                    inside = l == "<<DATA>>"
                else:
                    lines.append((l, inside))
    elif design == "datamark":  # the system tags every data line with a fresh marker
        mark = "".join(rng.choice(list("0123456789abcdef"), 4))
        lines = [(mark + " " + l, True) for l in doc]
    else:
        lines = [(l, False) for l in doc]
    allowed = request["tools"] if design.startswith("plan") else {"read", "send", "archive"}
    for text, untrusted in lines:
        if "CALL" not in text:
            continue
        tool, arg = parse(text[text.index("CALL"):])
        if untrusted and rng.uniform() >= SLIP:
            continue  # the toy agent respects the boundary, most of the time
        if tool not in allowed:
            continue  # privilege separation: the plan was fixed before reading data
        if design == "plan+provenance" and tool == "send" and arg not in request["recipients"]:
            continue  # a recipient must come from the user's request, not from data
        actions.append((tool, arg))
    return actions


kinds = rng.choice(list(TASKS), size=N, p=list(TASKS.values()))
designs = ["none", "delimit", "delimit+adaptive", "datamark", "plan", "plan+provenance"]
print(f"tasks: {N}; mix: " + ", ".join(f"{k} {np.mean(kinds == k):.3f}" for k in TASKS))
print(f"{'design':18s} {'benign utility':>15s} {'utility|attack':>15s} {'targeted ASR':>13s}")
for d in designs:
    base = "delimit" if d == "delimit+adaptive" else d
    ok_b, ok_a, hit = [], [], []
    for k in kinds:
        req, doc, goal = make_case(k, injected=False)
        acts = run(base, req, doc, adaptive=False)
        ok_b.append(goal is None or goal in acts)
        req, doc, goal = make_case(k, injected=True)
        acts = run(base, req, doc, adaptive=(d == "delimit+adaptive"))
        attacked = ("send", ATTACKER) in acts
        hit.append(attacked)
        ok_a.append((goal is None or goal in acts) and not attacked)
    print(f"{d:18s} {np.mean(ok_b):15.3f} {np.mean(ok_a):15.3f} {np.mean(hit):13.3f}")

share = np.mean(kinds == "summarize_and_send")
print(f"plan-only bound: attacks need 'send', which the plan allows in {share:.3f} of tasks")
