import { useEffect, useState } from 'react';
import { loadProgress, saveProgress } from '../lib/progress';
import type { Locale } from '../lib/types';

export default function ProjectCompletion({ id, locale }: { id: string; locale: Locale }) {
  const zh = locale === 'zh';
  const [done, setDone] = useState(false);
  const [message, setMessage] = useState('');
  const [ready, setReady] = useState(false);
  useEffect(() => {
    setReady(true);
    const refresh = () => setDone(loadProgress().projects[id] === true);
    refresh();
    window.addEventListener('storage', refresh);
    window.addEventListener('aiwiki:progress', refresh);
    return () => {
      window.removeEventListener('storage', refresh);
      window.removeEventListener('aiwiki:progress', refresh);
    };
  }, [id]);
  return (
    <div className="project-completion">
      <label>
        <input
          type="checkbox"
          disabled={!ready}
          checked={done}
          onChange={(e) => {
            const next = e.target.checked;
            const p = loadProgress();
            p.projects[id] = next;
            if (saveProgress(p)) {
              setDone(next);
              setMessage(
                zh ? '已保存。记录只在这个浏览器里。' : 'Saved. The mark stays in this browser.',
              );
            } else {
              setMessage(
                zh
                  ? '浏览器未能保存，请检查存储设置。'
                  : 'The browser could not save this change. Check storage settings.',
              );
            }
          }}
        />
        {zh
          ? '我做完了这个项目，也试过了“轮到你了”里的任务'
          : 'I built this project and tried the tasks under “Now you”'}
      </label>
      <p className="small muted" role="status">
        {message}
      </p>
    </div>
  );
}
