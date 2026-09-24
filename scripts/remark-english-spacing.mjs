// Rendering-only spacing: authored MDX, URLs, formulas and code remain unchanged.
// English locale is explicit; unknown locales are deliberately left alone.
const number = String.raw`[+−-]?(?:\d+(?:\.\d*)?|\.\d+)`;
const numericList = new RegExp(String.raw`\b(are|features|rewards|values|weights|ratios|probabilities|advantages)\[(${number}(?:,\s*${number})+)\]`, 'gi');
const protectedNodes = new Set(['code', 'inlineCode', 'math', 'inlineMath', 'definition', 'link', 'linkReference', 'image', 'imageReference', 'mdxjsEsm', 'mdxFlowExpression', 'mdxTextExpression']);

export default function remarkEnglishSpacing() {
  return (tree, file) => {
    if (file.data?.astro?.frontmatter?.locale !== 'en') return;
    const definitions = new Map();
    const identify = value => String(value).replace(/\s+/g, ' ').toLowerCase();
    function collect(node) {
      if (node.type === 'definition') definitions.set(identify(node.identifier), node.url);
      for (const child of node.children ?? []) collect(child);
    }
    collect(tree);
    function externalCitation(node) {
      const url = node?.type === 'link' ? node.url : node?.type === 'linkReference' ? definitions.get(identify(node.identifier)) : undefined;
      // Numeric citation markers already have conventional punctuation spacing.
      const first = node?.children?.[0];
      return /^https?:\/\//i.test(url ?? '') && first?.type === 'text' && /^[A-Za-z]/.test(first.value);
    }
    function walk(node, prose = false) {
      if (protectedNodes.has(node.type)) return;
      const inProse = prose || node.type === 'paragraph';
      const children = node.children ?? [];
      for (let i = 0; i < children.length; i++) {
        const child = children[i];
        if (inProse && child.type === 'text') {
          child.value = child.value.replace(numericList, '$1 [$2]');
          if (/[.!?]$/.test(child.value) && externalCitation(children[i + 1])) child.value += ' ';
        } else walk(child, inProse);
      }
    }
    walk(tree);
  };
}
