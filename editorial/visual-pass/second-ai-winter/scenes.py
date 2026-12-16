import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'second-ai-winter'
dims = {}

# Article's first-year vs second-year business-case arithmetic
benefit = 120
c_integ, c_oper, c_maint = 60, 50, 30
cost_no_maint = c_integ + c_oper        # 110
net_no_maint = benefit - cost_no_maint  # 10
cost_y1 = cost_no_maint + c_maint       # 140
net_y1 = benefit - cost_y1              # -20
cost_y2 = c_oper + c_maint              # 80
net_y2 = benefit - cost_y2              # 40


def scene_capability_vs_sustainability():
    sc = Scene(bi('When working AI still strains its cost budget',
                  '系统有效运行，为何经营账本仍会吃紧'), h=266)

    x0, u = 96, 1.45   # 140 units -> 203 px (x = 96..299)
    x_ben = x0 + benefit * u   # 270

    sc.line('ben-ln', x_ben, 24, x_ben, 148, color=TEAL, sw=1.6, dash='3 3', o=0)

    # Row 1: Annual benefit (120)
    sc.text('bl', 88, 49, bi('Benefit', '年度收益'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('bb', x0, 30, benefit * u, 26, fill=TEAL, rx=4, o=0)
    sc.text('bv', 306, 49, f'{benefit}', size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 2: Year 1 cost (60 integration + 50 operation + 30 maintenance = 140 -> net -20)
    sc.text('y1-l', 88, 91, bi('Year 1 cost', '首年成本'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('y1-int', x0, 72, c_integ * u, 26, fill=BLUE, rx=3, o=0)
    sc.rect('y1-op', x0 + c_integ * u, 72, c_oper * u, 26, fill=PURPLE, rx=3, o=0)
    sc.rect('y1-mn', x0 + cost_no_maint * u, 72, 0.5, 26, fill=RED, rx=3, o=0)
    sc.text('y1-v', 306, 91, f'{cost_no_maint} (+{net_no_maint})',
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Row 3: Year 2 recurring cost (50 operation + 30 maintenance = 80 -> net +40)
    sc.text('y2-l', 88, 133, bi('Year 2 cost', '次年成本'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('y2-op', x0, 114, c_oper * u, 26, fill=PURPLE, rx=3, o=0)
    sc.rect('y2-mn', x0 + c_oper * u, 114, c_maint * u, 26, fill=BLUE, rx=3, o=0)
    sc.text('y2-v', 306, 133, f'{cost_y2} (+{net_y2})',
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 4: Historical ledger note
    sc.rect('ldg-b', 22, 162, 356, 34, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('ldg-t', 200, 184,
            bi('Track apps, rules, vendors & budgets separately',
               '分别追踪应用、技术、专门厂商与项目预算'),
            size=13, color=BLUE, weight=600, o=0)

    # Row 5: Takeaway bar
    sc.rect('bar', 20, 210, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 234,
            bi('Working tech can still strain a business model',
               '技术有效仍可能面临经营压力，不等于全部 AI 消亡'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 120 benefit baseline
    sc.change(bi(f'In this invented business case, a working AI system delivers {benefit} units of annual benefit.',
                 f'在这个虚构业务例子中，一套正常运行的系统每年带来 {benefit} 单位收益。'), {
        'bl': {'o': 1}, 'bb': {'o': 1, 'fill': YELLOW},
        'bv': {'o': 1, 'fill': YELLOW}, 'ben-ln': {'o': 1, 'stroke': YELLOW},
    })

    # Step 2: Integration (60) + operation (50) = 110 (+10 without maintenance)
    sc.change(bi(f'Count only integration ({c_integ}) and operation ({c_oper}): first-year cost is {cost_no_maint}, making net benefit look positive at +{net_no_maint}.',
                 f'若只算初始集成 ({c_integ}) 与日常运行 ({c_oper})，首年成本为 {cost_no_maint}，净收益看似为正 (+{net_no_maint})。'), {
        'bb': {'fill': TEAL}, 'bv': {'fill': TEAL}, 'ben-ln': {'stroke': TEAL},
        'y1-l': {'o': 1, 'fill': YELLOW},
        'y1-int': {'o': 1, 'fill': YELLOW}, 'y1-op': {'o': 1, 'fill': YELLOW},
        'y1-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Add knowledge maintenance (30) -> 140 (-20 net)
    sc.change(bi(f'Include knowledge maintenance ({c_maint}): total cost reaches {cost_y1}, flipping first-year net to {net_y1} even though the system works.',
                 f'把知识维护 ({c_maint}) 算进来，首年总成本升至 {cost_y1}，净收益翻转为 {net_y1}，即便系统运行正常。'), {
        'y1-l': {'fill': WHITE}, 'y1-int': {'fill': BLUE}, 'y1-op': {'fill': PURPLE},
        'y1-mn': {'o': 1, 'width': c_maint * u, 'fill': YELLOW},
        'y1-v': {'text': f'{cost_y1} ({net_y1})', 'fill': YELLOW},
    })

    # Step 4: Year 2 recurring cost (80 -> +40) + ledger distinction
    sc.change(bi(f'If integration is one-time, recurring cost ({cost_y2}) leaves +{net_y2} in year two—showing why cost horizons separate tech from vendor survival.',
                 f'若集成只发生一次，次年经常成本 ({cost_y2}) 可留下 +{net_y2} 净收益——可见核算口径决定经营判断。'), {
        'y1-mn': {'fill': RED}, 'y1-v': {'fill': RED},
        'y2-l': {'o': 1, 'fill': YELLOW}, 'y2-op': {'o': 1}, 'y2-mn': {'o': 1},
        'y2-v': {'o': 1, 'fill': YELLOW},
        'ldg-b': {'o': 1, 'stroke': YELLOW}, 'ldg-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('The "second AI winter" tracks rising maintenance costs, vendor troubles, and platform shifts—not the disappearance of AI software.',
                 '“第二次 AI 寒冬”反映维护成本、专门厂商困境与平台迁移，并非所有智能软件就此消失。'), {
        'y2-l': {'fill': WHITE}, 'y2-v': {'fill': TEAL},
        'ldg-b': {'stroke': BLUE}, 'ldg-t': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['capability-vs-sustainability'] = scene_capability_vs_sustainability().write(OUT, 'capability-vs-sustainability')
print(json.dumps(dims))
