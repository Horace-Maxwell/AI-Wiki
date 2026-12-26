import { getCollection } from 'astro:content';
import { watch } from '../../data/watch';
import { stages } from '../../data/study';
import { paperExperiments } from '../../data/paper-experiments';
import { repairs } from '../../data/repairs';
import { lessonOrder } from '../../data/lessons';
import { labs } from '../../data/labs';
import { explainers } from '../../data/explainers';
import { paths } from '../../data/paths';
import { timeline } from '../../data/timeline';
import courses from '../../data/courses.json';
import { miniQuestions, questionHref } from '../../data/experiments';
import { papers } from '../../lib/papers';
import { projects } from '../../lib/projects';
import type { Bilingual, Locale } from '../../lib/types';
import type { Kind, Resource } from '../../lib/resource-search';

export function getStaticPaths() {
  return ['en', 'zh'].map((locale) => ({ params: { locale } }));
}
export async function GET({ params }: { params: { locale: Locale } }) {
  const l = params.locale,
    other = l === 'en' ? 'zh' : 'en',
    entries: Resource[] = [];
  const add = (
    kind: Kind,
    title: Bilingual | string,
    href: string,
    topics: string[],
    summary: string,
    keywords = '',
  ) => {
    entries.push({
      kind,
      title: typeof title === 'string' ? title : title[l],
      other: typeof title === 'string' ? '' : title[other],
      href: href.startsWith('/') ? href : `/${l}/${href}`,
      topics,
      summary,
      keywords,
    });
  };
  const lessons = await getCollection('lessons');
  for (const s of stages)
    add(
      'study',
      s.title,
      `study/${s.id}/`,
      miniQuestions.filter((q) => s.experiments.includes(q.id)).map((q) => q.topic),
      s.challenge[l],
      'checkpoint guided path 自测 动手学 ' + s.id,
    );
  for (const v of watch)
    add(
      'video',
      v.title,
      `study/${v.stage}/#watch-${v.id}`,
      lessonOrder.find((o) => o.lesson.id === v.lesson)!.lesson.topics,
      v.task[l],
      v.author + ' YouTube ' + v.lesson,
    );
  for (const e of paperExperiments)
    add(
      'example',
      e.title,
      `papers/${e.paper}/#try`,
      papers.find((p) => p.id === e.paper)!.topics,
      e.knob[l],
      'paper 论文 ' + e.kind + ' ' + e.paper,
    );
  for (const e of explainers)
    add(
      'explainer',
      e.title,
      `explainers/${e.id}/`,
      e.topics,
      e.description[l],
      e.id === 'kv-cache'
        ? 'KV K V cache GQA MQA MLA KIVI PagedAttention DeepSeek-V4 long context CSA HCA 长上下文 KV 缓存 分页 潜在注意力'
        : e.id === 'train-gpt'
          ? 'GPT training LLM Adam NumPy Karpathy transformer 训练 反向传播 语言模型'
          : e.id === 'code-review'
            ? 'AI coding python debug tests SWE-bench 修复 编程 智能体'
            : '',
    );
  for (const task of repairs)
    add(
      'exercise',
      task.title,
      `explainers/code-review/?task=${task.id}`,
      [task.topic],
      task.task[l],
      task.name + ' debug test python coding 编程',
    );
  for (const q of miniQuestions)
    add('example', q.title, questionHref(l, q.id), [q.topic], q.control[l], q.id + ' ' + q.topic);
  for (const { lesson, part } of lessonOrder)
    add(
      'lesson',
      lesson.title,
      `learn/${lesson.id}/`,
      lesson.topics,
      lessons.find((s) => s.id === l + '/' + lesson.id)?.data.description ?? part.title[l],
      lesson.id,
    );
  for (const lab of labs)
    add('lab', lab.title, `labs/${lab.id}/`, [lab.topic], lab.description[l], lab.id);
  for (const p of projects)
    add('project', p.title, `projects/${p.id}/`, p.topics, p.build[l], p.id + ' python');
  for (const p of papers)
    add('paper', p.title, `papers/${p.id}/`, p.topics, p[l].one, p.year + ' ' + p.venue);
  for (const e of timeline)
    add(
      'event',
      e.title,
      `history/#${e.id}`,
      e.topics,
      e.year + ' · ' + e.description[l],
      String(e.year),
    );
  for (const c of courses)
    add(
      'course',
      c.title,
      `courses/#course-${c.id}`,
      c.topics,
      c.institution + ' · ' + c.summary[l],
      [c.code, c.institution, ...c.instructors].join(' '),
    );
  for (const p of paths)
    add(
      'path',
      p.title,
      `paths/#${p.id}`,
      p.stages.flatMap((s) => s.topics),
      p.description[l],
    );
  return Response.json(entries);
}
