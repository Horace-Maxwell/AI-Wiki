# P20261229-02 · Make the three operations visible

Codex, AI self-check on 29 December 2026 UTC. The [file record](record.json) compares the changes to `d8a256f35e71850b6f6bef1bc88cd4bdd71a412a`. See [the checks and limitations](../../learning-studio/paper-reviews/steps.md) and [per-paper results](../../learning-studio/paper-reviews/steps.json).

## What readers saw

At one default English setting, 176 of the 200 examples rendered the same SVG at all three steps. Eight others showed only two distinct SVGs. A changed label or highlight could still leave the underlying drawing unchanged. Readers switching between runs needed to remember the preceding diagram. In the portable format a lab with fewer than three derivation groups could also have fewer than three illustrated steps.

## What changed

Each setting now has three geometrically distinct frames. The two runs share one step selector. The separate compact view still links to the correct calculation. Links for the 21 labs carry the selected step, and the live lab shows its input, intermediate quantity and final output. In the paired view, the first difference uses the displayed quantity and precision. Explanations explicitly separate weights, contributions, partial sums, masks and effects.

For sparse experts, a tie splits the weight in half but gives contributions of 3 and 1. For the density example the circle is centered on the point under consideration. For masked attention an excluded position remains visible as excluded. For both screen readers and keyboard users the controls retain names and focus. The display code rounds SVG coordinates to avoid a hydration mismatch observed for the search example. It leaves the model values and equations intact.

The portable reader, the two sets of notebooks and the optional workbooks use the same settings. Printed trial headings now say Start and Then or 第一次 and 第二次. The letters A and B remain available for experts, events and answer choices. This change affects the local print map and the distribution archive. It adds no paper IDs, research claims or benchmark results.

## Preservation

The earlier files and editorial history remain in the private archive. The public release consolidates the checked tree on top of the earlier public revision `4af5a11d2faf940c9a86dedc03973ffebccaba85`. Access-limited operations links have been omitted from two earlier notes. The status of the earlier checks remains recorded. Local tools, review records and source material are kept in the checkout. Reference texts excluded by the repository and unrelated working files remain outside the release. Use `git log -1 --format=%H -- editorial/corrections/2026-12-29-paper-frames/record.json` to identify the commit in either history.
