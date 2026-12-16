import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('privacy-engineering')
np_mod = ns['np']
class_sizes = ns['class_sizes']
zip_code = ns['zip_code']
birth_year = ns['birth_year']
birth_day = ns['birth_day']
sex = ns['sex']
year = ns['year']

s_full, _ = class_sizes(zip_code, birth_year, birth_day, sex)
s_yr, _ = class_sizes(zip_code, birth_year, sex)
lo_5y = 1940 + (birth_year - 1940) // 5 * 5
s_5y, _ = class_sizes(zip_code, np_mod.round(lo_5y * 365).astype(np_mod.int64), sex)
s_z4, _ = class_sizes(zip_code // 10, np_mod.round(birth_year * 365).astype(np_mod.int64), sex)

u_full = round(float(100 * np_mod.mean(s_full == 1)), 1)
u_yr = round(float(100 * np_mod.mean(s_yr == 1)), 1)
lt5_yr = round(float(100 * np_mod.mean(s_yr < 5)), 1)
k_full = int(s_full.min())
k_5y = int(s_5y.min())
k_z4 = int(s_z4.min())
err_5y = round(float(np_mod.mean(np_mod.abs(year - (lo_5y + 2.5)))), 2)
err_z4 = round(float(np_mod.mean(np_mod.abs(year - (birth_year + 0.5)))), 2)

OUT = R / 'public' / 'anim' / 'privacy-engineering'
dims = {}


def scene_deidentification_and_k_anonymity():
    sc = Scene(bi('Why deleting names does not hide people',
                  '为什么删掉姓名仍能认出人'), h=256)

    x0 = 138
    w_max = 178.0

    sc.text('hdr-u', 200, 26,
            bi('Rows alone in their group, names deleted', '删掉姓名后仍独自一组的行'),
            size=13, fill=GREY, weight=700, o=0)

    sc.text('ul-0', x0 - 8, 56, bi('ZIP + full date', '邮编+完整生日'),
            size=13, fill=WHITE, anchor='end', o=0)
    sc.rect('ub-0', x0, 41, w_max * u_full / 100, 19, fill=RED, rx=3, o=0)
    sc.text('uv-0', x0 + w_max * u_full / 100 + 8, 56, f'{u_full}% ✗',
            size=13, fill=RED, anchor='start', weight=700, o=0)

    sc.text('ul-1', x0 - 8, 86, bi('ZIP + birth year', '邮编+出生年份'),
            size=13, fill=WHITE, anchor='end', o=0)
    sc.rect('ub-1', x0, 41, w_max * u_full / 100, 19, fill=BLUE, rx=3, o=0)
    sc.text('uv-1', x0 + w_max * u_yr / 100 + 8, 86, f'{u_yr}%',
            size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.line('sep', 24, 114, 376, 114, stroke=DIM, width=1.3, dash='4 4', o=0)
    sc.text('hdr-k', 200, 136,
            bi('Smallest group size k, and age guess error', '最小组的人数 k，与猜年龄的误差'),
            size=13, fill=GREY, weight=700, o=0)

    k_scale = 5.0
    sc.text('kl-0', x0 - 8, 168, bi('5-year band', '生日改5年段'),
            size=13, fill=WHITE, anchor='end', o=0)
    sc.rect('kb-0', x0, 153, k_5y * k_scale, 19, fill=PURPLE, rx=3, o=0)
    sc.text('kv-0', x0 + k_5y * k_scale + 8, 168,
            bi(f'k={k_5y}, off {err_5y} yr', f'k={k_5y}，差 {err_5y} 年'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    sc.text('kl-1', x0 - 8, 202, bi('4-digit ZIP', '邮编改4位区'),
            size=13, fill=WHITE, anchor='end', o=0)
    sc.rect('kb-1', x0, 187, k_z4 * k_scale, 19, fill=TEAL, rx=3, o=0)
    sc.text('kv-1', x0 + k_z4 * k_scale + 8, 202,
            bi(f'k={k_z4}, off {err_z4} yr ✓', f'k={k_z4}，差 {err_z4} 年 ✓'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Step 1: Deleting names still leaves 99.0% unique on ZIP + full birth date + sex
    sc.change(bi('In this invented table, names are deleted, yet 99.0% of rows are still the only one with their ZIP code, birth date and sex.',
                 '在这个虚构的表里，姓名删掉了，但 99.0% 的行仍是唯一一行拥有那组邮编、生日和性别。'), {
        'hdr-u': {'o': 1},
        'ul-0': {'o': 1},
        'ub-0': {'o': 1, 'fill': YELLOW},
        'uv-0': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Dropping day/month cuts unique rows from 99.0% to 2.1%, though k is still 1
    sc.change(bi('Keep only the birth year, not the full date, and 2.1% of rows are alone. But 45.8% sit in groups of fewer than 5.',
                 '只留出生年份、不留完整生日，仍独自一组的行降到 2.1%。但 45.8% 的行所在小组不足 5 人。'), {
        'ub-0': {'fill': RED}, 'uv-0': {'fill': RED},
        'ul-1': {'o': 1, 'fill': YELLOW},
        'ub-1': {'o': 1, 'y': 71, 'width': max(4.0, w_max * u_yr / 100), 'fill': YELLOW},
        'uv-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Coarsening birth year to 5-year bands reaches k = 6 with 1.24 yr error
    sc.change(bi('Group birth years into 5-year bands. The smallest group now has 6 people (called k = 6), but ages are guessed 1.24 years off.',
                 '把出生年份合成 5 年一段。最小的组现在有 6 人（记作 k = 6），但猜年龄平均会差 1.24 年。'), {
        'ul-1': {'fill': WHITE}, 'ub-1': {'fill': BLUE}, 'uv-1': {'fill': BLUE},
        'sep': {'o': 1}, 'hdr-k': {'o': 1},
        'kl-0': {'o': 1, 'fill': YELLOW},
        'kb-0': {'o': 1, 'fill': YELLOW},
        'kv-0': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Coarsening ZIP to 4-digit area instead reaches k = 24 with only 0.25 yr error
    sc.change(bi('Instead blur the ZIP code to 4 digits. The smallest group has 24 people (k = 24) and ages are guessed only 0.25 years off.',
                 '改成把邮编模糊成 4 位。最小的组有 24 人（k = 24），猜年龄只差 0.25 年。'), {
        'kl-0': {'fill': WHITE}, 'kb-0': {'fill': PURPLE}, 'kv-0': {'fill': PURPLE},
        'kl-1': {'o': 1, 'fill': YELLOW},
        'kb-1': {'o': 1, 'fill': YELLOW},
        'kv-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small invented table, deleting names did not hide people. Which column you blur changes how much detail you lose.',
                 '在这个小小的虚构表里，只删姓名没有藏住人。模糊哪一列，损失的细节也不一样。'), {
        'kl-1': {'fill': WHITE},
        'kb-1': {'fill': TEAL},
        'kv-1': {'fill': TEAL},
    })

    return sc


dims['deidentification-and-k-anonymity'] = scene_deidentification_and_k_anonymity().write(
    OUT, 'deidentification-and-k-anonymity')
print(json.dumps(dims))
