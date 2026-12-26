import { finishLesson, loadProgress } from './progress';

/**
 * Fills in the reader's place in the course on any page:
 * [data-lesson="id"] gets the class is-done, [data-lessons-done="a b c"] shows "2 / 9",
 * and [data-continue] points at the next lesson to take.
 */
export function showCourseProgress() {
  const { lessons } = loadProgress();
  const done = new Set(lessons);
  document.querySelectorAll<HTMLElement>('[data-lesson]').forEach((el) => {
    const finished = done.has(el.dataset.lesson!);
    el.classList.toggle('is-done', finished);
    const mark = el.querySelector<HTMLElement>('[data-done-label]');
    if (mark) mark.hidden = !finished;
  });
  document.querySelectorAll<HTMLElement>('[data-lessons-done]').forEach((el) => {
    const ids = el.dataset.lessonsDone!.split(' ');
    const n = ids.filter((id) => done.has(id)).length;
    el.toggleAttribute('data-has-progress', n > 0);
    const text = el.querySelector<HTMLElement>('[data-count]');
    if (text) text.textContent = `${n} / ${ids.length}`;
    el.querySelector<HTMLElement>('[data-bar]')?.style.setProperty(
      'width',
      `${(n / ids.length) * 100}%`,
    );
    if (el.dataset.quiet !== undefined) el.hidden = n === 0;
  });
  document.querySelectorAll<HTMLAnchorElement>('[data-continue]').forEach((el) => {
    if (!done.size) return;
    const course = JSON.parse(el.dataset.continue!) as { id: string; title: string }[];
    // Go on after the lesson finished last; at the end, pick up what was skipped.
    const from = course.findIndex(({ id }) => id === lessons.at(-1)) + 1;
    const next = [...course.slice(from), ...course].find(({ id }) => !done.has(id));
    const base = el.dataset.base!;
    if (next) {
      el.href = `${base}${next.id}/`;
      el.textContent = el.dataset.label!.replace('%', next.title);
    }
  });
}

/** Leaving a lesson by its "done" button counts the lesson as finished. */
export function watchLessonEnd() {
  document.querySelectorAll<HTMLElement>('[data-finish]').forEach((el) =>
    el.addEventListener('click', () => {
      finishLesson(el.dataset.finish!);
      showCourseProgress();
    }),
  );
}
