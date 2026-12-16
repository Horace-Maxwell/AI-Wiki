import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('frames-scripts')
STEPS = ns['STEPS']
BINDINGS = ns['BINDINGS']
EVENTS = ns['EVENTS']
before = ns['before']
after = ns['after']
check_script = ns['check_script']

assert before['pickup']['status'] == 'conflict'
assert after['pickup']['status'] == 'observed' and after['pickup']['value'] == 'locker'
assert len(after['pickup']['candidates']) == 2

sc_ok = check_script(STEPS, BINDINGS, EVENTS, closed=True)
assert sc_ok['status'] == 'complete'
n_cands = len(before['pickup']['candidates'])
n_steps = len(STEPS)
n_ev = sc_ok['consumed']
n_skip = len(sc_ok['skipped'])
assert (n_cands, n_steps, n_ev, n_skip) == (2, 6, 5, 1)

OUT = R / 'public' / 'anim' / 'frames-scripts'


def scene_frame_provenance_and_script():
    sc = Scene(bi('Keeping default origins and script order',
                  '记录默认值的来源并核对事件脚本'), h=268)

    # Script step arrows (drawn before boxes and texts)
    sc.arrow('e-01', 130, 151, 146, 151, stroke=GREY, width=1.8, o=0)
    sc.arrow('e-12', 254, 151, 270, 151, stroke=DIM, width=1.6, dash='3 3', o=0)
    sc.arrow('e-34', 130, 187, 146, 187, stroke=GREY, width=1.8, o=0)
    sc.arrow('e-45', 254, 187, 270, 187, stroke=GREY, width=1.8, o=0)

    # 4 Frame slot cards (all rects before texts)
    sc.rect('f-dur', 22, 34, 172, 36, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('f-cas', 206, 34, 172, 36, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('f-bor', 22, 78, 172, 36, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)
    sc.rect('f-pck', 206, 78, 172, 36, fill='#2a1a22', stroke=RED, sw=1.8, rx=7, o=0)

    # 6 Script step boxes in 2 rows of 3
    sx = [22, 146, 270]
    for i in range(n_steps):
        rx = sx[i % 3]
        ry = 138 if i < 3 else 174
        is_opt = STEPS[i][2]
        sc.rect(f's-{i}', rx, ry, 108, 26,
                fill='#141c2c' if is_opt else '#172136',
                stroke=DIM if is_opt else TEAL,
                sw=1.6, dash='4 3' if is_opt else '', rx=6, o=0)

    sc.rect('bar', 20, 214, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('hdr', 200, 22, bi('Frame: CameraLoan', '框架：相机借用'),
            size=13, fill=GREY, weight=700, o=0)

    sc.text('t-dur', 108, 57, bi('duration: 2h (def)', '时长：2小时 (默认)'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-cas', 292, 57, bi('case: hard (def)', '箱包：硬壳 (默认)'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-bor', 108, 101, bi('borrower: Lin (obs)', '借用人：Lin (观察)'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-pck', 292, 101, bi('desk vs cart !', '服务台 vs 推车 !'),
            size=13, fill=RED, weight=700, o=0)

    step_lbls = (
        bi('1. reserve ✓', '1. 预约 ✓'),
        bi('2. handover ✓', '2. 交接 ✓'),
        bi('3. demo (opt)', '3. 演示 (可选)'),
        bi('4. use ✓', '4. 使用 ✓'),
        bi('5. return ✓', '5. 归还 ✓'),
        bi('6. inspect ✓', '6. 检查 ✓'),
    )
    for i in range(n_steps):
        rx = sx[i % 3] + 54
        ry = (138 if i < 3 else 174) + 18
        is_opt = STEPS[i][2]
        sc.text(f'st-{i}', rx, ry, step_lbls[i],
                size=13, fill=GREY if is_opt else TEAL, weight=700, o=0)

    sc.text('bar-txt', 200, 236,
            bi(f'Origins kept | Script: {n_ev} matched, {n_skip} optional skipped ✓',
               f'保留预期来源 ｜ 脚本：匹配 {n_ev} 步，略过 {n_skip} 个可选步 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Specific defaults resolve duration and case; borrower is observed
    sc.change(bi('In the CameraLoan frame, more specific defaults override general Loan defaults for duration and case.',
                 '在相机借用框架中，更具体的时长与箱包默认值覆盖了顶层通用借用的默认值。'), {
        'hdr': {'o': 1},
        'f-dur': {'o': 1, 'stroke': YELLOW}, 't-dur': {'o': 1, 'fill': YELLOW},
        'f-cas': {'o': 1, 'stroke': YELLOW}, 't-cas': {'o': 1, 'fill': YELLOW},
        'f-bor': {'o': 1}, 't-bor': {'o': 1},
    })

    # Step 2: Indoor (desk) vs Mobile (cart) conflict openly on pickup
    sc.change(bi(f'Parents Indoor and Mobile propose {n_cands} rival pickup spots—desk vs. cart—so the frame reports an open conflict.',
                 f'室内与移动两个父框架分别建议服务台和推车 {n_cands} 个取件点，互不覆盖，如实保留冲突。'), {
        'f-dur': {'stroke': BLUE}, 't-dur': {'fill': WHITE},
        'f-cas': {'stroke': BLUE}, 't-cas': {'fill': WHITE},
        'f-pck': {'o': 1, 'stroke': YELLOW}, 't-pck': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Observation pickup = locker overrides while keeping desk/cart provenance
    sc.change(bi('An actual observation sets pickup to locker while keeping desk and cart recorded as the defaults set aside.',
                 '补入实际观察“储物柜”后取件点随之确定，同时保留被搁置的两项默认来源。'), {
        'f-pck': {'fill': '#172136', 'stroke': YELLOW},
        't-pck': {'text': bi('pickup: locker (obs) ✓', '取件：储物柜 (观察) ✓'), 'fill': YELLOW},
    })

    # Step 4: Ordered 6-step script checks the 5-event log (skipping optional demo)
    s4 = {
        'f-pck': {'stroke': TEAL}, 't-pck': {'fill': TEAL},
        'e-01': {'o': 1, 'stroke': YELLOW}, 'e-12': {'o': 1},
        'e-34': {'o': 1, 'stroke': YELLOW}, 'e-45': {'o': 1, 'stroke': YELLOW},
    }
    for i in range(n_steps):
        is_opt = STEPS[i][2]
        s4[f's-{i}'] = {'o': 1, 'stroke': DIM if is_opt else YELLOW}
        s4[f'st-{i}'] = {'o': 1, 'fill': GREY if is_opt else YELLOW}
    sc.change(bi(f'Next, the {n_steps}-step script checks the {n_ev}-event log: optional demo can be skipped, while required use cannot.',
                 f'接着用 {n_steps} 步脚本核对 {n_ev} 条事件日志：可选的演示允许略过，必需的使用不能跳过。'), s4)

    # Step 5: Takeaway
    s5 = {
        'e-01': {'stroke': TEAL}, 'e-34': {'stroke': TEAL}, 'e-45': {'stroke': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    }
    for i in range(n_steps):
        if not STEPS[i][2]:
            s5[f's-{i}'] = {'stroke': TEAL}
            s5[f'st-{i}'] = {'fill': TEAL}
    sc.change(bi('Frames and scripts pair expectations with provenance: defaults guide missing details without posing as facts.',
                 '框架与脚本把预期及其来源绑定记录：默认值填补空白，但从不冒充已观察到的事实。'), s5)

    return sc


dims = {'frame-provenance-and-script': scene_frame_provenance_and_script().write(OUT, 'frame-provenance-and-script')}
print(json.dumps(dims))
