import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('instruction-tuning')
demo = ns['demo']()
acc_no = demo['no_instruction_accuracy']
acc_tr = demo['train_accuracy']
acc_tpl = demo['new_template_accuracy']
acc_syn = demo['unknown_word_accuracy']
n_rows = demo['training_rows']
final_loss = demo['trace'][-1]['loss']

OUT = R / 'public' / 'anim' / 'instruction-tuning'
dims = {}


def scene_instruction_splits_conflict():
    sc = Scene(bi('Why the instruction resolves a clash',
                  '指令如何化解同一输入的矛盾'), h=306)

    # Center box (no instruction) that splits into left ("first bit") and right ("second bit")
    sc.rect('box-l', 110, 26, 180, 152, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
    sc.rect('box-r', 206, 26, 174, 152, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)

    sc.text('hdr-l', 200, 48, bi('No instruction', '没有指令'), size=13, color=GREY, weight=700, o=0)
    sc.text('hdr-r', 293, 48, bi('Second bit', '报告第二位'), size=13, color=TEAL, weight=700, o=0)

    # Four rows inside center/left box: (0,0), (0,1), (1,0), (1,1)
    ys = [76, 106, 136, 166]
    pairs = ['0, 0', '0, 1', '1, 0', '1, 1']
    # Left / center labels
    for i, (p, y) in enumerate(zip(pairs, ys)):
        sc.text(f'in-l{i}', 158, y, p, size=13, color=BLUE, weight=700, o=0)
        sc.text(f'out-l{i}', 238, y, '0' if i == 0 else ('1' if i == 3 else '0 / 1'),
                size=13, color=TEAL if i in (0, 3) else RED, weight=700, o=0)

    # Right box labels (appear on split)
    r_ans = ['0', '1', '0', '1']
    for i, (p, y, ans) in enumerate(zip(pairs, ys, r_ans)):
        sc.text(f'in-r{i}', 250, y, p, size=13, color=BLUE, weight=700, o=0)
        sc.text(f'out-r{i}', 334, y, f'→ {ans}', size=13, color=TEAL, weight=700, o=0)

    # Accuracy meter bar below
    sc.text('acc-lbl', 24, 212, bi('Accuracy', '准确率'), size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.rect('acc-bg', 110, 198, 220, 18, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('acc-bar', 110, 198, 220 * acc_no, 18, fill=RED, rx=4, o=0)
    sc.text('acc-val', 340, 212, f'{acc_no:.2f}', size=13, color=RED, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('Instructions separate tasks, but not unseen words',
               '指令能分开已知任务，却解不了陌生词'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Without instruction, (0,1) and (1,0) have conflicting targets
    s1 = {
        'box-l': {'o': 1, 'stroke': YELLOW}, 'hdr-l': {'o': 1, 'fill': YELLOW},
    }
    for i in range(4):
        s1[f'in-l{i}'] = {'o': 1}
        s1[f'out-l{i}'] = {'o': 1, 'fill': YELLOW if i in (1, 2) else TEAL}
    sc.change(bi(f'In this small {n_rows}-row experiment, ignoring the instruction makes the mixed bit pairs demand both 0 and 1.',
                 f'在这个 {n_rows} 条记录的小实验里，忽略指令会让异号位对同时要求 0 和 1。'), s1)

    # Step 2: Input-only accuracy hits 0.75 ceiling
    s2 = {
        'box-l': {'stroke': DIM}, 'hdr-l': {'fill': GREY},
        'out-l1': {'fill': RED}, 'out-l2': {'fill': RED},
        'acc-lbl': {'o': 1}, 'acc-bg': {'o': 1},
        'acc-bar': {'o': 1, 'fill': YELLOW}, 'acc-val': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Because two of the {n_rows} rows contradict each other, any input-only rule tops out at {acc_no:.2f} accuracy.',
                 f'因为 {n_rows} 条记录中有两条互相矛盾，只看输入的规则最高只能达到 {acc_no:.2f} 准确率。'), s2)

    # Step 3: Split by instruction into "first bit" and "second bit"
    s3 = {
        'box-l': {'x': 20, 'width': 174, 'stroke': YELLOW},
        'hdr-l': {'x': 107, 'text': bi('First bit', '报告第一位'), 'fill': YELLOW},
        'box-r': {'o': 1, 'stroke': YELLOW}, 'hdr-r': {'o': 1, 'fill': YELLOW},
        'acc-bar': {'fill': RED}, 'acc-val': {'fill': RED},
    }
    l_ans = ['0', '0', '1', '1']
    for i in range(4):
        s3[f'in-l{i}'] = {'x': 64}
        s3[f'out-l{i}'] = {'x': 148, 'text': f'→ {l_ans[i]}', 'fill': YELLOW if i in (1, 2) else TEAL}
        s3[f'in-r{i}'] = {'o': 1}
        s3[f'out-r{i}'] = {'o': 1, 'fill': YELLOW if i in (1, 2) else TEAL}
    sc.change(bi('Adding the instruction splits the two jobs apart, so every pair now has one consistent answer.',
                 '加入指令后两个任务分开，每个位对在各自指令下都有唯一正确答案。'), s3)

    # Step 4: Conditioned classifier reaches 1.00 accuracy
    s4 = {
        'box-l': {'stroke': TEAL}, 'hdr-l': {'fill': TEAL},
        'box-r': {'stroke': TEAL}, 'hdr-r': {'fill': TEAL},
        'out-l1': {'fill': TEAL}, 'out-l2': {'fill': TEAL},
        'out-r1': {'fill': TEAL}, 'out-r2': {'fill': TEAL},
        'acc-bar': {'width': 220 * acc_tr, 'fill': YELLOW},
        'acc-val': {'text': f'{acc_tr:.2f}', 'fill': YELLOW},
    }
    sc.change(bi(f'Training with the instruction reaches {acc_tr:.2f} accuracy (loss {final_loss:.2f}), and new templates with the same keywords also score {acc_tpl:.2f}.',
                 f'带指令训练准确率升至 {acc_tr:.2f}（损失约 {final_loss:.2f}），保留相同关键词的新模板也是 {acc_tpl:.2f}。'), s4)

    # Step 5: Takeaway (note unseen synonyms fall back to 0.75)
    s5 = {
        'acc-bar': {'fill': TEAL}, 'acc-val': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    sc.change(bi(f'In this small example, instructions resolve conflicting inputs, though unseen synonyms or new tasks still drop to {acc_syn:.2f}.',
                 f'在这个小例子里，指令能消除输入冲突，但遇到陌生同义词或新任务时仍会跌回 {acc_syn:.2f}。'), s5)

    return sc


for name, fn in [('instruction-splits-conflict', scene_instruction_splits_conflict)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
