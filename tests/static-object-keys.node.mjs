import {test} from 'node:test';import assert from 'node:assert/strict';
import {duplicates} from '../scripts/check-static-object-keys.mjs';
test('quoted and identifier forms collide inside one object',()=>assert.deepEqual(duplicates('const x={ ddpm: [1], "ddpm": [2] };').map(x=>x.key),['ddpm']));
test('separate nested objects can share a key',()=>assert.deepEqual(duplicates('const x={a:{id:1},b:{id:2}};'),[]));
test('nested duplicate and numeric key normalization',()=>assert.deepEqual(duplicates('const x={a:{1:2,"1":3}};').map(x=>x.key),['1']));
