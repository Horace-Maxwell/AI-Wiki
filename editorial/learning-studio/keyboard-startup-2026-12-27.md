# Testing the first key after the page opens

27 December 2026 UTC · Codex self-check using the static reader built from
[1a4bbcf6f](https://github.com/Horace-Maxwell/AI-Wiki/commit/1a4bbcf6fc2069ffb13105e816aa56cf4a708244).
This change affects the browser tests only. The [previous file manifest](visual-mechanisms.sha256)
describes that revision. The [new manifest](keyboard-startup-2026-12-27.sha256)
covers the amended tests and this note.

In [the first hosted run](https://github.com/Horace-Maxwell/AI-Wiki/actions/runs/52120461333/attempts/1),
two shards reported six misses. The word predictor picked “cat” when End should
have selected “mat”. The XOR lamp stayed lit. Selecting the second value in
the attention paper left its output at 0.277. The retrieval cursor, reward
distribution and paper slider also stayed in their initial states.

The controls are initially disabled so a reader's edit cannot be overwritten
by the saved example when it loads. Astro can remove the island's `ssr` label
before [the fieldset](../../src/components/withReadyControls.tsx) becomes
enabled. A keyboard command sent during this interval can reach the document
instead of the selected input. An unchanged output alone cannot tell us why.

## Reproduction and correction

Local Chromium with 2× and 5× CPU slowdown recorded the removal of the label,
the disabled state of the control, the time it became available and the target
of each key. Across the six interactions, 13 of 24 early attempts missed the
requested control. All 36 attempts after the control became enabled reached
their target and produced the requested change. The delay varied from 9 to
602 milliseconds in this sample. These figures describe the test conditions
and do not estimate a reader failure rate.

The tests now check the intended control or lesson fieldsets before the
initial key. They still require the original focus, numerical output, language
handoff and diagram behavior. A [cold-load regression](../../tests/e2e/control-startup.spec.ts)
holds the real word-predictor module, checks the initial disabled slider, releases
the module, then uses End once. The selected word must be “mat” with one count
in three. No fixed delay, automatic retry, broader numerical tolerance or
warning filter was added.

## Checks on the amended tests

- `npm run check` finished with zero errors, zero warnings and two hints.
- All 123 tests in the 20 changed files passed on Chromium with two workers.
  The eight focused cases passed three consecutive runs each.
- On the same static build, WebKit passed the eight focused cases. Firefox
  passed six. In the two bilingual paper tours Firefox passed the interactions
  and failed the final empty-console assertion. It warned about the
  `double-struck` and `script` values of MathML `mathvariant`. These two failures
  remain visible. They are separate from the WebAssembly warning in the
  optional Python runtime.
- Hosted results are recorded by GitHub against the commit it actually runs.
  The macOS runner queue and availability of external paper links are outside
  the scope of this keyboard test.

To run the affected set after building the site, use the following from the
repository root with Chromium installed.

```sh
npm run test:e2e -- $(git diff --name-only 1a4bbcf6f HEAD -- 'tests/e2e/*.spec.ts')
```
