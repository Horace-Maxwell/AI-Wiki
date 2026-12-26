import { miniQuestions } from '../data/experiments';
import { explainers } from '../data/explainers';
import { stages } from '../data/study';
import { labs } from '../data/labs';
import { projects } from './projects';
import { topicById } from './catalogue';
import type { PaperGuide } from './types';

export const volumeDemo = new Map<string, (typeof miniQuestions)[number]>();
export const quickExample = new Map(miniQuestions.map((q) => [q.topic, q]));
for (const q of miniQuestions) {
  const volume = topicById.get(q.topic)!.volume;
  if (!volumeDemo.has(volume)) volumeDemo.set(volume, q);
}
export const studyByTopic = new Map(
  stages.map((s) => [miniQuestions.find((q) => q.id === s.experiments[0])!.topic, s]),
);

/** Prefer direct topic overlap. A route reached via the guide's preparation
 * lesson teaches background, it is never described as a replication. */
export function paperActivities(p: PaperGuide) {
  const shared = (ids: string[]) => ids.reduce((sum, id) => sum + Number(p.topics.includes(id)), 0);
  const best = <T extends { topics: string[] }>(rows: T[]) =>
    rows.filter((r) => shared(r.topics)).sort((a, b) => shared(b.topics) - shared(a.topics))[0];
  const explainer = best(explainers);
  const lab = labs.find((l) => p.topics.includes(l.topic));
  const project = best(projects);
  const stage =
    stages.find((s) => s.paper === p.id) ?? stages.find((s) => s.lessons.includes(p.lesson ?? ''));
  const quick = miniQuestions.find((q) => p.topics.includes(q.topic));
  return { stage, project, lab, explainer, quick };
}
