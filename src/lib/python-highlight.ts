/** Lightweight lexical hints for an editable cell, including incomplete input.
 * This only classifies spans. Rendering uses ordinary React text nodes. */
const pattern =
  /#.*|(?:[rRuUbBfF]{0,2})(?:"""(?:[^\\]|\\.)*?"""|'''(?:[^\\]|\\.)*?'''|"(?:[^"\\\n]|\\.)*"?|'(?:[^'\\\n]|\\.)*'?)|\b(?:0[xX][0-9a-fA-F_]+|0[bB][01_]+|\d[\d_]*(?:\.[\d_]*)?(?:[eE][+-]?[\d_]+)?|True|False|None)\b|\b(?:and|as|assert|async|await|break|class|continue|def|del|elif|else|except|finally|for|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield)\b|[a-zA-Z_]\w*(?=\()|[+*/%<>=!@&|^-]+/g;
export type Mark = readonly [string, string];
export function pythonSpans(text: string): Mark[] {
  const out: Mark[] = [];
  if (text.length > 24000) return [['', text]];
  let cursor = 0;
  for (const match of text.matchAll(pattern)) {
    if (match.index > cursor) out.push(['', text.slice(cursor, match.index)]);
    const token = match[0];
    const color = token.startsWith('#')
      ? 'comment'
      : /["']/.test(token)
        ? 'quote'
        : /^\d|^(True|False|None)$/.test(token)
          ? 'literal'
          : /^[+*/%<>=!@&|^-]/.test(token)
            ? 'op'
            : text[match.index + token.length] === '('
              ? 'call'
              : 'keyword';
    out.push([color, token]);
    cursor = match.index + token.length;
  }
  if (cursor < text.length) out.push(['', text.slice(cursor)]);
  return out;
}
