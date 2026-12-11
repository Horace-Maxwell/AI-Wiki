# AI-Wiki animation standard

Figures on AI-Wiki are short **stepped animations**: a scene that builds an idea one step at a
time, with a one-sentence caption per step, play / back / next controls, and a static final
frame for readers without JavaScript. The quality bar is the best visual teaching on the web
(3Blue1Brown's lessons, Transformer Explainer, Distill, MLU-Explain, Explained Visually). We take
their level and techniques, never their layouts, drawings or wording.

## Teaching rules

1. **Concrete before abstract.** Step 1 shows a specific small example with real numbers from
   the article (four coin-flip labels, one 2×2 weight matrix, one value being rounded). The
   general statement comes after the reader has watched the example.
2. **One idea per step.** Each step changes one thing and its caption names that one thing.
   4–8 steps per scene. If a step needs two sentences, split it.
3. **Build up, don't dump.** Start nearly empty. Add elements in the order the explanation needs
   them. Never show the finished picture first.
4. **Every motion means something.** Movement shows a real change: a value updating, a point
   moving to where the computation puts it, a shape turning into its approximation. No decorative
   motion, no moving text around for effect.
5. **Transform, don't replace.** When one thing becomes another (a float becomes its integer, a
   noisy pattern becomes the stored one, a candidate becomes the selected winner), animate the
   change in place so the eye can follow it.
6. **Point at what the caption names.** The element a caption talks about is highlighted
   (yellow) in that step; everything else is dimmed or neutral.
7. **True numbers only.** Every number, position and bar height comes from the article's own code
   or from arithmetic the article states. Toy examples are labelled as toy examples.
8. **End on the takeaway.** The last step shows the whole picture and its caption states the
   lesson in plain words. That final frame is also the static fallback image.

## Visual rules

- **Stage:** dark ink background (`#0f1626`), rounded, 16:10-ish, logical width 480 so text stays
  legible at phone width. Content keeps a 20-unit margin.
- **Colour roles (site-wide, same meaning in every scene):**
  - blue `#6cb6ff`: inputs, data, the thing we start from
  - yellow `#ffd866`: the thing the current step is about (highlight)
  - teal `#5ad1b3`: outputs, results, the correct or stored answer
  - red `#ff7a70`: error, loss, cost, what goes wrong
  - purple `#c39bff`: parameters, weights, things the model learns
  - grey `#8b97ad`: axes, guides, dimmed context; white `#eef2f8`: main labels
- **Text:** at most ~6 short labels on stage at once; sentences go in the caption, not on stage.
  Labels use the article's own symbols; colour a symbol with its role colour wherever it appears.
- **Motion:** 600–800 ms per change, ease-in-out; autoplay holds each step long enough to read
  its caption, then stops on the last step.

## Behaviour rules

- Autoplay once when the figure first scrolls into view; the reader can pause, step back or
  forward at any time; the step counter shows where they are.
- `prefers-reduced-motion`: no tweening and no autoplay; steps change instantly.
- Every control is a real button with a label in the page language; the caption is an
  `aria-live` region; the `<img>` fallback has an `alt` describing the final frame.
- Both languages come from one scene file; labels are never baked into images.
- No libraries: one small shared player (`src/lib/anim-player.ts`), scenes are JSON.

## How a scene is made

A topic's `scenes.py` (in `editorial/visual-pass/<topic>/`) imports `scripts/animkit.py`,
executes the article's own code to get numbers, builds scenes with the kit, and writes
`public/anim/<topic>/<name>.json` plus static final frames `<name>-en.svg`, `<name>-zh.svg`.
`placement.json` says where each scene goes and gives its alt text and caption.
