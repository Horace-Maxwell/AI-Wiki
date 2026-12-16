/** A short name for a piece of code, so its recorded steps can be found as a file. */
export function codeKey(code) {
  let a = 0x811c9dc5;
  let b = 0x1000193;
  for (let i = 0; i < code.length; i++) {
    a = Math.imul(a ^ code.charCodeAt(i), 0x01000193);
    b = Math.imul(b + code.charCodeAt(i), 0x5bd1e995) ^ (b >>> 13);
  }
  return [a, b].map((n) => (n >>> 0).toString(16).padStart(8, '0')).join('');
}
