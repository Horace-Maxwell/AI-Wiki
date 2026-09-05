import { describe, expect, it } from 'vitest';
import { createMarkdownProcessor } from '@astrojs/markdown-remark';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import remarkDisplayMath, { rehypeMathFocus } from '../scripts/remark-display-math.mjs';

const renderer = createMarkdownProcessor({
  remarkPlugins: [remarkMath, remarkDisplayMath],
  rehypePlugins: [rehypeKatex, rehypeMathFocus],
  syntaxHighlight: false,
});
const html = async (source: string) => (await (await renderer).render(source)).code;

describe('authored equation rendering', () => {
  it('renders a compact standalone equation as display math with keyboard access', async () => {
    const result = await html('Before.\n\n$$x^2+y^2=1$$\n\nAfter.');
    expect(result).toContain('katex-display');
    expect(result).toMatch(/class="katex-display"[^>]*tabindex="0"/);
    expect(result).toContain('x^2+y^2=1');
    expect(result).not.toContain('katex-error');
  });
  it('preserves genuine inline math, including double delimiters within prose', async () => {
    const result = await html('Inline $x$ and $$y$$ remain in prose.\n\n$z$');
    expect(result).not.toContain('katex-display');
    expect(result.match(/class="katex"/g)).toHaveLength(3);
  });
  it('retains standard multiline math and leaves literal code alone', async () => {
    const result = await html('$$\na+b\n$$\n\n`$$literal$$`\n\n```text\n$$not an equation$$\n```');
    expect(result.match(/class="katex-display"/g)).toHaveLength(1);
    expect(result).toContain('$$literal$$');
    expect(result).toContain('$$not an equation$$');
  });
  it.each([
    '$$c_R<1,\\qquadc_R<2$$',
    'Inline $\\qquadc_R$ must fail.',
    '$$\n\\qquadc_R\n$$',
    '```math\n\\qquadc_R\n```',
  ])('rejects invalid TeX instead of publishing KaTeX red-text fallback: %s', async (source) => {
    await expect(html(source)).rejects.toThrow('Could not render math with KaTeX');
  });
  it('keeps malformed-looking TeX inside literal code', async () => {
    const result = await html('`\\qquadc_R`\n\n```text\n\\qquadc_R\n```');
    expect(result).toContain('\\qquadc_R');
    expect(result).not.toContain('class="katex"');
  });
});
