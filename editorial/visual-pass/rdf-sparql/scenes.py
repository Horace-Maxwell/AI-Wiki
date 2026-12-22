import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('rdf-sparql')
iri = ns['iri']
literal = ns['literal']
graph = ns['graph']
match = ns['match']
project = ns['project']

a, b, lab = map(iri, ["urn:person:a", "urn:person:b", "urn:lab:x"])
name, works, city = map(iri, ["urn:name", "urn:worksAt", "urn:city"])
g = graph([(a, name, literal("Lin")), (b, name, literal("Lin")),
           (a, works, lab), (b, works, lab), (lab, city, literal("Harbor")),
           (a, name, literal("Lin"))])

r0 = match(g, [])
r1 = match(g, [("?p", name, "?name")])
r2 = match(g, [("?p", name, "?name"), ("?p", works, "?lab"), ("?lab", city, "?city")])
p_bag = project(r2, ["?name", "?city"], distinct=False)
p_dis = project(r2, ["?name", "?city"], distinct=True)

OUT = R / 'public' / 'anim' / 'rdf-sparql'
dims = {}


def scene_join_project_distinct():
    sc = Scene(bi('Why one answer can show up twice',
                  '同一个答案为什么会出现两次'), h=298)

    # Top stage banner
    sc.text('stage', 200, 24, '', size=14, color=YELLOW, weight=700, o=0)

    # Table header & 2 data rows (4 columns: ?p, ?name, ?lab, ?city)
    # Columns shrink/slide when ?p and ?lab are dropped!
    cols_x = [36, 126, 214, 302]
    col_w = 82
    hy, r1y, r2y = 48, 86, 134
    rh = 36

    hdrs = [bi('person', '人'), bi('name', '姓名'), bi('lab', '实验室'), bi('city', '城市')]
    row1 = [bi('person a', '人 a'), bi('Lin', '名 Lin'), bi('lab x', '实验室 x'), bi('Harbor', 'Harbor 市')]
    row2 = [bi('person b', '人 b'), bi('Lin', '名 Lin'), bi('lab x', '实验室 x'), bi('Harbor', 'Harbor 市')]

    for c in range(4):
        sc.rect(f'h-{c}', cols_x[c], hy, col_w, 28, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
        sc.text(f'ht-{c}', cols_x[c] + col_w / 2, hy + 19, hdrs[c], size=13, color=GREY, weight=700, o=0)

        sc.rect(f'a-{c}', cols_x[c], r1y, col_w, rh, fill='#162844', stroke=BLUE, sw=1.3, rx=5, o=0)
        sc.text(f'at-{c}', cols_x[c] + col_w / 2, r1y + 23, row1[c], size=13, color=WHITE, weight=700, o=0)

        sc.rect(f'b-{c}', cols_x[c], r2y, col_w, rh, fill='#162844', stroke=BLUE, sw=1.3, rx=5, o=0)
        sc.text(f'bt-{c}', cols_x[c] + col_w / 2, r2y + 23, row2[c], size=13, color=WHITE, weight=700, o=0)

    # Row count pill below table
    sc.rect('cnt-box', 120, 188, 160, 32, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('cnt-txt', 200, 209, bi(f'rows = {len(r0)}', f'结果行数 = {len(r0)}'),
            size=14, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 244 + 19 + 5,
            bi('Hide the person and rows repeat',
               '去掉“人”这一列，两行就一模一样'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Match (?p, name, ?name) -> 2 rows with distinct ?p
    s1 = {
        'stage': {'o': 1, 'text': bi('1. Find who has a name', '1. 找出有姓名的人'), 'fill': YELLOW},
        'cnt-box': {'o': 1}, 'cnt-txt': {'o': 1, 'text': bi(f'rows = {len(r1)}', f'结果行数 = {len(r1)}'), 'fill': YELLOW},
    }
    for c in (0, 1):
        s1[f'h-{c}'] = {'o': 1}
        s1[f'ht-{c}'] = {'o': 1}
        s1[f'a-{c}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'at-{c}'] = {'o': 1, 'fill': YELLOW}
        s1[f'b-{c}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'bt-{c}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Made-up example: a graph of 5 facts. Ask who has a name: two different people, a and b, are both called Lin.',
                 '虚构例子：一张由 5 条事实组成的图。查谁有姓名：a 和 b 是两个人，都叫 Lin。'), s1)

    # Step 2: Join (?p, worksAt, ?lab) and (?lab, city, ?city) -> columns 2 & 3 fill in
    s2 = {
        'stage': {'text': bi('2. Add workplace and city', '2. 补上工作地点和城市'), 'fill': YELLOW},
        'cnt-txt': {'text': bi(f'rows = {len(r2)}', f'结果行数 = {len(r2)}'), 'fill': YELLOW},
    }
    for c in (0, 1):
        s2[f'a-{c}'] = {'stroke': BLUE}
        s2[f'at-{c}'] = {'fill': WHITE}
        s2[f'b-{c}'] = {'stroke': BLUE}
        s2[f'bt-{c}'] = {'fill': WHITE}
    for c in (2, 3):
        s2[f'h-{c}'] = {'o': 1}
        s2[f'ht-{c}'] = {'o': 1}
        s2[f'a-{c}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'at-{c}'] = {'o': 1, 'fill': YELLOW}
        s2[f'b-{c}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'bt-{c}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Look up where each works and that lab\'s city. Both rows gain lab x and Harbor, but the people still differ.',
                 '再查各自在哪工作、实验室在哪座城市。两行都补上实验室 x 和 Harbor，但人仍不同。'), s2)

    # Step 3: SELECT ?name ?city -> fade out ?p and ?lab, slide ?name and ?city together!
    s3 = {
        'stage': {'text': bi('3. Keep name and city only', '3. 只保留姓名和城市'), 'fill': YELLOW},
        'cnt-txt': {'text': bi(f'rows = {len(p_bag)}', f'结果行数 = {len(p_bag)}'), 'fill': YELLOW},
    }
    for c in (0, 2):
        s3[f'h-{c}'] = {'o': 0}
        s3[f'ht-{c}'] = {'o': 0}
        s3[f'a-{c}'] = {'o': 0}
        s3[f'at-{c}'] = {'o': 0}
        s3[f'b-{c}'] = {'o': 0}
        s3[f'bt-{c}'] = {'o': 0}
    for c, nx in ((1, 108), (3, 210)):
        s3[f'h-{c}'] = {'x': nx}
        s3[f'ht-{c}'] = {'x': nx + col_w / 2}
        s3[f'a-{c}'] = {'x': nx, 'stroke': YELLOW}
        s3[f'at-{c}'] = {'x': nx + col_w / 2, 'fill': YELLOW}
        s3[f'b-{c}'] = {'x': nx, 'stroke': YELLOW}
        s3[f'bt-{c}'] = {'x': nx + col_w / 2, 'fill': YELLOW}
    sc.change(bi('Keep only name and city. With the person column hidden, the two rows look the same, yet both stay.',
                 '只保留姓名和城市。“人”这一列藏起来后，两行看上去一样，但都还在。'), s3)

    # Step 4: SELECT DISTINCT -> row 2 slides up into row 1 and fades, leaving 1 row!
    s4 = {
        'stage': {'text': bi('4. Ask for no repeats (DISTINCT)', '4. 要求去重（DISTINCT）'), 'fill': TEAL},
        'cnt-box': {'stroke': TEAL},
        'cnt-txt': {'text': bi(f'rows = {len(p_dis)}', f'结果行数 = {len(p_dis)}'), 'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    }
    for c in (0, 2):
        s4[f'h-{c}'] = {'o': 0}
        s4[f'ht-{c}'] = {'o': 0}
        s4[f'a-{c}'] = {'o': 0}
        s4[f'at-{c}'] = {'o': 0}
        s4[f'b-{c}'] = {'o': 0}
        s4[f'bt-{c}'] = {'o': 0}
    for c in (1, 3):
        s4[f'a-{c}'] = {'stroke': TEAL, 'fill': '#132b28'}
        s4[f'at-{c}'] = {'fill': TEAL}
        s4[f'b-{c}'] = {'y': r1y, 'o': 0}
        s4[f'bt-{c}'] = {'y': r1y + 23, 'o': 0}
    sc.change(bi('Asking for no repeats merges the two rows into one. The repeat came from the query, not from the 5 facts.',
                 '要求去重后，两行合成一行。重复来自查询的取列方式，而不是那 5 条事实。'), s4)

    return sc


dims['join-project-distinct'] = scene_join_project_distinct().write(OUT, 'join-project-distinct')
print(json.dumps(dims))
