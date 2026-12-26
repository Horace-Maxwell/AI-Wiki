/** Pointing at a link to an article shows what the topic is, in plain words. */
type Previews = Record<string, [title: string, what: string] | undefined>;
let previews: Promise<Previews> | undefined;
let card: HTMLElement | undefined;
let timer = 0;
let current: HTMLAnchorElement | undefined;

function hide() {
  window.clearTimeout(timer);
  current = undefined;
  if (card) card.hidden = true;
}

async function show(link: HTMLAnchorElement, topic: string, locale: string) {
  previews ??= fetch(`/plain/${locale}.json`).then((r) => (r.ok ? r.json() : {}));
  let entry;
  try {
    entry = (await previews)[topic];
  } catch {
    previews = undefined;
  }
  if (!entry || current !== link) return;
  if (!card) {
    card = document.createElement('div');
    card.className = 'link-preview';
    // The link already says where it goes; the card is an extra for people using a pointer.
    card.setAttribute('aria-hidden', 'true');
    document.body.append(card);
  }
  const title = document.createElement('strong');
  title.textContent = entry[0];
  const what = document.createElement('p');
  what.textContent = entry[1];
  card.replaceChildren(title, what);
  card.hidden = false;
  // The line of the link that the pointer is on, for links that wrap.
  const box = link.getClientRects()[0] ?? link.getBoundingClientRect();
  const left = Math.max(12, Math.min(box.left, innerWidth - card.offsetWidth - 12));
  const above = box.top - card.offsetHeight - 10;
  card.style.left = `${left}px`;
  card.style.top = `${above > 80 ? above : link.getBoundingClientRect().bottom + 10}px`;
}

export function initLinkPreviews() {
  document.addEventListener('pointerover', (e) => {
    // A finger opens the link; only a mouse can point without pressing.
    if (e.pointerType !== 'mouse') return;
    const link = (e.target as Element).closest?.<HTMLAnchorElement>('a[href*="/wiki/"]');
    if (link === current) return;
    hide();
    const found = link?.getAttribute('href')?.match(/^\/(en|zh)\/wiki\/([a-z0-9-]+)\/$/);
    if (!link || !found || link.closest('.sidebar, .search-dialog, .atlas')) return;
    current = link;
    timer = window.setTimeout(() => void show(link, found[2]!, found[1]!), 220);
  });
  document.addEventListener('scroll', hide, { passive: true });
  document.addEventListener('click', hide);
  document.addEventListener('keydown', (e) => e.key === 'Escape' && hide());
}
