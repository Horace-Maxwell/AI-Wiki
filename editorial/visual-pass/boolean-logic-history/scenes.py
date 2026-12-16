import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'boolean-logic-history'
dims = {}


def op_add(a, b):
    return a + b


def op_or(a, b):
    return a + b - a * b


def op_xor(a, b):
    return a + b - 2 * a * b


# Concrete cases from the article's indicator table:
# non-overlapping book (a=1, b=0) vs overlapping book (a=1, b=1)
A0, B0 = 1, 0
A1, B1 = 1, 1

ADD_0, OR_0, XOR_0 = op_add(A0, B0), op_or(A0, B0), op_xor(A0, B0)   # 1, 1, 1
ADD_1, OR_1, XOR_1 = op_add(A1, B1), op_or(A1, B1), op_xor(A1, B1)   # 2, 1, 0


def scene_overlap_three_meanings():
    sc = Scene(bi('One plus sign can hide three different rules',
                  '同一个加号，可能藏着三种运算'), h=278)

    y_base = 170
    unit = 52

    def bar_y(val):
        return y_base - val * unit if val > 0 else y_base - 2

    def bar_h(val):
        return val * unit if val > 0 else 2

    # All rects created first
    sc.rect('r-a', 18, 58, 104, 112, fill='#15223a', fill_opacity=0.75, stroke=BLUE, sw=1.5, rx=8, o=0)
    sc.rect('r-b', 78, 58, 104, 112, fill='#172840', fill_opacity=0.55, stroke=TEAL, sw=1.5, rx=8, o=0)
    sc.rect('r-ab', 78, 58, 44, 112, fill='#2a3b5c', fill_opacity=0.7, stroke=YELLOW, sw=1.8, rx=4, o=0)

    sc.rect('bar-add', 218, bar_y(ADD_0), 36, bar_h(ADD_0), fill=BLUE, rx=4, o=0)
    sc.rect('bar-or', 276, bar_y(OR_0), 36, bar_h(OR_0), fill=BLUE, rx=4, o=0)
    sc.rect('bar-xor', 334, bar_y(XOR_0), 36, bar_h(XOR_0), fill=BLUE, rx=4, o=0)

    sc.rect('bar', 16, 220, 368, 40, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)

    # Guide lines on right chart
    sc.line('g-2', 206, y_base - 2 * unit, 380, y_base - 2 * unit, color=DIM, sw=1.1, dash='3 3', o=0)
    sc.line('g-1', 206, y_base - 1 * unit, 380, y_base - 1 * unit, color=DIM, sw=1.1, dash='3 3', o=0)
    sc.line('ln-base', 204, y_base, 382, y_base, color=GREY, sw=1.6, o=0)

    # Book dot starts in Math-only (a=1, b=0), slides into overlap (a=1, b=1)
    sc.circle('book', 48, 114, 6, fill=YELLOW, o=0)

    # Labels
    sc.text('t-a', 48, 46, bi('Math (a)', '数学书 a'), size=13, color=BLUE, weight=700, o=0)
    sc.text('t-b', 142, 46, bi('Available (b)', '可借的书 b'), size=13, color=TEAL, weight=700, o=0)
    sc.text('t-state', 100, 196,
            bi(f'a={A0}, b={B0}', f'a={A0}, b={B0}'),
            size=13, color=BLUE, weight=700, o=0)

    sc.text('yt-0', 198, y_base + 4, '0', size=13, color=GREY, anchor='end', o=0)
    sc.text('yt-1', 198, y_base - unit + 4, '1', size=13, color=GREY, anchor='end', o=0)
    sc.text('yt-2', 198, y_base - 2 * unit + 4, '2', size=13, color=GREY, anchor='end', o=0)

    sc.text('v-add', 236, bar_y(ADD_0) - 9, f'{ADD_0}', size=13, color=BLUE, weight=700, o=0)
    sc.text('v-or', 294, bar_y(OR_0) - 9, f'{OR_0}', size=13, color=BLUE, weight=700, o=0)
    sc.text('v-xor', 352, bar_y(XOR_0) - 9, f'{XOR_0}', size=13, color=BLUE, weight=700, o=0)

    sc.text('xl-add', 236, 196, 'a+b', size=13, color=GREY, weight=700, o=0)
    sc.text('xl-or', 294, 196, bi('OR', '包含或'), size=13, color=GREY, weight=700, o=0)
    sc.text('xl-xor', 352, 196, bi('XOR', '异或'), size=13, color=GREY, weight=700, o=0)

    sc.text('bt', 200, 220 + 20 + 5,
            bi('Ask what + and 0/1 stand for before calculating',
               '动手算之前，先问清 +、0 和 1 代表什么约定'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Non-overlapping case a=1, b=0 — all three operations agree at 1
    sc.change(bi(f'Take a math book you cannot borrow (a = {A0}, b = {B0}). Ordinary sum a + b, OR (either or both), and XOR (only one) all give {OR_0}.',
                 f'拿一本不可借的数学书（a = {A0}, b = {B0}）。普通加法 a + b、包含或（至少其一）与异或（仅居其一）结果都是 {OR_0}。'), {
        'r-a': {'o': 1}, 'r-b': {'o': 1}, 't-a': {'o': 1}, 't-b': {'o': 1},
        'book': {'o': 1, 'fill': YELLOW},
        't-state': {'o': 1, 'fill': YELLOW},
        'g-1': {'o': 1}, 'g-2': {'o': 1}, 'ln-base': {'o': 1},
        'yt-0': {'o': 1}, 'yt-1': {'o': 1}, 'yt-2': {'o': 1},
        'bar-add': {'o': 1}, 'bar-or': {'o': 1}, 'bar-xor': {'o': 1},
        'v-add': {'o': 1}, 'v-or': {'o': 1}, 'v-xor': {'o': 1},
        'xl-add': {'o': 1}, 'xl-or': {'o': 1}, 'xl-xor': {'o': 1},
    })

    # Step 2: Slide book into overlap (a=1, b=1) — Boole's 1854 non-overlapping rule breaks
    sc.change(bi(f'Now slide the book into both groups (a = {A1}, b = {B1}). Boole’s 1854 addition required groups with no overlap, so you cannot just add them.',
                 f'把书移进两类的重叠区（a = {A1}, b = {B1}）。布尔 1854 年的类加法要求两类互不重叠，因此不能直接相加。'), {
        'book': {'cx': 100, 'fill': YELLOW},
        'r-ab': {'o': 1, 'stroke': YELLOW},
        't-state': {'fill': YELLOW,
                    'text': bi(f'a={A1}, b={B1} (both)', f'a={A1}, b={B1}（重叠）')},
    })

    # Step 3: Ordinary addition grows to 2 (double-counting overlap)
    sc.change(bi(f'Ordinary addition a + b counts the overlapping book twice, jumping up to {ADD_1}.',
                 f'如果不扣除重叠部分，普通加法 a + b 会把同一本书数两遍，结果跳到 {ADD_1}。'), {
        'book': {'fill': WHITE}, 'r-ab': {'stroke': GREY}, 't-state': {'fill': WHITE},
        'bar-add': {'y': bar_y(ADD_1), 'height': bar_h(ADD_1), 'fill': YELLOW},
        'v-add': {'y': bar_y(ADD_1) - 9, 'text': f'{ADD_1}', 'fill': YELLOW},
        'xl-add': {'fill': YELLOW},
    })

    # Step 4: Inclusive OR (1) vs XOR (0) separate cleanly
    sc.change(bi(f'OR ("at least one") subtracts the overlap once and stays at {OR_1}, while XOR ("one, not both") drops to {XOR_1}.',
                 f'包含或（“至少其一”）扣掉一次重叠后保持为 {OR_1}；异或（“二选一，不含同时”）则降为 {XOR_1}。'), {
        'bar-add': {'fill': RED}, 'v-add': {'fill': RED}, 'xl-add': {'fill': RED},
        'bar-or': {'fill': YELLOW}, 'v-or': {'fill': YELLOW}, 'xl-or': {'fill': YELLOW},
        'bar-xor': {'y': bar_y(XOR_1), 'height': bar_h(XOR_1), 'fill': YELLOW},
        'v-xor': {'y': y_base - 12, 'text': f'{XOR_1}', 'fill': YELLOW},
        'xl-xor': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Across history, + and 0/1 have stood for different rules or even opposite switch states—always check what the symbols mean first.',
                 '历史上同样的 +、0 和 1 可能代表不同运算，甚至代表相反的开关状态——动笔算之前先确认记号含义。'), {
        'bar-or': {'fill': TEAL}, 'v-or': {'fill': TEAL}, 'xl-or': {'fill': TEAL},
        'bar-xor': {'fill': PURPLE}, 'v-xor': {'fill': PURPLE}, 'xl-xor': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['overlap-three-meanings'] = scene_overlap_three_meanings().write(OUT, 'overlap-three-meanings')
print(json.dumps(dims))
