// Compare the interactive views with the actual programs shipped to the reader.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import inputs from '../src/data/project-inputs.json';
import * as lab from '../src/lib/project-lab';

const oracle = String.raw`
import runpy, json, sys, random, math, contextlib, io
from pathlib import Path

guard=runpy.run_path('scripts/check-projects.py')['forbidden']
trace=runpy.run_path('public/py-steps.py')['steps']
def program(key,lang):
    p=json.loads(Path('src/data/projects',key+'.json').read_text(encoding='utf-8'))
    code=[('\n'.join(s['code'][lang]),s['out'][lang]) for s in p['steps']]
    answers=[('\n'.join(s['answer'][lang]),s['out'][lang]) for s in p['yours']]
    for text,_ in code+answers:
        if guard(text): raise ValueError(guard(text))
    return code,answers

def scope(parts):
    env={'__name__':'__main__'}
    for i,(code,_) in enumerate(parts):
        exec(compile(code,'step-%s.py'%(i+1),'exec'),env)
    return env

def expected(lang):
    out={}
    complete=limited=0
    for key in sorted(d.stem for d in Path('src/data/projects').glob('*.json')):
        code,answers=program(key,lang)
        for j,(text,lines) in enumerate(code+answers):
            where=(key,lang,j+1)
            trace_data=trace(text,scope(code[:j]))
            assert 'error' not in trace_data or not trace_data['error'],(where, trace_data.get('error'))
            assert trace_data['steps'] and all(0<s['line']<=len(text.splitlines()) for s in trace_data['steps']),where
            printed=trace_data['text'].rstrip()
            reference='\n'.join(lines).rstrip()
            if trace_data['more']:
                limited+=1
                assert reference.startswith(printed), (where,printed)
            else:
                complete+=1
                assert reference==printed, (where,printed,reference)
    out['trace_count']=[complete,limited]
    def load(key,solution=False):
        code,answers=program(key,lang)
        return scope(code+(answers[:1] if solution else []))

    p=load('text-classification')
    msgs=[s[0] for s in p['test']]+['',p['junk'][0]+' '+p['junk'][0],'XYZ']
    out['text-classification']=[[s,p['score'](s)] for s in msgs]
    p=load('time-series')
    out['time-series']=[]
    for k,f in enumerate([p['like_yesterday'],p['like_last_week'],p['with_rise']]):
        week=[p['sales'][-1] if not k else round(f(28+i),1) if k==1 else
              round(p['sales'][21+i]+p['weekly_rise'](28),1) for i in range(7)]
        out['time-series'].append([[f(i) for i in range(14,28)],p['average_miss'](f),week])
    p=load('recommendation')
    ratings=p['ratings']
    who,other,*_=ratings
    seen=ratings[who]
    films=[s for s in ratings[other] if s not in seen][::-1]
    trials=[]
    for n in range(1,6):
        seen[next(iter(seen))]=n
        trials.append([p['guess_stars'](who,f) for f in films])
    ratings[who]={}
    trials.append([p['guess_stars'](who,f) for f in films])
    out['recommendation']=trials
    p=load('image-classification')
    trials=[]
    for digit in p['digits'].values():
        p['rng']=random.Random(1)
        img=p['smudge'](digit,6)
        trials.append([''.join(img),[p['diff'](img,d) for d in p['digits'].values()],int(p['guess'](img))])
    out['image-classification']=trials
    p=load('small-language-model')
    trials=[]
    for k in [1,2]:
        table=p['build_table'](p['names'],k)
        p['rng']=random.Random(1)
        trials.append([p['make_with_back'](table,k) for i in range(10)])
    out['small-language-model']=trials
    p=load('retrieval')
    questions=[s[0] for s in p['tests']]+['',p['notes'][0][1]+' '+p['notes'][0][1]]
    out['retrieval']=[[q, sorted([(p['simple_score'](q,s),title) for title,s in p['notes']],reverse=True),
       [r[:2] for r in p['rank'](q)], p['ask'](q)[0]] for q in questions]
    p=load('reinforcement-learning')
    trials=[]
    for hole in range(-10,1):
        for walks in (0,1,10,50,300):
            q,counts=p['train'](walks,.2,hole)
            trials.append([[q[divmod(pos,5)] for pos in range(20)],counts])
    out['reinforcement-learning']=trials
    p=load('tabular')
    trials=[]
    for n in range(201):
        w=p['train'](p['mangoes'],n,.02)
        trials.append([*w,p['guess'](8,5,*w),p['count_right'](p['mangoes'],*w),p['count_right'](p['test'],*w)])
    out['tabular']=trials
    p=load('causal')
    trials=[]
    for n in [40,2000]:
        for coin in [False,True]:
            for effect in range(9):
                students=p['make_school'](n,effect/4,coin,1)
                groups=[students]+[[s for s in students if s[0]==sport] for sport in [1,0]]
                trials.append([p['avg_gap'](g) if len({s[1] for s in g})==2 else None for g in groups])
    out['causal']=trials
    p=load('generative')
    trials=[]
    for seed in range(1,13):
        p['rng']=random.Random(seed)
        independent=p['draw_squares']()
        p['rng']=random.Random(seed)
        trials.append([independent,p['draw_rows'](p['faces'])])
    out['generative']=trials
    p=load('reproduction')
    trials=[]
    for j in range(11):
        if j<2:p['rng']=random.Random(4 if not j else 1)
        a,b=[sum(p['throw'](v,20)) for v in [.6,.65]]
        pmf=[math.comb(20,k)*math.comb(20,a+b-k)/math.comb(40,a+b)
             if 0<=a+b-k<=20 else 0 for k in range(21)]
        trials.append([a,b,pmf,sum(v for k,v in enumerate(pmf) if abs(2*k-(a+b))>=abs(a-b))])
    out['reproduction']=trials
    p=load('model-service',True)
    trials=[]
    cases=[q for q,_ in p['cases']]+[p['sneaky'],'[]','null','{"soft":false,"smell":0}',
         '{"smell":7,"soft":2.3}','{"soft":5,"smell":4.99}']
    for q in cases:
        row=[q]
        for rule in ['ask','ask_strict']:
            r=json.loads(p[rule](q))
            row.append([r['chance'],r['label']] if r['ok'] else False)
        trials.append(row)
    out['model-service']=trials
    return out
with contextlib.redirect_stdout(io.StringIO()):
    checks=[expected(lang) for lang in ['en','zh']]
print(json.dumps(checks,allow_nan=False))
`;
const answers = JSON.parse(
  execFileSync('python3', ['-I', '-c', oracle], {
    encoding: 'utf8',
    timeout: 100000,
    maxBuffer: 2_000_000,
  }),
) as Record<string, unknown[]>[];
let numbers = 0,
  values = 0,
  maxError = 0,
  limited = 0,
  complete = 0;
function compare(id: string, got: unknown, expected: unknown) {
  if (Array.isArray(got)) {
    assert.ok(Array.isArray(expected), id);
    assert.equal(got.length, expected.length, id);
    got.forEach((v, i) => compare(id + '.' + i, v, expected[i]));
  } else if (typeof got === 'number') {
    assert.equal(typeof expected, 'number', id);
    const error = Math.abs(got - Number(expected));
    assert.ok(error < 1e-10, id + ' ' + got + ' vs ' + expected);
    maxError = Math.max(error, maxError);
    numbers++;
  } else assert.equal(got, expected, id);
  values++;
}
for (const [index, lang] of (['en', 'zh'] as const).entries()) {
  const ref = answers[index]!;
  const check = (id: lab.ProjectId, got: unknown) => compare(lang + '.' + id, got, ref[id]);
  const each = (n: number) => Array.from({ length: n }, (_, i) => i);
  const range = (xs: unknown[]) => xs.map((row) => (row as string[])[0]!);
  const [full, capped] = ref.trace_count as number[];
  complete += full!;
  limited += capped!;
  check(
    'text-classification',
    range(ref['text-classification']!).map((q) => [
      q,
      lab.spam(q, inputs['text-classification'][lang]).product,
    ]),
  );
  check(
    'time-series',
    each(3).map((i) => {
      const f = lab.forecast(inputs['time-series'][lang], i);
      return [f.rolling.map((x) => x.predicted), f.mae, f.week.map((x) => x.predicted)];
    }),
  );
  check(
    'recommendation',
    each(6).map((i) =>
      each(2).map((k) => lab.recommend(inputs['recommendation'][lang], k, i + 1, i === 5).estimate),
    ),
  );
  check(
    'image-classification',
    each(5).map((i) => {
      const d = lab.classify(inputs['image-classification'][lang], i, 6, []);
      return [d.pixels.map((x) => (x ? '#' : '.')).join(''), d.distance, d.best];
    }),
  );
  check(
    'small-language-model',
    [1, 2].map((back) => lab.generateNames(inputs['small-language-model'][lang], back).map((x) => x.text)),
  );
  check(
    'retrieval',
    range(ref.retrieval!).map((q) => {
      const ds = inputs['retrieval'][lang],
        v = lab.retrieve(ds, q, true, 1);
      const rank = (weighted: boolean) =>
        lab.retrieve(ds, q, weighted, 1).rows.map((r) => [r.score, r.title]);
      return [q, rank(false), rank(true), v.accepted ? v.first.title : ds.queries.at(-1)![1]];
    }),
  );
  check(
    'reinforcement-learning',
    each(11).flatMap((h) =>
      [0, 1, 10, 50, 300].map((n) => {
        const v = lab.trainRobot(inputs['reinforcement-learning'][lang], n, h - 10);
        return [v.table, v.counts];
      }),
    ),
  );
  check(
    'tabular',
    each(201).map((i) => {
      const f = lab.fruit(inputs['tabular'][lang], i);
      return [f.w, f.v, f.b, f.chance(8, 5), f.train, f.test];
    }),
  );
  check(
    'causal',
    [0, 1].flatMap((n) =>
      [false, true].flatMap((coin) =>
        each(9).map((i) =>
          lab
            .school(inputs['causal'][lang], n, coin, i / 4)
            .map((r) => (r.gap === null ? null : [r.b.avg, r.a.avg, r.gap])),
        ),
      ),
    ),
  );
  check(
    'generative',
    each(12).map((i) => {
      const f = lab.faces(inputs['generative'][lang], i);
      return [f.independent, f.conditional];
    }),
  );
  check(
    'reproduction',
    each(11).map((i) => {
      const r = lab.matchStats(inputs['reproduction'][lang], i);
      return [r.a, r.b, r.distribution.map((x) => x.p), r.tail];
    }),
  );
  check(
    'model-service',
    range(ref['model-service']!).map((q) => [
      q,
      ...[false, true].map((strict) => {
        const r = lab.service(q, strict, lang === 'zh');
        return r.ok ? [r.p, r.label] : false;
      }),
    ]),
  );
}
console.log({
  projects: Object.keys(inputs).length,
  locales: answers.length,
  numbers,
  values,
  maxError,
  complete,
  limited,
});
