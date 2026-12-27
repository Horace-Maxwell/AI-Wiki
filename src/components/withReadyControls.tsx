import { useEffect, useState, type ComponentType } from 'react';

/**
 * A static select can accept a choice before React restores the URL or the
 * language handoff, which then silently replaces that choice. Keep the
 * server's readable output, links and native disclosures available. A
 * disabled fieldset covers the form controls, including nested selects,
 * until the first effects in the child have supplied its starting state.
 * Keep a real box for Astro's visibility observer, including for quizzes
 * below the fold. Enabling the fieldset never remounts the child.
 */
export function withReadyControls<P extends object>(Activity: ComponentType<P>) {
  return function ReadyControls(props: P) {
    const [ready, enable] = useState(false);
    useEffect(() => enable(true), []);
    return (
      <fieldset
        className="activity-controls"
        role="presentation"
        disabled={!ready}
        style={{ display: 'block', border: 0, margin: 0, padding: 0, minWidth: 0 }}
      >
        {/* Give resizable diagrams a normal containing block. In Chromium
            a fieldset alone can collapse a nested query container to zero
            height when a desktop chart switches to the stacked layout. */}
        <div className="activity-surface" style={{ minWidth: 0 }}>
          <Activity {...props} />
        </div>
      </fieldset>
    );
  };
}
