import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { ArrowLeftRight, ChevronLeft, ChevronRight, Minus, Plus, RotateCcw } from 'lucide-react';
import { apply, measureFrames, runs, states, type Scene } from '../../lib/diagram-frame';
import { drawScene } from '../../lib/diagram-drawing';
import type { Locale } from '../../lib/types';
import type { WalkState } from '../../lib/open-guide';

type Source = { scene: Scene; frames: ReturnType<typeof states> };
type Props = {
  lang: Locale;
  src: string;
  state: WalkState;
  update: (patch: Partial<WalkState>) => void;
  paper: boolean;
};

function Drawing({
  side,
  step,
  lang,
  source,
  large,
}: {
  side: string;
  step: number;
  lang: Locale;
  source: Source;
  large: boolean;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const { scene, frames } = source;
  // Keep the same field of view for both panels and every step. Rebuilding a
  // snapshot removes attributes introduced only by later frames on rewind.
  const box = useRef<ReturnType<typeof measureFrames> | null>(null);
  useLayoutEffect(() => {
    const root = ref.current!;
    const { svg, nodes } = drawScene(
      scene,
      'reader-' + side + '-',
      lang,
      scene.title[lang] + ' · ' + (step + 1),
    );
    root.replaceChildren(svg);
    const fit = () => {
      box.current ??= measureFrames(svg, scene, frames, lang);
      const { x, y, width, height } = box.current;
      svg.setAttribute('viewBox', `${x} ${y} ${width} ${height}`);
    };
    fit();
    for (const [id, node] of Object.entries(nodes)) apply(node, frames[step]![id]!, lang);
    if (document.fonts.status === 'loading')
      void document.fonts.ready.then(() => {
        if (root.contains(svg)) {
          box.current = null;
          fit();
        }
      });
    return () => svg.remove();
  }, [side, lang, step, scene, frames]);
  const title =
    (lang === 'zh' ? '放大的图解，方向键平移' : 'Zoomed illustration, use arrow keys to pan') +
    ' ' +
    side;
  return (
    <div
      className="rg-image"
      tabIndex={large ? 0 : undefined}
      role={large ? 'region' : undefined}
      aria-label={large ? title : undefined}
      data-large={large}
    >
      <div className="rg-svg" ref={ref} />
    </div>
  );
}

function PairView({ lang, source, update, state, paper }: Omit<Props, 'src'> & { source: Source }) {
  const { scene } = source;
  const t = (en: string, zh: string) => (lang === 'en' ? en : zh);
  const n = scene.steps.length;
  const first = Math.min(state.first ?? 0, n - 1);
  const second = Math.min(state.second ?? n - 1, n - 1);
  const [zoom, setZoom] = useState('');
  useEffect(() => {
    if (state.first !== first || state.second !== second) update({ first, second });
  }, [first, second, state.first, state.second, update]);
  return (
    <>
      <div className="rg-scene-title">
        <div>
          {paper && <small>{t('Related concept · teaching example', '相关概念 · 教学示例')}</small>}
          <h3>{scene.title[lang]}</h3>
        </div>
        <div className="rg-controls">
          <button type="button" onClick={() => update({ first: second, second: first })}>
            <ArrowLeftRight size={17} />
            {t('Swap', '互换')}
          </button>
          <button
            type="button"
            onClick={() => {
              update({ first: 0, second: n - 1 });
              setZoom('');
            }}
          >
            <RotateCcw size={16} />
            {t('Reset', '重置')}
          </button>
        </div>
      </div>
      <div className="rg-pair">
        {([first, second] as const).map((step, i) => {
          const side = i ? 'B' : 'A';
          const go = (k: number) => update(i ? { second: k } : { first: k });
          const name =
            side +
            ' · ' +
            t('Frame', '第') +
            ' ' +
            (step + 1) +
            (lang === 'zh' ? ' 步，共 ' : ' of ') +
            n +
            (lang === 'zh' ? ' 步' : '');
          const large = zoom === side;
          return (
            <section key={side} className="rg-snapshot" aria-label={side}>
              <div className="rg-strip">
                <b>{side}</b>
                <output>
                  {step + 1} / {n}
                </output>
                <button
                  aria-label={side + ' · ' + t('Previous frame', '上一步图解')}
                  disabled={!step}
                  onClick={() => go(step - 1)}
                >
                  <ChevronLeft size={18} />
                </button>
                <input
                  type="range"
                  min="1"
                  max={n}
                  value={step + 1}
                  step="1"
                  aria-label={side + ' · ' + t('Frame', '图解步骤')}
                  aria-valuetext={name}
                  onChange={(e) => go(e.currentTarget.valueAsNumber - 1)}
                />
                <button
                  aria-label={side + ' · ' + t('Next frame', '下一步图解')}
                  disabled={step === n - 1}
                  onClick={() => go(step + 1)}
                >
                  <ChevronRight size={18} />
                </button>
                <button
                  aria-label={side + ' · ' + t('Zoom', '放大')}
                  aria-pressed={large}
                  onClick={() => setZoom(large ? '' : side)}
                >
                  {large ? <Minus size={18} /> : <Plus size={18} />}
                </button>
              </div>
              <Drawing side={side} step={step} lang={lang} source={source} large={large} />
              <p aria-live="polite" aria-atomic="true" className="rg-caption">
                <span className="sr-only">{name} </span>
                {runs(scene.steps[step]!.cap[lang]).map(([text, sub], k) =>
                  sub ? <sub key={k}>{text}</sub> : text,
                )}
              </p>
            </section>
          );
        })}
      </div>
      <p className="rg-hint">
        {first === second
          ? t(
              'Both panels show the same step. Advance one of them to isolate a single change.',
              '两边现在是同一步。只动一边，找出这一步发生了什么变化。',
            )
          : t(
              'Keep A still. Move B one step at a time. What changed first, and what stayed the same?',
              '先别动 A。让 B 一次走一步。什么最先变了？什么一直没变？',
            )}
      </p>
    </>
  );
}
export default function CompareScenes({ src, ...props }: Props) {
  const [scene, load] = useState<Scene>();
  const [round, retry] = useState(0);
  const [error, fail] = useState(false);
  const zh = props.lang === 'zh';
  useEffect(() => {
    const controller = new AbortController();
    fail(false);
    fetch(src, { signal: controller.signal })
      .then(async (r) => {
        if (!r.ok) throw Error('scene');
        const data = (await r.json()) as Scene;
        if (!controller.signal.aborted) load(data);
      })
      .catch(() => {
        if (!controller.signal.aborted) fail(true);
      });
    return () => controller.abort();
  }, [src, round]);
  const source = useMemo(
    () => (scene ? { scene, frames: states(scene, src) } : null),
    [scene, src],
  );
  if (error)
    return (
      <div className="rg-alert" role="status">
        {zh ? '图解暂时无法载入。' : 'The diagram could not load.'}{' '}
        <button className="rg-secondary" onClick={() => retry((i) => i + 1)}>
          {zh ? '重试' : 'Retry'}
        </button>
      </div>
    );
  if (!source) return <p role="status">{zh ? '正在载入图解…' : 'Loading the diagram…'}</p>;
  return <PairView source={source} {...props} />;
}
