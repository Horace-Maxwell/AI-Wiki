import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'general-problem-solver'
dims = {}


def scene_subgoal_stack():
    sc = Scene(bi('How missing conditions become subgoals',
                  '把缺失条件变成一层层子目标'), h=292)

    # Top context line (initial state stated in the article)
    sc.text('hdr', 200, 24,
            bi('Start: document ready, cartridge in cupboard',
               '初始：文档已就绪，墨粉盒在柜内'),
            size=13, color=GREY, o=0)

    # Left vertical stack track, pending-depth bar, active cursor, and unwind arrow
    sc.line('trk', 34, 206, 34, 62, color=DIM, sw=2.5, o=0)
    sc.rect('pbar', 31, 200, 6, 12, fill=BLUE, rx=3, o=0)
    sc.circle('dot', 34, 206, 6.5, fill=YELLOW, o=0)
    sc.arrow('unw', 52, 62, 52, 206, color=YELLOW, sw=2.2, o=0)

    # Four goal-stack slots (bottom = original goal, top = deepest subgoal)
    ys = [188, 140, 92, 44]
    init_labels = [
        bi('Goal: printed document (needs printer ready)', '目标：打印出文档（缺：打印机就绪）'),
        bi('Subgoal: printer ready (needs cartridge)', '子目标：打印机就绪（缺：拿到墨粉盒）'),
        bi('Subgoal: have cartridge (needs cupboard open)', '子目标：拿到墨粉盒（缺：柜门打开）'),
        bi('Subgoal: cupboard open (ready to act)', '子目标：柜门打开（可直接执行）'),
    ]
    order = [4, 3, 2, 1]
    done_labels = [
        bi(f'✓ {order[0]}. Print document', f'✓ {order[0]}. 打印文档'),
        bi(f'✓ {order[1]}. Load cartridge', f'✓ {order[1]}. 安装墨粉盒'),
        bi(f'✓ {order[2]}. Fetch cartridge', f'✓ {order[2]}. 取出墨粉盒'),
        bi(f'✓ {order[3]}. Open cupboard', f'✓ {order[3]}. 打开耗材柜'),
    ]

    for idx, (y, lbl) in enumerate(zip(ys, init_labels), 1):
        sc.rect(f'b{idx}', 68, y, 310, 36, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
        sc.text(f't{idx}', 223, y + 23, lbl, size=13, color=WHITE, weight=600, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 240, 360, 36, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 263,
            bi('Reusable subgoal search; task rules still supplied',
               '搜索组织可复用，但具体任务规则仍需人为提供'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Original goal blocked by missing condition
    sc.change(bi('Made-up, simplified example: the goal is to print a ready document. Printing waits because the printer is not ready.',
                 '虚构的简化例子：目标是打印一份已备好的文档。因打印机未就绪，还不能直接打印。'), {
        'hdr': {'o': 1}, 'trk': {'o': 1}, 'pbar': {'o': 1, 'fill': YELLOW},
        'dot': {'o': 1, 'cy': 206, 'fill': YELLOW},
        'b1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Push PrinterReady onto the stack
    sc.change(bi('Means–ends analysis turns the missing condition into a subgoal stacked above: make the printer ready.',
                 '手段—目的分析把缺失条件压入上方的目标栈，设为子目标：让打印机就绪。'), {
        'b1': {'stroke': BLUE}, 't1': {'fill': WHITE},
        'pbar': {'y': 158, 'height': 54, 'fill': BLUE},
        'dot': {'cy': 158, 'fill': YELLOW},
        'b2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Push HaveCartridge onto the stack
    sc.change(bi('Loading a cartridge needs another missing condition—having the cartridge—so the stack of pending goals grows higher.',
                 '安装墨粉盒又缺一个条件——拿到墨粉盒，待完成的目标栈继续向上增长。'), {
        'b2': {'stroke': BLUE}, 't2': {'fill': WHITE},
        'pbar': {'y': 110, 'height': 102},
        'dot': {'cy': 110, 'fill': YELLOW},
        'b3': {'o': 1, 'stroke': YELLOW}, 't3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Push CupboardOpen, which can run right away
    sc.change(bi('Fetching from the cupboard needs it open. Opening the cupboard has no missing condition, reaching a first action.',
                 '从柜中取盒需先打开柜门。开门没有缺失条件，搜索触达第一个可执行动作。'), {
        'b3': {'stroke': BLUE}, 't3': {'fill': WHITE},
        'pbar': {'y': 62, 'height': 150},
        'dot': {'cy': 62, 'fill': YELLOW},
        'b4': {'o': 1, 'stroke': YELLOW}, 't4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Unwind the stack top-to-bottom into actions 1 -> 4
    sc.change(bi(f'Unwind the stack from top to bottom: open ({order[3]}), fetch ({order[2]}), load ({order[1]}), and finally print ({order[0]}).',
                 f'自顶向下逐层完成并回退：开门 ({order[3]})、取盒 ({order[2]})、装盒 ({order[1]})，最后打印 ({order[0]})。'), {
        'unw': {'o': 1, 'stroke': YELLOW},
        'dot': {'cy': 206, 'fill': YELLOW},
        'pbar': {'fill': TEAL},
        'b4': {'stroke': YELLOW}, 't4': {'text': done_labels[3], 'fill': YELLOW},
        'b3': {'stroke': YELLOW}, 't3': {'text': done_labels[2], 'fill': YELLOW},
        'b2': {'stroke': YELLOW}, 't2': {'text': done_labels[1], 'fill': YELLOW},
        'b1': {'stroke': YELLOW}, 't1': {'text': done_labels[0], 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('GPS separated goal-and-subgoal search from any one task, though someone still had to supply the task rules and limits.',
                 'GPS 把“目标—子目标”搜索组织与单一任务分开，但具体规则与边界仍需人为提供。'), {
        'unw': {'stroke': TEAL}, 'dot': {'fill': TEAL},
        'b4': {'stroke': TEAL}, 't4': {'fill': TEAL},
        'b3': {'stroke': TEAL}, 't3': {'fill': TEAL},
        'b2': {'stroke': TEAL}, 't2': {'fill': TEAL},
        'b1': {'stroke': TEAL}, 't1': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['subgoal-stack'] = scene_subgoal_stack().write(OUT, 'subgoal-stack')
print(json.dumps(dims))
