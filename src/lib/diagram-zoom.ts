/** The logical camera never changes during playback. Only the user can move it.
 * Keep the original units: even a 3× close-up is still real SVG text. */
export interface Camera {
  x: number;
  y: number;
  width: number;
  height: number;
}
export function crop(full: Camera, scale: number, left: number, top: number): Camera {
  const width = full.width / scale,
    height = full.height / scale;
  return {
    x: Math.min(full.x + full.width - width, Math.max(full.x, left)),
    y: Math.min(full.y + full.height - height, Math.max(full.y, top)),
    width,
    height,
  };
}

export function centerZoom(full: Camera, current: Camera, scale: number) {
  return crop(
    full,
    scale,
    current.x + (current.width - full.width / scale) / 2,
    current.y + (current.height - full.height / scale) / 2,
  );
}
export function diagramZoom(svg: SVGSVGElement, full: Camera, zh: boolean, pause: () => void) {
  let view = full,
    scale = 1;
  function setView(v: Camera) {
    view = v;
    svg.setAttribute('viewBox', [v.x, v.y, v.width, v.height].join(' '));
  }
  setView(full);
  const wrap = document.createElement('div');
  wrap.className = 'diagram-lens';
  wrap.setAttribute('role', 'group');
  wrap.setAttribute('aria-label', zh ? '缩放和平移' : 'Zoom and pan');
  const button = (title: string, path: string, action: () => void) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.title = title;
    b.setAttribute('aria-label', title);
    b.innerHTML = `<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="${path}" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.3" fill="none"/></svg>`;
    b.onclick = action;
    wrap.append(b);
    return b;
  };
  const out = button(zh ? '缩小' : 'Zoom out', 'M5 12h14', () => zoom(scale - 0.5));
  const reset = button(
    zh ? '还原全图' : 'Fit diagram',
    'M4 9V4H9M15 4H20V9M20 15V20H15M9 20H4V15',
    () => zoom(1),
  );
  const label = document.createElement('span');
  reset.append(label);
  const plus = button(zh ? '放大局部' : 'Zoom in', 'M5 12h14M12 5v14', () => zoom(scale + 0.5));
  const moves = [
    [zh ? '向左移' : 'Pan left', 'M20 12H4L11 5M4 12L11 19', -1, 0],
    [zh ? '向上移' : 'Pan up', 'M12 20V4L5 11M12 4L19 11', 0, -1],
    [zh ? '向下移' : 'Pan down', 'M12 4V20L5 13M12 20L19 13', 0, 1],
    [zh ? '向右移' : 'Pan right', 'M4 12H20L13 5M20 12L13 19', 1, 0],
  ] as const;
  const arrows = moves.map(([title, path, x, y]) => button(title, path, () => move(x, y)));
  const help = document.createElement('span');
  help.textContent = zh ? '拖动画面或用方向键平移。' : 'Drag to pan, or use arrow keys here.';
  wrap.append(help);
  function move(x: number, y: number) {
    setView(crop(full, scale, view.x + 0.23 * view.width * x, view.y + 0.23 * view.height * y));
  }
  function zoom(target: number, manual = true) {
    if (manual) pause();
    scale = Math.min(4, Math.max(1, target));
    setView(centerZoom(full, view, scale));
    wrap.dataset.zoom = String(scale);
    svg.classList.toggle('magnified', scale > 1);
    plus.disabled = scale === 4;
    out.disabled = scale === 1;
    label.textContent = scale + '×';
    reset.setAttribute(
      'aria-label',
      (zh ? '还原全图，当前' : 'Fit diagram, currently ') + scale + '×',
    );
    help.hidden = scale === 1;
    arrows.forEach((b) => (b.hidden = scale === 1));
  }
  wrap.onkeydown = (e) => {
    if (e.altKey || e.metaKey || e.ctrlKey || scale === 1) return;
    const dir = ['ArrowLeft', 'ArrowUp', 'ArrowDown', 'ArrowRight'].indexOf(e.key);
    if (dir >= 0) {
      e.preventDefault();
      e.stopPropagation();
      arrows[dir].click();
    }
  };
  let start: { x: number; y: number; at: Camera; pointer: number; matrix: DOMMatrix } | undefined;
  svg.onpointerdown = (e) => {
    const matrix = svg.getScreenCTM();
    if (scale === 1 || !e.isPrimary || e.button !== 0 || !matrix) return;
    svg.setPointerCapture(e.pointerId);
    start = {
      x: e.clientX,
      y: e.clientY,
      at: view,
      pointer: e.pointerId,
      matrix: matrix.inverse(),
    };
    pause();
  };
  svg.onpointermove = (e) => {
    if (!start || e.pointerId !== start.pointer) return;
    const delta = new DOMPoint(start.x - e.clientX, start.y - e.clientY, 0, 0).matrixTransform(
      start.matrix,
    );
    setView(crop(full, scale, start.at.x + delta.x, start.at.y + delta.y));
  };
  svg.onpointerup =
    svg.onpointercancel =
    svg.onlostpointercapture =
      () => {
        start = undefined;
      };
  zoom(1, false);
  return {
    wrap,
    reset: () => {
      start = undefined;
      zoom(1, false);
    },
  };
}
