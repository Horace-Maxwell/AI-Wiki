/** Harvest a small, ordered window from the current article on demand.
 * No parsing MDX on the client. Never clone a live editor or its contents,
 * duplicate DOM IDs, execute a widget, or expose a saved note. */
export type Run =
  { kind: 'text' | 'code' | 'math'; text: string } | { kind: 'link'; text: string; href: string };
export type PassagePiece =
  { kind: 'prose'; runs: Run[] } | { kind: 'equation'; tex: string; href: string };

function runs(node: Node): Run[] {
  if (node.nodeType === Node.TEXT_NODE) return [{ kind: 'text', text: node.textContent ?? '' }];
  if (
    !(node instanceof Element) ||
    node.matches(
      'script,style,pre,template,button,textarea,summary,details,aside,figure,astro-island,[hidden],[aria-hidden=true],[contenteditable],.equation-source',
    )
  )
    return [];
  const text = node.textContent ?? '';
  if (node.classList.contains('katex')) {
    const tex = node.querySelector('annotation[encoding="application/x-tex"]')?.textContent;
    return tex ? [{ kind: 'math', text: tex }] : [];
  }
  if (node.matches('code,kbd')) return [{ kind: 'code', text }];
  if (
    node instanceof HTMLAnchorElement &&
    node.hasAttribute('href') &&
    ['https:', 'http:'].includes(node.protocol)
  ) {
    // Keep original references, including internal anchors. Analysed
    // equations inside anchors retain the TeX rather than flattened glyphs.
    if (!node.querySelector('.katex'))
      return [{ kind: 'link', href: node.getAttribute('href')!, text }];
  }
  return [...node.childNodes].flatMap(runs);
}

export function readPassage(id: string) {
  const start = document.querySelector<HTMLElement>('.article-prose h2#' + id);
  const heading = start?.textContent?.trim();
  if (!start || !heading) return null;
  const content: PassagePiece[] = [];
  let el = start.nextElementSibling;
  while (el && !el.matches('h2')) {
    if (el.matches('p,ul,ol,.equation-paper,.katex-display')) {
      const math = el.matches('.katex-display') ? el : el.querySelector('.katex-display');
      if (math?.id && /^equation-\d+$/.test(math.id)) {
        const tex = math.querySelector('annotation[encoding="application/x-tex"]')?.textContent;
        if (tex) content.push({ kind: 'equation', tex, href: '#' + math.id });
      } else {
        const first = el.matches('ul,ol') ? el.querySelector('li') : el;
        if (first) {
          const atoms = runs(first);
          if (atoms.some((a) => a.text.trim())) content.push({ kind: 'prose', runs: atoms });
        }
      }
    }
    el = el.nextElementSibling;
  }
  return { heading, content };
}
