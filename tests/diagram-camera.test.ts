import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { branchExample, branchCaptions } from '../src/lib/branch-example';
import { crop, centerZoom } from '../src/lib/diagram-zoom';
import { cameraBounds, states, type Scene, runs } from '../src/lib/diagram-frame';

const path = '/anim/quantization/round-to-grid.json';
const raw = readFileSync('public' + path, 'utf8');
const scene: Scene = JSON.parse(raw);
describe('A value reused by the square and triple', () => {
  it('shows forward values and gradients at the correct locations', () => {
    const v = branchExample(1, 2);
    expect(v).toMatchObject({ u: 2, a: 4, b: 6, L: 10, throughA: 8, throughB: 6, dw: 14 });
    expect(v.left).toBeCloseTo(9.8604, 9);
    expect(v.right).toBeCloseTo(10.1404, 9);
    for (const zh of [true, false]) expect(branchCaptions(zh)).toHaveLength(4);
  });
  it('adds opposite slopes and handles constant input separately', () => {
    expect(branchExample(-0.5, 3)).toMatchObject({ throughA: -9, throughB: 9, dw: 0, L: -2.25 });
    expect(branchExample(1, 0)).toMatchObject({ throughA: 0, throughB: 0, dw: 0 });
  });
  it('matches a separate polynomial and the reported finite difference at all 117 settings', () => {
    for (let x = -3; x <= 3; x += 0.5)
      for (let w = -2; w <= 2; w += 0.5) {
        const slope = 2 * x * x * w + 3 * x;
        const v = branchExample(w, x);
        expect(v.L).toBeCloseTo(w ** 2 * x ** 2 + 3 * x * w, 10);
        expect(v.dw).toBeCloseTo(slope, 10);
        expect(v.estimate).toBeCloseTo(slope, 10);
      }
  });
});
describe('Diagram camera', () => {
  const box = { x: -8, y: -14, width: 420, height: 310 };
  it('admits off-canvas labels including negative coordinates and a step after a blank', () => {
    const b = cameraBounds(scene, { x: -2.2, y: -4.8, width: 412.3, height: 311.7 });
    expect(b.x).toBeLessThan(-10);
    expect(b.y).toBeLessThan(-12);
    expect(b.x + b.width).toBeGreaterThan(418);
    expect(b.y + b.height).toBeGreaterThan(315);
    const empty = cameraBounds(scene, { x: 0, y: 0, width: 0, height: 0 });
    expect(empty.width).toBeGreaterThan(scene.w);
    expect(empty.height).toBeGreaterThan(scene.h);
  });
  it('clamps drags at every edge and recentres without altering scale or aspect ratio', () => {
    for (let z = 1; z <= 4; z += 0.5) {
      const frame = centerZoom(box, box, z);
      expect(frame.x + frame.width / 2).toBeCloseTo(202, 10);
      expect(frame.y + frame.height / 2).toBeCloseTo(141, 10);
      const topLeft = crop(box, z, -1e6, -1e6),
        bottomRight = crop(box, z, 1e6, 1e6);
      expect(topLeft.x).toBe(-8);
      expect(topLeft.y).toBe(-14);
      expect(bottomRight.x + bottomRight.width).toBeCloseTo(412, 10);
      expect(bottomRight.y + bottomRight.height).toBeCloseTo(296, 10);
      expect(bottomRight.width / bottomRight.height).toBeCloseTo(box.width / box.height);
      expect(centerZoom(box, bottomRight, 1)).toEqual(box);
    }
  });
  it('merges identical quantization labels only while dots coincide, preserving all six x values', () => {
    const original = states(scene);
    const frames = states(scene, path);
    frames.forEach((frame, i) => {
      for (let j = 0; j < 6; j++) expect(frame['w' + j].cx).toBe(original[i]['w' + j].cx);
      for (const j of [0, 2]) {
        const first = frame['w' + j],
          second = frame['w' + (j + 1)];
        if (i === 3 || i === 4) {
          expect(first.cx).toBe(second.cx);
          expect(first.cy).not.toBe(second.cy);
          expect(frame['ql' + j].o).toBe(1);
          expect(frame['ql' + (j + 1)].o).toBe(0);
        } else expect(frame).toEqual(original[i]);
      }
    });
    expect(scene).toEqual(JSON.parse(raw));
  });
  it('breaks subscripts without changing ordinary underscores', () => {
    expect(runs('J_f + S_{tλ}')).toEqual([
      ['J', false],
      ['f', true],
      [' + S', false],
      ['tλ', true],
    ]);
    expect(runs('hello_world')).toEqual([['hello_world', false]]);
  });
});
