import { memo, useId, useRef, useState } from 'react';
import { Braces, Check, Copy } from 'lucide-react';
import Formula from '../lesson/Formula';
import '../../styles/worked-math.css';

export { texRounded as numberTex, texProbability as probTex } from '../lesson/Formula';

/** Keep TeX local to the calculation. Pass authored operators and validated numeric values only.
 * Learner-supplied words and descriptions are separate HTML text nodes. */
export const MathLine = memo(function MathLine({
  zh,
  label,
  rule,
  value,
  compact = false,
}: {
  zh: boolean;
  label: string;
  rule: string;
  value?: string;
  compact?: boolean;
}) {
  const id = 'worked-' + useId().replace(/[^a-zA-Z0-9_-]/g, '');
  const [open, toggle] = useState(false);
  const [copied, remember] = useState<{ source: string; done: boolean }>();
  const trigger = useRef<HTMLButtonElement>(null);
  const sourceNode = useRef<HTMLElement>(null);
  const source = [rule, value]
    .filter(Boolean)
    .map((x) => String.raw`\[${x}\]`)
    .join('\n');
  const copiedNow = copied?.source === source ? copied.done : undefined;
  async function copy() {
    try {
      await navigator.clipboard.writeText(source);
      remember({ source, done: true });
    } catch {
      const node = sourceNode.current;
      if (!node) return;
      node.focus();
      const range = document.createRange(),
        selection = window.getSelection();
      range.selectNodeContents(node);
      selection?.removeAllRanges();
      selection?.addRange(range);
      remember({ source, done: false });
    }
  }
  function close() {
    toggle(false);
    remember(undefined);
    trigger.current?.focus({ preventScroll: true });
  }
  return (
    <div
      className="worked-math"
      data-compact={compact}
      onKeyDown={(e) => {
        if (open && e.key === 'Escape') {
          e.preventDefault();
          e.stopPropagation();
          close();
        }
      }}
    >
      <div className="worked-head">
        <span>{label}</span>
        <button
          ref={trigger}
          type="button"
          aria-expanded={open}
          aria-controls={id}
          aria-label={
            zh
              ? `${open ? '收起' : '查看'}「${label}」的 LaTeX 源码`
              : `${open ? 'Hide' : 'Show'} LaTeX for ${label}`
          }
          onClick={() => (open ? close() : toggle(true))}
        >
          <Braces size={15} aria-hidden /> TeX
        </button>
      </div>
      <div className="worked-lines" dir="ltr">
        <Formula tex={rule} />
        {value && <Formula tex={value} />}
      </div>
      <div id={id} className="worked-source" hidden={!open}>
        {open && (
          <>
            <code dir="ltr" ref={sourceNode} tabIndex={0}>
              {source}
            </code>
            <button type="button" aria-live="polite" onClick={copy}>
              {copiedNow ? <Check size={16} aria-hidden /> : <Copy size={16} aria-hidden />}
              {copiedNow === undefined
                ? zh
                  ? '复制 LaTeX'
                  : 'Copy LaTeX'
                : copiedNow
                  ? zh
                    ? '已复制'
                    : 'Copied'
                  : zh
                    ? '选好后按 Ctrl+C 或 ⌘C'
                    : 'Select and use Ctrl+C or ⌘C'}
            </button>
          </>
        )}
      </div>
    </div>
  );
});
