import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
import { repairs } from '../src/data/repairs';
import { repairProgram, parseVerdicts } from '../src/lib/repair-run';

const names = ['starter', 'proposal', 'solution'] as const;
let n = 0;
for (const task of repairs) {
  for (const source of names) {
    const output = execFileSync('python3', ['-I', '-'], {
      input: repairProgram(task, task[source]),
      encoding: 'utf8',
      timeout: 10000,
    });
    const { results } = parseVerdicts(output, task.tests.length);
    assert.equal(
      results.every((v) => v.ok),
      source === 'solution',
      task.id + ' ' + source + ' ' + JSON.stringify(results),
    );
    n += results.length;
  }
}
console.log(
  `Checked ${n} case outcomes. Every supplied bug and suggestion failed at least one case. All ${repairs.length} solutions passed every case.`,
);
