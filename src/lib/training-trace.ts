import {
  dots,
  makeNet,
  runNet,
  trainStep,
  netLoss,
  type Pattern,
  type Dot,
  type Net,
} from './lesson-nets';
export const lastEpoch = 3000;
export function scoreNetwork(net: Net, points: Dot[]) {
  const correct = points.filter((d) => runNet(net, d.x, d.y).out > 0.5 === (d.side === 1)).length;
  return { correct, loss: netLoss(net, points) };
}
/** Keep model snapshots at viewed steps only. When the user rewinds, restore
 * a recorded snapshot. No validation example is ever passed to trainStep. */
export function trainingTrace(shape: Pattern, hidden: number) {
  const fit = dots(shape),
    check = dots(shape, 120, 83);
  const record = (net: Net, epoch: number) => ({
    net,
    epoch,
    fit: scoreNetwork(net, fit),
    check: scoreNetwork(net, check),
  });
  const start = record(makeNet(hidden), 0);
  function advance(snapshot: typeof start, steps: number) {
    const count = Math.min(Math.max(0, Math.trunc(steps)), lastEpoch - snapshot.epoch);
    let next = snapshot.net;
    for (let i = 0; i < count; i++) next = trainStep(next, fit, 0.5);
    return record(next, snapshot.epoch + count);
  }
  return { fit, check, start, advance };
}
export type Epoch = ReturnType<typeof trainingTrace>['start'];
