// The editorial format permits $$equation$$ on a line by itself. remark-math
// treats that spelling as inline math, so promote only a whole math paragraph.
export default function remarkDisplayMath() {
  return (tree, file) => {
    const source = String(file.value);
    function walk(parent) {
      if (!parent.children) return;
      parent.children = parent.children.map((node) => {
        const single =
          node.type === 'paragraph' && node.children?.length === 1 ? node.children[0] : undefined;
        if (single?.type === 'inlineMath' && node.position) {
          const raw = source.slice(node.position.start.offset, node.position.end.offset).trim();
          if (raw.startsWith('$$') && !raw.startsWith('$$$') && raw.endsWith('$$')) {
            return {
              type: 'math',
              value: single.value,
              meta: null,
              position: node.position,
              data: {
                hName: 'pre',
                hChildren: [
                  {
                    type: 'element',
                    tagName: 'code',
                    properties: { className: ['language-math', 'math-display'] },
                    children: [{ type: 'text', value: single.value }],
                  },
                ],
              },
            };
          }
        }
        walk(node);
        return node;
      });
    }
    walk(tree);
  };
}

// A KaTeX operator can expand to an identifier and the invisible ApplyFunction
// sign. Keep both nodes as one argument of a fixed-arity MathML element. The
// visual HTML and the author's TeX annotation are separate and stay unchanged.
const mathArguments = new Map([
  ['msub', 2],
  ['msup', 2],
  ['mfrac', 2],
  ['mroot', 2],
  ['mover', 2],
  ['munder', 2],
  ['msubsup', 3],
  ['munderover', 3],
]);

function groupOperator(node, arity) {
  if (node.children.length <= arity) return;
  const items = node.children;
  for (let i = items.length - 1; i > 0 && items.length > arity; i--) {
    const op = items[i];
    if (
      items[i - 1].tagName === 'mi' &&
      op.tagName === 'mo' &&
      op.children.length === 1 &&
      op.children[0].value === '\u2061'
    ) {
      items.splice(i - 1, 2, {
        type: 'element',
        tagName: 'mrow',
        properties: {},
        children: [items[i - 1], op],
      });
    }
  }
}

// Keep KaTeX's MathML semantics while making overflowing display formulas
// reachable and horizontally scrollable from the keyboard.
export function rehypeMathFocus() {
  return (tree, file) => {
    // rehype-katex retries invalid TeX as red text, sometimes without a
    // katex-error class. Its diagnostic must fail publication before that
    // fallback can be mistaken for a successfully rendered formula.
    const failure = file.messages.find((message) => message.source === 'rehype-katex');
    if (failure) file.fail(failure);
    // Use positions in the published body. Both languages have the same display
    // lines in the same order. Keep the targets in the HTML for script-free links.
    const data = file.data?.astro?.frontmatter;
    let displayed = 0;
    function walk(node) {
      const arity = mathArguments.get(node.tagName);
      if (arity) groupOperator(node, arity);
      if (node.type === 'element' && node.properties?.className?.includes('katex-display')) {
        node.properties.tabIndex = 0;
        if (data?.topic) node.properties.id = 'equation-' + ++displayed;
      }
      for (const child of node.children ?? []) walk(child);
    }
    walk(tree);
    if (data?.topic) data.equationCount = displayed;
  };
}
