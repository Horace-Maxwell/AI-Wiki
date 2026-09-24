import { describe, expect, it } from 'vitest';
import { createMarkdownProcessor } from '@astrojs/markdown-remark';
import remarkMath from 'remark-math';
import remarkEnglishSpacing from '../scripts/remark-english-spacing.mjs';

const renderer = createMarkdownProcessor({
  remarkPlugins: [remarkMath, remarkEnglishSpacing], syntaxHighlight: false,
});
const html = async (value: string, locale: string | undefined = 'en') =>
  (await (await renderer).render(value, { frontmatter: { locale } })).code;

describe('English rendering-only spacing', () => {
  it('separates a sentence from an external reference label while retaining its URL', async () => {
    const result = await html('A gradient.[Original paper][p]\n\n[p]: https://example.org/paper?a=1');
    expect(result).toContain('A gradient. <a href="https://example.org/paper?a=1">Original paper</a>');
  });
  it('handles direct links and keeps existing spaces unchanged', async () => {
    expect(await html('Why?[Evidence](https://example.org)')).toContain('Why? <a');
    expect(await html('Why? [Evidence](https://example.org)')).toContain('Why? <a');
    expect(await html('Why? [Evidence](https://example.org)')).not.toContain('Why?  <a');
  });
  it('does not alter Chinese, missing or other locale content', async () => {
    const value = 'Word.[Paper](https://example.org) values[1,2]';
    for (const locale of ['zh', 'fr', undefined]) {
      // Pass null through the processor to distinguish absence from helper default.
      const result = (await (await renderer).render(value, { frontmatter: locale ? { locale } : {} })).code;
      expect(result).toContain('Word.<a');
      expect(result).toContain('values[1,2]');
    }
  });
  it('does not space internal links, numeric markers or non-sentence joins', async () => {
    expect(await html('See.[Other](/en/wiki/other/)')).toContain('See.<a');
    expect(await html('See.[1](https://example.org)')).toContain('See.<a');
    expect(await html('See[Paper](https://example.org)')).toContain('See<a');
  });
  it('adds spacing before explicitly named numeric lists without changing their values', async () => {
    const result = await html('Weights are[0.3,0.4,0.3]; features[1,−1], values[.25,+2].');
    expect(result).toContain('are [0.3,0.4,0.3]');
    expect(result).toContain('features [1,−1]');
    expect(result).toContain('values [.25,+2]');
  });
  it('keeps indices, nonnumeric brackets, links and URLs intact', async () => {
    const result = await html('x[0] V[1] values[0] values[s,a] [values[1,2]](https://example.org/values[1,2])');
    expect(result).toContain('x[0] V[1] values[0] values[s,a]');
    expect(result).toContain('href="https://example.org/values%5B1,2%5D">values[1,2]</a>');
  });
  it('leaves literal code and math payloads untouched', async () => {
    const result = await html('`values[1,2] A.[Paper]`\n\n```text\nvalues[1,2] A.[Paper]\n```\n\n$values[1,2]$');
    expect(result).toContain('<code>values[1,2] A.[Paper]</code>');
    expect(result).toContain('values[1,2] A.[Paper]\n</code>');
    expect(result).toContain('values[1,2]');
    expect(result).not.toContain('values [1,2]');
  });
  it('supports nested prose and repeated application without accumulating spaces', async () => {
    const source = '- **Values are[1,2].** A.[Paper][p]\n\n[p]: https://example.org';
    const processor = await createMarkdownProcessor({ remarkPlugins: [remarkEnglishSpacing, remarkEnglishSpacing], syntaxHighlight: false });
    const result = (await processor.render(source, { frontmatter: { locale: 'en' } })).code;
    expect(result).toContain('Values are [1,2].');
    expect(result).toContain('A. <a');
    expect(result).not.toContain('A.  <a');
  });
});
