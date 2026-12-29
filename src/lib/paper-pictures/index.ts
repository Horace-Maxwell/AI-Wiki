import type { Locale } from '../types';
import { pen } from '../paper-picture';
import { foundations } from './foundations';
import { inference } from './inference';
import { neural } from './neural';
import { vision } from './vision';
import { language } from './language';
import { models } from './models';
import { generation } from './generation';
import { decisions } from './decisions';
import { sequences } from './sequences';
import { robotics } from './robotics';
import { audit } from './audit';

/** The server sends only the current guide's three localized cues and numeric scenarios. */
export function drawPaper(kind: string, locale: Locale, row: number[], step: number) {
  const p = pen(locale, row, step);
  const drawn =
    foundations(kind, p) ||
    inference(kind, p) ||
    neural(kind, p) ||
    vision(kind, p) ||
    language(kind, p) ||
    models(kind, p) ||
    generation(kind, p) ||
    decisions(kind, p) ||
    sequences(kind, p) ||
    robotics(kind, p) ||
    audit(kind, p);
  if (!drawn) throw Error('No illustration for ' + kind);
  return p.marks;
}
