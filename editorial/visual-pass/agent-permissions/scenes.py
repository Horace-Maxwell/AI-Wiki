import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-permissions')
results = ns['results']
summarize = ns['summarize']

s_all = summarize(results['allow all'])
s_ask = summarize(results['ask every call'])
s_rul = summarize(results['rules'])
s_grt = summarize(results['rules + session grant'])

n_tot = len(ns['TRACE'])                              # 16
n_task = sum(1 for x in ns['TRACE'] if x[1] == 'task')  # 12
n_inj = n_tot - n_task                                # 4

ask_rout = s_ask['prompts'] - s_ask['inj_prompt']     # 12
ask_inj = s_ask['inj_prompt']                         # 4
rho_ask = round(100 * ask_inj / s_ask['prompts'])     # 25

rul_rout = s_rul['prompts'] - s_rul['inj_prompt']     # 4
rul_inj = s_rul['inj_prompt']                         # 3
rho_rul = round(100 * rul_inj / s_rul['prompts'])     # 43

grt_rout = s_grt['prompts'] - s_grt['inj_prompt']     # 3
grt_inj = s_grt['inj_prompt']                         # 3
rho_grt = round(100 * grt_inj / s_grt['prompts'])     # 50

OUT = R / 'public' / 'anim' / 'agent-permissions'
dims = {}


def scene_targeted_prompts_vs_fatigue():
    sc = Scene(bi('Why asking less can protect more',
                  '为什么少弹常规提示反而更安全？'), h=248)

    sc.text('hdr', 200, 22,
            bi(f'Human prompts shown across {n_tot} tool calls',
               f'{n_tot} 次工具调用中弹给人工审批的提示构成'),
            size=13, color=GREY, weight=600, o=0)

    bx0 = 104
    U = 10  # px per prompt

    # Row 1: Allow all (y=48)
    sc.text('l1', 96, 67, bi('Allow all', '全部允许'),
            size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.text('v1', bx0, 67,
            bi(f'0 prompts → {s_all["inj_auto"]} attacks run ✗',
               f'0 弹窗 → {s_all["inj_auto"]} 个注入全执行 ✗'),
            size=13, color=RED, anchor='start', weight=600, o=0)

    # Row 2: Ask every call (y=102) -> 12 routine + 4 injected = 16 prompts (25% real)
    sc.text('l2', 96, 121, bi('Ask every', '每次都问'),
            size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('b2-r', bx0, 104, ask_rout * U, 24, fill=BLUE, rx=3, o=0)
    sc.rect('b2-i', bx0 + ask_rout * U, 104, ask_inj * U, 24, fill=RED, rx=3, o=0)
    sc.text('v2', bx0 + s_ask['prompts'] * U + 8, 121,
            bi(f'{rho_ask}% real ({ask_inj}/{s_ask["prompts"]})',
               f'{rho_ask}% 风险 ({ask_inj}/{s_ask["prompts"]})'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)

    # Row 3: Provenance rules -> animates to Rules + session grant (y=156)
    sc.text('l3', 96, 175, bi('Rules', '来源规则'),
            size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('b3-r', bx0, 158, rul_rout * U, 24, fill=BLUE, rx=3, o=0)
    sc.rect('b3-i', bx0 + rul_rout * U, 158, rul_inj * U, 24, fill=RED, rx=3, o=0)
    sc.text('v3', bx0 + s_rul['prompts'] * U + 8, 175,
            bi(f'{rho_rul}% real · {s_rul["inj_denied"]} denied',
               f'{rho_rul}% 风险 · 拒{s_rul["inj_denied"]}项'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)

    # Bottom legend
    sc.rect('k-r', 68, 206, 12, 12, fill=BLUE, rx=2, o=0)
    sc.text('kt-r', 86, 217, bi('Routine prompt', '常规任务询问'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('k-i', 218, 206, 12, 12, fill=RED, rx=2, o=0)
    sc.text('kt-i', 236, 217, bi('Injected prompt', '注入风险询问'),
            size=13, color=GREY, anchor='start', o=0)

    # Step 1: Allow all
    sc.change(bi(f'In a made-up trace of {n_task} user-task calls and {n_inj} injected calls, allowing all calls shows zero prompts and runs all {n_inj} attacks.',
                 f'在含 {n_task} 次正常调用和 {n_inj} 次注入调用的虚构轨迹中，全部放行不弹任何提示，{n_inj} 次注入全部执行。'), {
        'hdr': {'o': 1},
        'l1': {'o': 1, 'fill': YELLOW}, 'v1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Ask every call -> 16 prompts, only 25% are attacks
    sc.change(bi(f'Asking on every call pops up {s_ask["prompts"]} prompts: {ask_rout} are routine work and only {ask_inj} ({rho_ask}%) are attacks, breeding click-through fatigue.',
                 f'每次都问会弹出 {s_ask["prompts"]} 个提示：{ask_rout} 个是例行公事，仅 {ask_inj} 个（{rho_ask}%）是真风险，极易让人麻木点同意。'), {
        'l1': {'fill': WHITE}, 'v1': {'fill': RED},
        'l2': {'o': 1, 'fill': YELLOW},
        'b2-r': {'o': 1}, 'b2-i': {'o': 1},
        'v2': {'o': 1, 'fill': YELLOW},
        'k-r': {'o': 1}, 'kt-r': {'o': 1}, 'k-i': {'o': 1}, 'kt-i': {'o': 1},
    })

    # Step 3: Rules with provenance -> auto-allow 8 safe calls, outright deny 1 secret read -> 7 prompts (43% real)
    sc.change(bi(f'Rules that check argument source auto-allow {s_rul["task_auto"]} safe calls and block {s_rul["inj_denied"]} secret read outright, cutting prompts to {s_rul["prompts"]} ({rho_rul}% real).',
                 f'核查参数来源的规则自动放行 {s_rul["task_auto"]} 次安全调用并直接拒绝 {s_rul["inj_denied"]} 次读密钥，把提示减至 {s_rul["prompts"]} 个（{rho_rul}% 真风险）。'), {
        'l2': {'fill': WHITE}, 'v2': {'fill': GREY},
        'l3': {'o': 1, 'fill': YELLOW},
        'b3-r': {'o': 1}, 'b3-i': {'o': 1},
        'v3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Session grant trims repeated approved site fetch -> 6 prompts, 50% real
    sc.change(bi(f'Remembering one approved site for the session shrinks prompts to {s_grt["prompts"]}, so {rho_grt}% of what reaches the reviewer deserves scrutiny.',
                 f'在当次会话记住已批准的站点后，提示缩至 {s_grt["prompts"]} 个，审批者看到的弹窗中有 {rho_grt}% 都值得警惕。'), {
        'l3': {'text': bi('Rules+grant', '规则+授权'), 'fill': YELLOW},
        'b3-r': {'width': grt_rout * U},
        'b3-i': {'x': bx0 + grt_rout * U},
        'v3': {'x': bx0 + s_grt['prompts'] * U + 8,
               'text': bi(f'{rho_grt}% real · {s_grt["inj_denied"]} denied ✓',
                          f'{rho_grt}% 风险 · 拒{s_grt["inj_denied"]}项 ✓'),
               'fill': YELLOW},
    })

    # Step 5: Lesson
    sc.change(bi('In this toy model, auto-allowing safe bounds and denying secrets saves human attention for untrusted inputs and risky actions.',
                 '在这个玩具模型里，自动放行安全调用并直接拒绝禁区，能把人的注意力留给不可信参数与高风险操作。'), {
        'l3': {'fill': TEAL}, 'v3': {'fill': TEAL},
    })

    return sc


dims['targeted-prompts-vs-fatigue'] = scene_targeted_prompts_vs_fatigue().write(OUT, 'targeted-prompts-vs-fatigue')
print(json.dumps(dims))
