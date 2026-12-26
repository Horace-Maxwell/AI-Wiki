import { mountDiagram } from './anim-player';
import { loadProgress, toggleProgress } from './progress';
import {
  emptyFilter,
  readFilters,
  filterLink,
  subjects,
  searchKey,
  inSection,
  type Shelf,
} from './subject-families';
import type { TopicSketch } from './atlas-data';

export function initAtlas() {
  const root = document.querySelector<HTMLElement>('.atlas')!;
  const zh = root.dataset.lang === 'zh',
    lang = zh ? 'zh' : 'en';
  const $ = <T extends HTMLElement = HTMLElement>(q: string, el: ParentNode = root) =>
    el.querySelector<T>(q)!;
  const all = <T extends HTMLElement = HTMLElement>(q: string, el: ParentNode = root) =>
    Array.from(el.querySelectorAll<T>(q));
  const q = $<HTMLInputElement>('#filter-query'),
    volume = $<HTMLSelectElement>('#filter-volume'),
    kind = $<HTMLSelectElement>('#atlas-kind'),
    level = $<HTMLSelectElement>('#atlas-level');
  const subjectLinks = all<HTMLAnchorElement>('.atlas-rail a[data-subject]', document);
  const groupLabels: string[] = JSON.parse($('#atlas-groups').textContent!);
  const shelves = all<HTMLButtonElement>('[data-shelf]'),
    count = $('#filter-count'),
    clear = $('#atlas-clear'),
    empty = $('#filter-empty'),
    context = $('.atlas-context'),
    alert = $('.atlas-alert');
  const preview = $('.atlas-preview'),
    side = $('.atlas-side'),
    illustration = $('figure', preview);
  const article = $<HTMLAnchorElement>('[data-article]'),
    library = $<HTMLAnchorElement>('[data-scene]');
  const mainLibrary = $<HTMLAnchorElement>('#show-diagrams');
  const compact = window.matchMedia('(max-width:1120px)');
  const dialog = document.createElement('dialog');
  dialog.className = 'atlas-pop';
  dialog.setAttribute('aria-label', zh ? '主题预览' : 'Topic preview');
  root.append(dialog);
  const rows = all('.topic-item').map((row) => {
    const label = $('h3 a', row).textContent!;
    const full = searchKey([label, $('p', row).textContent, row.dataset.query].join(' '));
    return {
      id: row.id,
      row,
      label,
      full,
      show: $<HTMLButtonElement>('.atlas-show', row),
      save: $<HTMLButtonElement>('.atlas-save', row),
    };
  });
  const byId = new Map(rows.map((row) => [row.id, row]));
  const sections = all('.volume-section').map((el) => {
    const { volume, subject, group } = el.dataset as Record<string, string>;
    return {
      el,
      volume,
      subject,
      group,
      items: all('.topic-item', el).map((e) => byId.get(e.id)!),
      description: $('.volume-description', el),
      list: $('.topic-list', el),
      disclosure: $('.atlas-collapse', el),
    };
  });
  const cache = new Map<string, Promise<Record<string, TopicSketch>>>();
  const detailsFor = (vol: string) => {
    let result = cache.get(vol);
    if (!result) {
      result = fetch(`/${lang}/catalogue/${vol}.json`).then((r) => {
        if (!r.ok) throw Error('Chapter unavailable');
        return r.json();
      });
      cache.set(vol, result);
      result.catch(() => cache.delete(vol));
    }
    return result;
  };
  let selected: (typeof rows)[number] | undefined, controller: AbortController | undefined;
  let active = readFilters(new URLSearchParams(location.search));
  let seen = new Set<string>(),
    saved = new Set<string>(),
    focusReturn: HTMLElement | undefined;
  let userPinned = false,
    displayedStep = 0,
    controls = '';
  function updateHref() {
    if (!selected) return;
    const key = selected.id,
      url = new URL(`/${lang}/visuals/`, location.origin);
    url.searchParams.set('scene', key + '-1');
    url.searchParams.set('step', String(displayedStep + 1));
    if (controls) url.searchParams.set('try', controls);
    library.href = url.href;
    const reader = new URL(`/${lang}/wiki/${key}/`, location.origin);
    if (controls || displayedStep > 0) {
      reader.searchParams.set('step', String(displayedStep + 1));
      if (controls) reader.searchParams.set('try', controls);
      reader.hash = 'diagram';
    }
    article.href = reader.href;
    mainLibrary.href = library.href;
  }
  function write() {
    const url = new URL(location.href);
    url.search = filterLink(active).toString();
    if (userPinned && selected) {
      url.searchParams.set('peek', selected.id);
      url.searchParams.set('step', String(displayedStep + 1));
      if (controls) url.searchParams.set('try', controls);
    }
    url.hash = '';
    if (location.href !== url.href) history.replaceState(null, '', url);
  }
  function hide() {
    selected?.row.removeAttribute('data-active');
    selected?.show.setAttribute('aria-pressed', 'false');
    selected = undefined;
    controller?.abort();
    controller = undefined;
    preview.hidden = true;
    if (!compact.matches) side.append(preview);
    if (dialog.open) dialog.close();
    illustration.replaceChildren();
  }
  function open(row: (typeof rows)[number], trigger?: HTMLElement, start = false) {
    // Keep the live DOM and its cancellation signal when a user reopens the same row.
    if (trigger) focusReturn = trigger;
    if (selected === row && controller) {
      if (compact.matches && !dialog.open) {
        dialog.append(preview);
        dialog.showModal();
      }
      if (trigger) preview.scrollTop = 0;
      if (start) {
        const play = $<HTMLButtonElement>('.anim-play', preview);
        if (play && !play.classList.contains('paused')) play.click();
      }
      if (trigger && !compact.matches && preview.getBoundingClientRect().top > innerHeight * 0.48)
        preview.scrollIntoView({ block: 'start' });
      if (trigger) ($('.anim-box', preview) ?? $('h2', preview))?.focus({ preventScroll: true });
      return;
    }
    hide();
    selected = row;
    row.row.dataset.active = '';
    row.show.setAttribute('aria-pressed', 'true');
    const id = row.id,
      vol = row.row.closest('section')!.dataset.volume!;
    const key = new AbortController();
    controller = key;
    preview.hidden = false;
    $('h2', preview).textContent = row.label;
    $('h2', preview).tabIndex = -1;
    $('.atlas-sample').textContent = row.row.dataset.name!;
    $('.atlas-copy').textContent = $('p', row.row).textContent;
    const why = $<HTMLDetailsElement>('.atlas-why'),
      links = $('.atlas-related');
    why.open = false;
    why.hidden = true;
    links.replaceChildren();
    const add = (url: string, title: string) => {
      const a = document.createElement('a');
      a.href = url;
      a.textContent = title;
      links.append(a);
    };
    if (row.row.dataset.code === '1')
      add(
        `/${lang}/wiki/${id}/#implementation`,
        zh ? '运行 Python 示例' : 'Try the Python example',
      );
    const graph = new URL(`/${lang}/graph/`, location.origin);
    graph.searchParams.set('topic', id);
    add(graph.pathname + graph.search, zh ? '知识关联图' : 'Explore connections');
    void detailsFor(vol)
      .then((entries) => {
        const details = entries[id];
        if (key.signal.aborted || !details) return;
        $('.atlas-sample').textContent = zh ? '举个例子' : 'For example';
        $('.atlas-copy').textContent = details.example;
        why.hidden = !details.why;
        $('p', why).textContent = details.why;
        if (details.lesson)
          add(
            `/${lang}/learn/${details.lesson.id}/`,
            (zh ? '短课 · ' : 'Lesson · ') + details.lesson.title,
          );
        details.before.forEach(([slug, name]) =>
          add(`/${lang}/wiki/${slug}/`, (zh ? '先修 · ' : 'Prerequisite · ') + name),
        );
      })
      .catch(() => {
        /* The excerpt and permanent article link remain. */
      });
    const img = document.createElement('img');
    illustration.dataset.anim = row.row.dataset.src!;
    img.src = illustration.dataset.anim.replace(/\.json$/, `-${lang}.svg`);
    img.alt = row.row.dataset.name!;
    illustration.replaceChildren(img);
    displayedStep = 0;
    controls = '';
    updateHref();
    if (compact.matches) {
      dialog.append(preview);
      dialog.showModal();
      dialog.scrollTop = 0;
    } else {
      side.append(preview);
      preview.scrollTop = 0;
    }
    if (trigger) {
      $('h2', preview).focus({ preventScroll: true });
      if (!compact.matches && preview.getBoundingClientRect().top > innerHeight * 0.48)
        preview.scrollIntoView({ block: 'start' });
    }
    const params = new URLSearchParams(location.search);
    const restored = params.get('peek') === id && !trigger;
    const prior = Number(params.get('step'));
    let activated = false;
    void mountDiagram(illustration, 0, key.signal, {
      initial: restored && Number.isSafeInteger(prior) && prior > 0 ? prior - 1 : 0,
      controls: restored ? (params.get('try') ?? undefined) : undefined,
      change(n) {
        const changed = displayedStep !== n;
        displayedStep = n;
        updateHref();
        if (changed && activated) {
          userPinned = true;
          write();
        }
      },
      custom(values) {
        controls = values;
        updateHref();
        if (activated) {
          userPinned = true;
          write();
        }
      },
    }).then(() => {
      if (key.signal.aborted) return;
      activated = true;
      const play = $<HTMLButtonElement>('.anim-play', preview);
      if (start && play) play.click();
      if (trigger && document.activeElement === $('h2', preview))
        $('.anim-box', preview)?.focus({ preventScroll: true });
    });
  }
  function collapse(section: (typeof sections)[number], fold: boolean) {
    section.list.hidden = fold;
    section.disclosure.setAttribute('aria-expanded', String(!fold));
  }
  function applyFilters(request = '', reset = false) {
    q.value = active.q;
    volume.value = active.volume;
    level.value = active.level;
    kind.value = active.kind;
    const parts = searchKey(active.q).split(/\s+/).filter(Boolean);
    const matches: typeof rows = [];
    const contexts = active.subject
      ? subjects.find((s) => s.id === active.subject)?.[lang]
      : active.group
        ? groupLabels[+active.group]
        : undefined;
    context.hidden = !contexts;
    $('span', context).textContent = contexts ?? '';
    const activeGroup =
      active.subject || sections.find((v) => v.volume === active.volume)?.subject || '';
    subjectLinks.forEach((a) =>
      a.setAttribute('aria-current', String(a.dataset.subject === activeGroup && !active.group)),
    );
    shelves.forEach((b) =>
      b.setAttribute('aria-pressed', String(b.dataset.shelf === active.shelf)),
    );
    const filtered = !!filterLink(active).size;
    clear.hidden = !filtered;
    sections.forEach((s) => {
      const allowed = inSection(s, active);
      let countHere = 0;
      for (const r of s.items) {
        const el = r.row;
        const visible =
          allowed &&
          (!active.kind || active.kind === el.dataset.kind) &&
          (!active.level || active.level === el.dataset.level) &&
          (active.shelf === 'all' ||
            (active.shelf === 'read'
              ? seen.has(r.id)
              : active.shelf === 'unread'
                ? !seen.has(r.id)
                : active.shelf === 'saved'
                  ? saved.has(r.id)
                  : el.dataset.code === '1')) &&
          parts.every((t) => r.full.includes(t));
        if (el.hidden === visible) el.hidden = !visible;
        if (visible) {
          matches.push(r);
          countHere++;
        }
      }
      s.el.hidden = !countHere;
      s.description.textContent = zh
        ? `${countHere} 个主题`
        : `${countHere} ${countHere === 1 ? 'topic' : 'topics'}`;
      if (reset && s.list.hidden) collapse(s, false);
    });
    count.textContent = zh
      ? `${matches.length} 个主题`
      : `${matches.length.toLocaleString('en-US')} ${matches.length === 1 ? 'topic' : 'topics'}`;
    empty.hidden = !!matches.length;
    $('h2', empty).textContent =
      active.shelf === 'saved' && !saved.size
        ? zh
          ? '还没有收藏'
          : 'No bookmarks yet'
        : zh
          ? '没有符合条件的主题'
          : 'No matches yet';
    $('p', empty).textContent =
      active.shelf === 'saved' && !saved.size
        ? zh
          ? '用文章标题旁的书签，把想读的主题放在这里。'
          : 'Use the bookmark beside a title to save it here.'
        : zh
          ? '试试缩写，或清空筛选条件。'
          : 'Try an acronym or clear your filters.';
    const preferred = (request && byId.get(request)) || undefined;
    const found = preferred && !preferred.row.hidden ? preferred : undefined;
    userPinned = !!found && !!request;
    const target =
      found ??
      matches.find(
        (m) => m.id === active.q.trim().toLowerCase() || searchKey(m.label) === searchKey(active.q),
      ) ??
      matches[0];
    mainLibrary.href = target ? `/${lang}/visuals/?scene=${target.id}-1` : `/${lang}/visuals/`;
    if (
      !target ||
      (compact.matches && (!found || !new URLSearchParams(location.search).has('peek')))
    )
      hide();
    else if (!compact.matches || found) open(target);
  }
  function change() {
    applyFilters('', true);
    write();
  }
  function resetFilters() {
    active = { ...emptyFilter };
    change();
    q.focus({ preventScroll: true });
    root.scrollIntoView({ block: 'start' });
  }
  function load() {
    const url = new URL(location.href);
    active = readFilters(url.searchParams);
    let hash = '';
    try {
      hash = decodeURIComponent(url.hash.slice(1));
    } catch {
      /* A malformed hash has no matching row. */
    }
    const request = url.searchParams.get('peek') ?? hash;
    applyFilters(request, true);
    const row = byId.get(request)?.row;
    if (row && !row.hidden && dialog.open) focusReturn = $('.atlas-show', row);
    if (row && !row.hidden && !dialog.open)
      requestAnimationFrame(() =>
        row.scrollIntoView({ block: hash ? 'start' : 'center', behavior: 'instant' }),
      );
  }
  function refresh() {
    const record = loadProgress();
    seen = new Set(record.read);
    saved = new Set(record.bookmarks);
    let n = 0;
    for (const r of rows) {
      const on = saved.has(r.id);
      if (on) n++;
      if (r.save.getAttribute('aria-pressed') !== String(on))
        r.save.setAttribute('aria-pressed', String(on));
      const read = seen.has(r.id);
      if (r.row.hasAttribute('data-seen') !== read) r.row.toggleAttribute('data-seen', read);
    }
    $('[data-saved-count]').textContent = String(n);
  }
  function progress() {
    refresh();
    if (['saved', 'read', 'unread'].includes(active.shelf)) {
      applyFilters(userPinned ? selected?.id : '');
      write();
    }
  }
  function close() {
    hide();
    userPinned = false;
    write();
    const nextFocus =
      focusReturn?.isConnected && !focusReturn.closest('[hidden]') ? focusReturn : q;
    nextFocus.focus({ preventScroll: true });
    if (
      nextFocus.getBoundingClientRect().top < 64 ||
      nextFocus.getBoundingClientRect().top > innerHeight
    )
      nextFocus.scrollIntoView({ block: 'center' });
  }
  $('.atlas-close').onclick = close;
  dialog.addEventListener('cancel', (e) => {
    e.preventDefault();
    close();
  });
  dialog.addEventListener('click', (e) => {
    if (e.target === dialog) close();
  });
  compact.addEventListener('change', () => {
    if (compact.matches) {
      hide();
      userPinned = false;
      write();
    } else {
      if (dialog.open) dialog.close();
      side.append(preview);
      applyFilters(userPinned ? selected?.id : '');
    }
  });
  let prevKey = 0;
  function announce(value: string) {
    clearTimeout(prevKey);
    alert.textContent = value;
    prevKey = window.setTimeout(() => {
      alert.textContent = '';
    }, 4000);
  }
  root.addEventListener('click', (event) => {
    const button = (event.target as Element).closest<HTMLButtonElement>('button');
    if (!button) return;
    const parent = button.closest<HTMLElement>('.topic-item');
    if (!parent) return;
    const row = byId.get(parent.id)!;
    if (button === row.save) {
      const before = saved.has(row.id);
      const { saved: ok } = toggleProgress('bookmarks', row.id);
      announce(
        ok
          ? before
            ? zh
              ? '已取消收藏'
              : 'Bookmark removed'
            : zh
              ? '已收藏'
              : 'Bookmark saved'
          : zh
            ? '本浏览器无法保存。仍可继续阅读。'
            : 'This browser could not save the bookmark. You can keep reading.',
      );
      if (ok && parent.hidden) {
        const next = rows.find((x) => !x.row.hidden);
        (next?.save ?? clear).focus();
      }
      return;
    }
    if (button === row.show || button.classList.contains('atlas-open')) {
      userPinned = true;
      open(row, button, button.classList.contains('atlas-open'));
      write();
    }
  });
  sections.forEach((s) => {
    s.disclosure.onclick = () => collapse(s, !s.list.hidden);
  });
  q.addEventListener('input', () => {
    active.q = q.value;
    change();
  });
  volume.addEventListener('change', () => {
    active.volume = volume.value;
    active.group = '';
    active.subject = '';
    change();
  });
  kind.onchange = () => {
    active.kind = kind.value;
    change();
  };
  level.onchange = () => {
    active.level = level.value;
    change();
  };
  clear.onclick = resetFilters;
  $('button', empty).onclick = resetFilters;
  $('button', context).onclick = () => {
    active.subject = active.group = '';
    change();
  };
  subjectLinks.forEach((a) => {
    a.onclick = (e) => {
      if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || e.button !== 0) return;
      e.preventDefault();
      active = { ...emptyFilter, subject: a.dataset.subject! };
      change();
      if (document.body.classList.contains('menu-open'))
        document.querySelector<HTMLButtonElement>('.menu-trigger')?.click();
      root.scrollIntoView({ block: 'start' });
    };
  });
  shelves.forEach(
    (b) =>
      (b.onclick = () => {
        active.shelf = b.dataset.shelf as Shelf;
        change();
      }),
  );
  window.addEventListener('popstate', load);
  window.addEventListener('hashchange', () => {
    if (location.hash !== '#main') load();
  });
  window.addEventListener('storage', progress);
  window.addEventListener('pageshow', progress);
  window.addEventListener('aiwiki:progress', progress);
  const topLink = $('.atlas-top');
  topLink.onclick = (e) => {
    e.preventDefault();
    q.focus({ preventScroll: true });
    root.scrollIntoView({ block: 'start' });
  };
  document.addEventListener('keydown', (e) => {
    if (
      e.key === 'Escape' &&
      preview.contains(document.activeElement) &&
      !dialog.open &&
      !document.querySelector('dialog[open]')
    )
      close();
  });
  const topObserver = new IntersectionObserver(
    (entries) => topLink.toggleAttribute('data-visible', !entries[0].isIntersecting),
    { rootMargin: '-60px 0px 0px' },
  );
  topObserver.observe($('.atlas-intro'));
  root.classList.add('atlas-ready');
  refresh();
  load();
}
