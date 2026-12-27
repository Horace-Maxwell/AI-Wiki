import { withReadyControls } from './withReadyControls';
import type { Question } from '../lib/lesson-questions';
import type { Locale } from '../lib/types';
import WorkedCheck from './lesson/WorkedCheck';

/** Lesson checks stay ungraded. Only a review round changes the due date. */
function Quiz({
  question,
  options,
  locale,
  reviewKey,
}: {
  question: string;
  options: Question['options'];
  locale: Locale;
  reviewKey: string;
}) {
  return <WorkedCheck locale={locale} id={reviewKey} question={question} options={options} />;
}

export default withReadyControls(Quiz);
