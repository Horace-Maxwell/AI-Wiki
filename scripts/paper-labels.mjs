/** Inventory of labels in portable graphics. Collect Latin, mathematical and
 * Chinese characters from the same marks we send to the browser. */
import { comparisonFrame } from '../src/lib/paper-frame.ts';
import { reviewFor } from '../src/data/research/index.ts';
import { demoFor } from '../src/data/paper-experiments.ts';
import { predictions } from '../src/data/paper-predictions/index.ts';
import { preparePrediction } from '../src/lib/paper-prediction.ts';
const symbols = new Set('0123456789 .,+−-×%exy→()');
for (const [id, r] of reviewFor)
  for (const lang of ['en', 'zh']) {
    const demo = demoFor.get(id);
    const q = preparePrediction(r, demo, predictions[id], lang);
    for (const v of q.values)
      for (let i = 0; i < 3; i++) {
        const { marks } = comparisonFrame(r, demo, lang, v.url, i);
        for (const m of marks) if (m.kind === 'label') for (const c of m.value) symbols.add(c);
      }
  }
process.stdout.write([...symbols].sort().join(''));
