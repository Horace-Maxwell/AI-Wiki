# Third-party references and licenses

The encyclopedia exposition, illustrations of computed examples, and Python exercises were authored for this project. External books, papers, and projects are cited as references; their complete text or source code is not included merely because a link appears in the bibliography.

Two editorial guides are included under their MIT licenses:

| Repository | Pinned commit | Included material |
|---|---|---|
| blader/humanizer | e2e92e7b4b8229253ed5c8e81dc65463fdeddda5 | SKILL.md and LICENSE |
| op7418/Humanizer-zh | 91f3d394db8419c20d67ebe22a96cf8fee0a404b | SKILL.md and LICENSE |

Their original copyright and license texts are in the corresponding `vendor/editorial/` directories. No upstream automation or installation scripts are executed. These guides inform editorial judgment and do not certify human authorship or factual accuracy.

JavaScript dependencies are locked in `package-lock.json`; their licenses remain in their distributed packages. Generated builds contain assets from those dependencies, including KaTeX fonts and Pagefind. `design/` contains the design images approved for this project.

Python packages used by the authored NumPy and pandas examples are pinned, including runtime dependencies, in `requirements-examples.txt`. Their licenses remain with the installed distributions. These examples call the public APIs; they do not copy the libraries' source implementations. Those desktop distributions are installed for checks and reader exercises. The 12 project archives use the Python standard library.

Browser examples load a separate [Pyodide](https://github.com/pyodide/pyodide) runtime and the NumPy, pandas, python-dateutil, pytz and six wheels it specifies. The build copies the runtime and serves those wheels unchanged under `/pyodide/`. Their exact versions and digests appear in `pyodide-lock.json`. Each wheel retains the license text in its distribution. No Python packages are fetched from a third-party domain by the reader to run these examples.

Original project material is licensed as follows: code under the MIT License ([LICENSE](LICENSE)); encyclopedia content under CC BY-SA 4.0 ([LICENSE-CONTENT.md](LICENSE-CONTENT.md)). These licenses cover only the project's own material; third-party license obligations above remain applicable.

## Portable paper diagrams and reader

The ZIP, Python examples and Jupyter notebooks contain original diagrams calculated from the teaching inputs. The ZIP includes these notices, the project licenses and local license files under `assets/`. It links to the papers. It does not redistribute their full texts.

- React 19.2.8, React DOM 19.2.8 and scheduler 0.27.0, MIT. The interactive experiments use the bundled JavaScript. Each package's license is included.
- KaTeX 0.16.47, MIT. The reader includes CSS, rendered math and the matching WOFF2 fonts. See [KaTeX](https://github.com/KaTeX/KaTeX) and `assets/KaTeX-LICENSE.txt`.
- [fflate](https://github.com/101arrowz/fflate) 0.8.2 and [esbuild](https://github.com/evanw/esbuild) 0.28.2, MIT, build the archive and its browser script. [sharp](https://github.com/lovell/sharp) 0.35.4, Apache-2.0, rasterizes the notebook diagrams at build time.
- The checked-in drawing alphabet `vendor/paper-labels/glyphs.json` consists of selected outlines from the two fonts below. It is distributed under SIL Open Font License 1.1. The build renders those outlines into PNG images. The font files are not installed on the reader's device. The offline ZIP also carries copies of both font licenses.
  - Plus Jakarta Sans, © 2020 The Plus Jakarta Sans Project Authors. [Upstream](https://github.com/tokotype/PlusJakartaSans), `@fontsource-variable/plus-jakarta-sans` 6.0.0, Latin variable WOFF2 at weight 620. See `vendor/paper-labels/Latin-LICENSE.txt`.
  - Noto Sans CJK SC Medium, © 2014–2021 Adobe. [Release Sans2.004](https://github.com/notofonts/noto-cjk/releases/tag/Sans2.004), [source OTF](https://github.com/notofonts/noto-cjk/blob/Sans2.004/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Medium.otf), [license](https://github.com/notofonts/noto-cjk/blob/Sans2.004/LICENSE). See `vendor/paper-labels/CJK-LICENSE.txt`.

On 29 December 2026, `scripts/prepare-paper-labels.py` used fontTools 4.53.1 to select 618 characters, convert their coordinates to 1,000 units per em, round positions and derive six raised or lowered symbols (⁰, ¹, ⁸, ⁻, ₁ and ₂) from the corresponding base characters. It checks the original OTF against SHA-256 `ca094f6b0001fb048ca39ddd797a0cdb0179e1e55c6561e111c49c3e6a61d7b7`. Ordinary builds read only the local outlines.
