import { useState } from 'react';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';

/** The same conversation as a chat window and as the one long text a model reads. */
export default function RoleTranscript({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [view, setView] = useState(0);
  const [stage, setStage] = useState(0);
  const [ask, setAsk] = useState(zh ? '水烧开要多少度？' : 'At what temperature does water boil?');
  const system = zh ? '你是一个回答简短的助手。' : 'You are an assistant who gives short answers.';
  const replies = zh
    ? [
        '冰多少度会化？铁多少度会熔化？',
        '水在 100 °C 沸腾。',
        '在海平面附近约 100 °C。海拔越高，沸点越低。',
      ]
    : [
        'At what temperature does ice melt? At what temperature does iron melt?',
        'Water boils at 100 °C.',
        'About 100 °C near sea level. The higher you are, the lower it gets.',
      ];
  return (
    <div className="knob">
      <Choice
        name={zh ? '看法' : 'View'}
        options={[
          [0, zh ? '你看到的聊天' : 'The chat you see'],
          [1, zh ? '模型读到的文字' : 'The text the model reads'],
        ]}
        value={view}
        onChange={setView}
      />
      <Choice
        name={zh ? '训练到哪一步' : 'How far the training went'}
        options={[
          [0, zh ? '只会接着写' : 'Only continues text'],
          [1, zh ? '学过回答的例子' : 'Learned from example answers'],
          [2, zh ? '又学过人的偏好' : 'Then learned what people prefer'],
        ]}
        value={stage}
        onChange={setStage}
      />
      <label>
        <span>{zh ? '你的问题' : 'Your question'}</span>
        <textarea rows={1} value={ask} maxLength={120} onChange={(e) => setAsk(e.target.value)} />
      </label>
      {view ? (
        <div className="knob-raw">{`<system>${system}</system>\n<user>${ask}</user>\n<assistant>${replies[stage]}`}</div>
      ) : (
        <div className="knob-chat">
          <p className="is-user">{ask}</p>
          <p>{replies[stage]}</p>
        </div>
      )}
      <p className="is-muted">
        {zh
          ? '回答是为这节课写好的示范，不是模型现算的，改问题不会改变它。各家模型用的角色标记也不一样。'
          : 'The replies were written for this lesson. No model runs here, so changing the question does not change them. Real models each use their own role marks.'}
      </p>
    </div>
  );
}
