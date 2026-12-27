/** Server-only adapter. Every static page ships just its own reading material.
 * The browser receives no article index, held-out answers from other pages,
 * project solutions, saved notes or user code. */
import { topicById } from './catalogue';
import { plainWords } from './plain-words';
import { checks } from '../data/checks';
import { lessonOrder } from '../data/lessons';
import { lessonPrompts } from '../data/lesson-prompts';
import { lessonTraces } from '../data/lesson-traces';
import { labs } from '../data/labs';
import { experiments } from '../data/experiment-guides';
import { runLab } from './lab-engine';
import { projects } from './projects';
import briefs from '../data/project-briefs.json';
import { demos } from '../data/demos';
import { reading } from '../data/demo-reading';
import { stages } from '../data/study';
import { questionById } from '../data/experiments';
import { studyFrames, isExample, type Example } from './study-frames';
import { studyEquations } from './study-equations';
import { paperById, placeIn } from './papers';
import { readingPrompts } from '../data/reading-prompts';
import { routeExample } from '../data/guide-routes';
import type { Locale } from './types';

export type GuideLink = { label: string; href: string };
export type GuideStep = {
  label: string;
  body: string;
  rule?: string;
  value?: string;
  code?: string;
  out?: string;
  href?: string;
};
type Test = { ask: string; answer: string; options?: string[]; correct?: number };
export type TrialTable = {
  names: string[];
  items: { label: string; input: boolean; values: [number | string, number | string] }[];
};
export type ReadingGuide = {
  kind: 'article' | 'paper' | 'lesson' | 'lab' | 'project' | 'study' | 'explainer' | 'route';
  locale: Locale;
  title: string;
  idea: string;
  example: string;
  context: string;
  terms?: { term: string; means: string }[];
  lesson?: string;
  study?: { id: Example; n: number };
  steps?: GuideStep[];
  goals?: string[];
  before?: GuideLink[];
  scene?: string;
  extra?: string[];
  demo?: { id: string; end: number; quantity: string };
  table?: TrialTable;
  task: Test;
  links: GuideLink[];
};

export function readingGuide(
  locale: Locale,
  pathname: string,
  title: string,
  scene?: string,
  extra?: string[],
): ReadingGuide {
  const t = (en: string, zh: string) => (locale === 'en' ? en : zh);
  const path = pathname.replace(/^\/(?:en|zh)(?=\/|$)/, '').replace(/^\/|\/$/g, '');
  const [family, id] = path.split('/');
  const head = { title, locale };
  const link = (href: string, label: string) => ({
    href: href.startsWith('#') ? href : `/${locale}/${href}`,
    label,
  });
  const topic = (key: string) => link(`wiki/${key}/`, topicById.get(key)!.title[locale]);
  const lesson = (key: string) =>
    link(`learn/${key}/`, lessonOrder.find((o) => o.lesson.id === key)!.lesson.title[locale]);
  const simpleTerms = (key: string) => plainWords[key]?.[locale].words;
  const parts = [t('Start', '起点'), t('Work it out', '推一步'), t('Read the result', '解读')];

  if (id && family === 'wiki') {
    const entry = plainWords[id]!;
    const current = topicById.get(id)!;
    const questions = readingPrompts(current.volume, locale);
    const history = current.volume === 'history';
    const labels = [
      history ? t('Evidence', '证据') : t('Reasoning', '原理'),
      history ? t('Contribution', '贡献') : t('Method', '方法'),
      t('Limits', '边界'),
    ];
    const steps = ['theory', 'implementation', 'limitations'].map((h, i) => ({
      href: '#' + h,
      label: labels[i]!,
      body: questions[i]!,
    }));
    const w = entry[locale],
      q = checks[id]!;
    const links = [
      link('#diagram', t('Play the diagram', '播放图解')),
      link('#theory', t('Read the reasoning', '细读原理')),
      link('#quick-check', t('Take the article quiz', '做文内自测')),
    ];
    if (entry.lesson) links.push(lesson(entry.lesson));
    if (!scene) throw Error('Missing article diagram ' + id);
    return {
      ...head,
      kind: 'article',
      steps,
      goals: current.objectives.map((a) => a[locale]),
      before: current.prerequisites.map(topic),
      scene,
      ...(extra?.length ? { extra } : {}),
      idea: w.what,
      example: w.like,
      context: w.why,
      terms: w.words,
      task: {
        ask: q.question[locale],
        answer: q.explanation[locale],
        options: q.options.map((x) => x[locale]),
        correct: q.answer,
      },
      links,
    };
  }
  if (id && family === 'papers') {
    const paper = paperById.get(id)!;
    const p = paper[locale];
    const steps: GuideStep[] = p.found.map((body, i) => ({
      label: placeIn(locale, paper.where[i]!.at),
      body,
      href: '#finding-' + (i + 1),
    }));
    steps.push({
      label:
        t('Limit of the evidence', '证据边界') + ' · ' + placeIn(locale, paper.where.at(-1)!.at),
      body: p.limits,
      href: '#limits',
    });
    if (!scene) throw Error('Missing related illustration ' + id);
    return {
      ...head,
      kind: 'paper',
      scene,
      idea: p.one,
      example: p.like,
      context: p.idea,
      terms: p.words,
      steps,
      task: {
        ask:
          p.stuck +
          '\n\n' +
          t(
            'Which result helps answer this problem? What would you still need to test?',
            '哪项结果有助于回答这个问题？还有什么需要另做实验或查证？',
          ),
        answer: p.found[0] + '\n\n' + p.limits,
      },
      links: [
        ...(id === 'attention-all-you-need'
          ? [link('#qkv', t('Change Q, K and V', '动手改 Q、K、V'))]
          : []),
        ...p.read
          .slice(0, 2)
          .map((x) => link('#paper-read', placeIn(locale, x.at) + ' · ' + x.why)),
        link('#limits', t('Check the limits', '核对局限')),
        topic(paper.topics[0]!),
      ],
    };
  }
  if (id && family === 'learn' && id !== 'practice') {
    const active = lessonOrder.find((x) => x.lesson.id === id)!.lesson;
    const p = lessonPrompts[id]!,
      ex = lessonTraces[id]!;
    return {
      ...head,
      kind: 'lesson',
      lesson: id,
      idea: p.question[locale],
      example: p.tryIt[locale],
      context: p.answer[locale],
      steps: ex.steps.map((a, i) => ({
        label: parts[i]!,
        body: a.explanation[locale],
        rule: a.math,
        code: a.code,
      })),
      task: { ask: ex.ask[locale], answer: ex.answer[locale] },
      links: [
        link('#explore', t('Try it in the lesson', '回课上试一试')),
        link('#walkthrough', t('Read the full explanation', '细看讲解')),
        link('#practice', t('Practise', '做练习')),
        ...active.topics.slice(0, 1).map(topic),
      ],
    };
  }
  if (id && family === 'labs') {
    const l = labs.find((l) => l.id === id)!;
    const g = experiments[id]!,
      p = g.words[locale];
    const [a, b] = g.trials;
    const left = runLab(id, ...a),
      right = runLab(id, ...b);
    const table: TrialTable = {
      names: p.trialNames,
      items: [
        { input: true, label: l.a.label[locale], values: [a[0], b[0]] },
        { input: true, label: l.b.label[locale], values: [a[1], b[1]] },
        ...left.stats.map(({ label, value }, i): TrialTable['items'][number] => {
          const next = right.stats[i]!;
          if (label[locale] !== next.label[locale]) throw Error('Incomparable lab metrics ' + id);
          return { label: label[locale], input: false, values: [value, next.value] };
        }),
      ],
    };
    return {
      ...head,
      kind: 'lab',
      idea: l.description[locale],
      example: p.note,
      context: p.explanation,
      table,
      steps: [{ label: t('Rule', '规则'), body: p.note, rule: g.formula }],
      task: { ask: p.question, answer: p.explanation, options: p.choices, correct: g.answer },
      links: [
        link('#full-playground', t('Change the inputs', '调整输入')),
        link('#experiment-math', t('Trace the formula', '跟着公式算')),
        link('#experiment-python', t('Inspect the Python', '读 Python 实现')),
        topic(l.topic),
      ],
    };
  }
  if (id && family === 'projects') {
    const p = projects.find((p) => p.id === id)!,
      brief = briefs[p.id];
    const steps = p.steps.map((step, i) => ({
      label: step.title[locale],
      body: step.seen[locale],
      code: step.code[locale].join('\n'),
      out: step.out[locale].join('\n'),
      href: '#step-' + (i + 1),
    }));
    const first = p.yours[0]!;
    return {
      ...head,
      kind: 'project',
      idea: brief.ask[locale],
      example: p.scene[locale],
      context: p.limits[locale],
      steps,
      task: { ask: first.ask[locale], answer: first.hint[locale] + '\n\n' + first.seen[locale] },
      links: [
        link('#experiment', brief.try[locale]),
        link('#tasks', brief.test[locale]),
        link('#assessment', t('See the grading criteria', '查看评分标准')),
      ],
    };
  }
  if (id && family === 'study') {
    const s = stages.find((s) => s.id === id)!,
      test = s.check,
      q = questionById.get(s.experiments[0]!)!;
    if (!isExample(q.id)) throw Error('Missing worked example ' + id);
    const frames = studyFrames(q.id, q.initial, locale),
      eq = studyEquations(q.id, q.initial);
    return {
      ...head,
      kind: 'study',
      study: { id: q.id, n: q.initial },
      idea: s.challenge[locale],
      example: frames.title + ' · ' + q.control[locale] + ' = ' + q.initial,
      context: frames.verify,
      steps: frames.steps.map((body, i) => ({ label: frames.labels[i]!, body, ...eq[i]! })),
      task: {
        ask: test.prompt[locale],
        options: test.answers.map((a) => a[locale]),
        correct: test.correct,
        answer: test.why[locale],
      },
      links: [
        link('#watch', s.practice[locale]),
        link('#check', t('Try the checkpoint', '做关卡自测')),
        ...s.lessons.slice(0, 1).map(lesson),
      ],
    };
  }
  if (id && family === 'explainers') {
    const d = demos.find((d) => d.id === id)!,
      p = reading[id]!;
    return {
      ...head,
      kind: 'explainer',
      idea: d.question[locale],
      example: p[0][locale],
      context: p[2][locale],
      demo: { id, end: d.end, quantity: d.quantity[locale] },
      terms: simpleTerms(d.topic),
      task: { ask: d.question[locale], answer: p[1][locale] + '\n\n' + p[2][locale] },
      links: [
        link('#main', t('Explore the full model', '操作完整模型')),
        link('explainers/?demo=' + id, t('Open the small example', '打开小例子')),
        topic(d.topic),
      ],
    };
  }
  const route = routeExample(path === '404' ? '404.html' : path, locale);
  return {
    ...head,
    kind: 'route',
    idea: route.idea,
    example: route.stops[0]!.body,
    context: route.stops[2]!.body,
    steps: route.stops,
    task: { ask: route.ask, answer: route.answer },
    links: route.stops.map(({ href, label }) => ({ href, label })),
  };
}
