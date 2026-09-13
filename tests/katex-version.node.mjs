import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {readFileSync} from 'node:fs';

const require=createRequire(import.meta.url);
const rendererRequire=createRequire(require.resolve('rehype-katex'));
const renderer=rendererRequire('katex');
const stylesheetPackage=require('katex');
const css=readFileSync(require.resolve('katex/dist/katex.min.css'),'utf8');

test('KaTeX stylesheet package matches the actual rehype renderer version',()=>{
  assert.equal(stylesheetPackage.version,renderer.version,'HTML and CSS must use the same KaTeX version');
});

test('the shipped CSS styles the rendered base class and reports its own version',()=>{
  const html=renderer.renderToString('(z-a)^2',{throwOnError:true});
  const base=html.match(/class="((?:katex-)?base)"/);
  assert.ok(base,'Expected an atomic KaTeX base in the rendered formula');
  assert.ok(css.includes(`.katex .${base[1]}`),'Missing selector for the emitted base class');
  assert.ok(css.includes(`content:"${renderer.version}"`),'CSS version marker differs from renderer');
});
