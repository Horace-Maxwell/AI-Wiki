import { Bookmark, CircleCheck, BookOpen } from 'lucide-react';
import { useEffect, useState } from 'react';
import { loadProgress, toggleProgress, emptyProgress } from '../lib/progress';
import type { Locale } from '../lib/types';
export default function ArticleActions({ id, locale }: { id: string; locale: Locale }) {
  const [p, setP] = useState(emptyProgress),
    [notice, setNotice] = useState(''),
    [ready, setReady] = useState(false);
  const zh = locale === 'zh';
  useEffect(() => {
    const update = () => setP(loadProgress());
    update();
    setReady(true);
    window.addEventListener('aiwiki:progress', update);
    window.addEventListener('storage', update);
    return () => {
      window.removeEventListener('aiwiki:progress', update);
      window.removeEventListener('storage', update);
    };
  }, []);
  function toggle(field: 'read' | 'bookmarks') {
    const result = toggleProgress(field, id);
    setP(result.progress);
    setNotice(
      result.saved
        ? ''
        : zh
          ? '浏览器无法保存，当前更改仅在此页面有效。'
          : 'Browser storage is unavailable. This change only lasts on this page.',
    );
  }
  const localOnly = zh
    ? '保存在当前浏览器中。共用此浏览器配置的人也可以看到。'
    : 'Saved locally. Anyone using this browser profile can see your progress.';
  return (
    <>
      <div className="article-actions">
        <button
          disabled={!ready}
          onClick={() => {
            const section = document.getElementById('prerequisites');
            section?.focus({ preventScroll: true });
            section?.scrollIntoView({ block: 'start', behavior: 'instant' });
          }}
        >
          <BookOpen size={18} aria-hidden="true" /> <span>{zh ? '先修知识' : 'Prerequisites'}</span>
        </button>
        <button
          disabled={!ready}
          aria-pressed={p.bookmarks.includes(id)}
          title={localOnly}
          onClick={() => toggle('bookmarks')}
        >
          <Bookmark
            fill={p.bookmarks.includes(id) ? 'currentColor' : 'none'}
            size={20}
            aria-hidden="true"
          />{' '}
          <span>
            {zh
              ? p.bookmarks.includes(id)
                ? '已收藏'
                : '收藏'
              : p.bookmarks.includes(id)
                ? 'Bookmarked'
                : 'Bookmark'}
          </span>
        </button>
        <button
          disabled={!ready}
          aria-pressed={p.read.includes(id)}
          title={localOnly}
          onClick={() => toggle('read')}
        >
          <CircleCheck size={19} aria-hidden="true" />{' '}
          <span>
            {zh
              ? p.read.includes(id)
                ? '已读'
                : '标记已读'
              : p.read.includes(id)
                ? 'Read'
                : 'Mark as read'}
          </span>
        </button>
      </div>
      {notice && (
        <p className="status-line" role="status">
          {notice}
        </p>
      )}
    </>
  );
}
