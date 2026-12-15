import { useState } from 'react';
import '../styles/lessons.css';

/** One question; every answer explains itself, right or wrong. */
export default function Quiz({
  question,
  options,
}: {
  question: string;
  options: { text: string; why: string; right?: boolean }[];
}) {
  const [picked, setPicked] = useState<number>();
  return (
    <fieldset className="quiz">
      <legend>{question}</legend>
      {options.map((o, i) => (
        <button
          key={o.text}
          type="button"
          aria-pressed={picked === i}
          className={picked === i ? (o.right ? 'is-right' : 'is-wrong') : ''}
          onClick={() => setPicked(i)}
        >
          {o.text}
        </button>
      ))}
      <p aria-live="polite">
        {picked !== undefined && `${options[picked]!.right ? '✓' : '✗'} ${options[picked]!.why}`}
      </p>
    </fieldset>
  );
}
