import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hubert')
res = ns['demo']()

labels = res['teacher']['labels']     # 12 labels: 0,0,0,0, 1,1,1,1, 2,2,2,2
mask = res['mask']                    # F,T,T,F repeated 3 times
loss_start = res['training_losses'][0]
loss_end = res['training_losses'][-1]
n_steps = len(res['training_losses']) - 1

OUT = R / 'public' / 'anim' / 'hubert'
dims = {}


def scene_masked_cluster_prediction():
    sc = Scene(bi('Predicting hidden frames from visible context',
                  'HuBERT 如何借可见上下文预测遮盖帧'), h=308)

    x0 = 76
    step = 26
    bw = 22

    # Row labels
    sc.text('rt', 14, 78, bi('Target', '教师目标'), size=13, color=TEAL, anchor='start', o=0)
    sc.text('ri', 14, 134, bi('Input', '学生输入'), size=13, color=BLUE, anchor='start', o=0)

    # 12 teacher target boxes (top row) and 12 student input boxes (bottom row)
    cols = [BLUE, PURPLE, TEAL]
    for i in range(12):
        x = x0 + i * step
        c = cols[labels[i]]
        sc.rect(f't-{i}', x, 60, bw, 26, fill='#172136', stroke=c, sw=1.5, rx=4, o=0)
        sc.text(f'tt-{i}', x + bw / 2, 78, str(labels[i]), size=13, color=c, weight=700, o=0)

        sc.rect(f'in-{i}', x, 116, bw, 26, fill='#172136', stroke=c, sw=1.5, rx=4, o=0)
        sc.text(f'it-{i}', x + bw / 2, 134, str(labels[i]), size=13, color=WHITE, weight=700, o=0)

    # Context arrows for the first masked pair (frames 1,2 using visible frames 0 and 3)
    sc.arrow('ca-l', x0 + bw / 2, 146, x0 + step + bw / 2, 146, color=YELLOW, sw=2, o=0)
    sc.arrow('ca-r', x0 + 3 * step + bw / 2, 146, x0 + 2 * step + bw / 2, 146, color=YELLOW, sw=2, o=0)
    sc.text('ca-lbl', x0 + 1.5 * step + bw / 2, 166, bi('visible neighbors only', '仅用可见邻居'), size=13, color=YELLOW, o=0)

    # Loss meter
    sc.text('ll', 18, 204, bi('Masked loss', '遮盖损失'), size=13, color=WHITE, anchor='start', o=0)
    sc.rect('lbg', 112, 190, 210, 18, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('lb', 112, 190, 200, 18, fill=RED, rx=4, o=0)
    sc.text('lv', 330, 204, f'{loss_start:.2f}', size=13, color=RED, anchor='start', weight=700, o=0)

    # Top status
    sc.text('stat', 200, 28, bi('Offline teacher: 3 unnamed clusters', '离线教师：3 个无名簇标签'),
            size=14, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 238, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 238 + 21 + 5,
            bi('Masking hides student input, never the teacher target',
               '遮盖只藏起学生输入，教师目标始终保留在位'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Offline teacher clusters all 12 frames into 0, 1, 2
    s1 = {'stat': {'o': 1}, 'rt': {'o': 1}, 'ri': {'o': 1}}
    for i in range(12):
        s1[f't-{i}'] = {'o': 1, 'stroke': YELLOW}; s1[f'tt-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'in-{i}'] = {'o': 1}; s1[f'it-{i}'] = {'o': 1}
    sc.change(bi('In this 12-frame synthetic example, an offline teacher first groups frames into three fixed cluster IDs (0, 1, 2).',
                 '在这个 12 帧合成例子里，离线教师先把完整帧聚成三个固定簇编号（0、1、2）。'), s1)

    # Step 2: Mask 6 student input frames while keeping teacher targets
    s2 = {'stat': {'text': bi('Mask 6 student frames; keep targets', '遮盖 6 个学生输入帧，保留目标'), 'fill': YELLOW}}
    for i in range(12):
        c = cols[labels[i]]
        s2[f't-{i}'] = {'stroke': c}; s2[f'tt-{i}'] = {'fill': c}
        if mask[i]:
            s2[f'in-{i}'] = {'stroke': YELLOW, 'fill': '#2b2412'}
            s2[f'it-{i}'] = {'text': '?', 'fill': YELLOW}
    sc.change(bi('Next, hide six frames on the student input path; the teacher targets stay fixed so the student must predict them.',
                 '接着遮住学生输入路径上的六帧；教师目标保持不动，逼着学生去猜被遮住的类别。'), s2)

    # Step 3: Masked positions use only visible neighbors
    s3 = {'stat': {'text': bi('Masked frames read visible context', '被遮盖位置只读取可见邻居'), 'fill': YELLOW},
          'ca-l': {'o': 1}, 'ca-r': {'o': 1}, 'ca-lbl': {'o': 1},
          'll': {'o': 1}, 'lbg': {'o': 1}, 'lb': {'o': 1, 'width': loss_start / 2.0 * 210}, 'lv': {'o': 1}}
    for i in range(12):
        if mask[i]:
            s3[f'in-{i}'] = {'stroke': GREY, 'fill': '#172136'}
            s3[f'it-{i}'] = {'fill': GREY}
    sc.change(bi(f'Each hidden slot averages only visible neighbors, starting with a masked prediction loss of {loss_start:.2f}.',
                 f'每个被遮盖的位置只平均可见邻居，初始遮盖预测损失为 {loss_start:.2f}。'), s3)

    # Step 4: 12 gradient steps cut masked loss from 1.94 to 0.75
    sc.change(bi(f'Training the small student projection for {n_steps} steps cuts masked prediction loss from {loss_start:.2f} to {loss_end:.2f}.',
                 f'训练小型学生投影 {n_steps} 步后，遮盖预测损失从 {loss_start:.2f} 降到 {loss_end:.2f}。'), {
        'ca-l': {'stroke': TEAL}, 'ca-r': {'stroke': TEAL}, 'ca-lbl': {'fill': TEAL},
        'lb': {'width': loss_end / 2.0 * 210, 'fill': YELLOW},
        'lv': {'text': f'{loss_end:.2f}', 'fill': YELLOW},
        'stat': {'text': bi(f'After {n_steps} steps: loss {loss_start:.2f} → {loss_end:.2f}',
                            f'{n_steps} 步后：损失 {loss_start:.2f} → {loss_end:.2f}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small run, masking forces the student to use context, though lower pseudo-label loss alone does not show better speech recognition.',
                 '在这个小例子里，遮盖迫使学生利用上下文预测伪标签，但伪标签损失下降本身不证明语音识别更好。'), {
        'lb': {'fill': TEAL}, 'lv': {'fill': TEAL}, 'stat': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'masked-cluster-prediction'
dims[name] = scene_masked_cluster_prediction().write(OUT, name)
print(json.dumps(dims))
