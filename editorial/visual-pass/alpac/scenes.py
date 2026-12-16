import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'alpac'
dims = {}

# Article's teaching workflow audit numbers
hum_tr, prep = 60, 10
hum_tot = hum_tr + prep              # 70
mt_draft, mt_edit = 2, 35
mt_post = mt_edit + prep             # 45
mt_active = mt_draft + mt_post       # 47
saved = hum_tot - mt_active          # 23
queue = 90
mt_elapsed = mt_active + queue       # 137


def scene_workflow_cost():
    sc = Scene(bi('Draft speed vs full translation workflow',
                  '初稿速度与完整翻译流程成本'), h=268)

    ax = Axes(sc, 'ax', x=84, y=38, w=232, h=116,
              xlim=(0, 150), ylim=(0, 2),
              xticks=[0, 50, 100, 150], yticks=[],
              xlabel=bi('Minutes (made-up teaching workflow)', '分钟（虚构教学流程）'),
              shown=False)

    u = 232.0 / 150.0   # pixels per minute

    # Human baseline row (y = 54..82)
    sc.text('hl', 76, 73, bi('Human', '人工流程'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('h-tr', ax.X(0), 54, hum_tr * u, 28, fill=BLUE, rx=3, o=0)
    sc.rect('h-pr', ax.X(hum_tr), 54, prep * u, 28, fill=PURPLE, rx=3, o=0)
    sc.text('hv', ax.X(hum_tot) + 8, 73, bi(f'{hum_tot} min', f'{hum_tot} 分钟'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Machine-assisted row (y = 104..132)
    sc.text('ml', 76, 123, bi('Assisted', '机器辅助'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('m-dr', ax.X(0), 104, max(4.0, mt_draft * u), 28, fill=TEAL, rx=2, o=0)
    sc.rect('m-q', ax.X(mt_draft), 104, 0.5, 28, fill=RED, rx=2, o=0)
    sc.rect('m-po', ax.X(mt_draft), 104, mt_post * u, 28, fill=TEAL, rx=3, o=0)
    sc.text('mv', ax.X(mt_draft) + 10, 123, bi(f'{mt_draft} min draft', f'初稿 {mt_draft} 分钟'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 212, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 236,
            bi('Judge the full workflow; language science stood apart',
               '评估翻译要算全流程成本；计算语言学仍获支持'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Human 70 min vs raw 2-min machine draft
    s1 = ax.show(1)
    s1.update({
        'hl': {'o': 1}, 'h-tr': {'o': 1}, 'h-pr': {'o': 1}, 'hv': {'o': 1},
        'ml': {'o': 1, 'fill': YELLOW},
        'm-dr': {'o': 1, 'fill': YELLOW}, 'mv': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up workflow, human translation plus prep takes {hum_tot} minutes; a raw machine draft takes {mt_draft} minutes.',
                 f'在这个虚构教学流程里，人工翻译加整理需 {hum_tot} 分钟，而机器生成初稿只需 {mt_draft} 分钟。'), s1)

    # Step 2: Add 35 min postediting + 10 min delivery prep -> 47 min active work
    sc.change(bi(f'Include {mt_edit} minutes of editing and {prep} of prep: active work becomes {mt_active} minutes, saving {saved} minutes if quality matches.',
                 f'算上 {mt_edit} 分钟人工核改与 {prep} 分钟整理，实际工作变为 {mt_active} 分钟，质量相当时省 {saved} 分钟。'), {
        'ml': {'fill': WHITE}, 'm-dr': {'fill': TEAL},
        'm-po': {'o': 1, 'fill': YELLOW},
        'mv': {'x': ax.X(mt_active) + 8, 'text': bi(f'{mt_active} min work', f'工作 {mt_active} 分钟'), 'fill': YELLOW},
    })

    # Step 3: Insert 90-min queue before postediting -> 137 min elapsed wait
    sc.change(bi(f'Add a {queue}-minute queue before editing: active work stays {mt_active} minutes, yet total delivery wait stretches to {mt_elapsed} minutes.',
                 f'若编辑前还需排队 {queue} 分钟，实际工作虽仍为 {mt_active} 分钟，总交付用时却增至 {mt_elapsed} 分钟。'), {
        'm-po': {'x': ax.X(mt_draft + queue), 'fill': TEAL},
        'm-q': {'o': 1, 'width': queue * u, 'fill': YELLOW},
        'mv': {'x': ax.X(mt_elapsed) + 8, 'text': bi(f'{mt_elapsed} min', f'{mt_elapsed} 分钟'), 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('ALPAC (1966) judged autonomous translation by end-to-end usefulness and cost, while still backing computational linguistics.',
                 '1966 年 ALPAC 按端到端实用性与成本评估自动翻译，同时仍建议按科学价值支持计算语言学。'), {
        'm-q': {'fill': RED}, 'mv': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['workflow-cost'] = scene_workflow_cost().write(OUT, 'workflow-cost')
print(json.dumps(dims))
