# Third-party references and licenses

The encyclopedia exposition, illustrations of computed examples, and Python exercises were authored for this project. External books, papers, and projects are cited as references; their complete text or source code is not included merely because a link appears in the bibliography.

Two editorial guides are included under their MIT licenses:

| Repository | Pinned commit | Included material |
|---|---|---|
| blader/humanizer | e2e92e7b4b8229253ed5c8e81dc65463fdeddda5 | SKILL.md and LICENSE |
| op7418/Humanizer-zh | 91f3d394db8419c20d67ebe22a96cf8fee0a404b | SKILL.md and LICENSE |

Their original copyright and license texts are in the corresponding `vendor/editorial/` directories. No upstream automation or installation scripts are executed. These guides inform editorial judgment and do not certify human authorship or factual accuracy.

JavaScript dependencies are locked in `package-lock.json`; their licenses remain in their distributed packages. Generated builds contain assets from those dependencies, including KaTeX fonts and Pagefind. `design/` contains the design images approved for this project.

Python packages used by the authored NumPy and pandas examples are pinned, including runtime dependencies, in `requirements-examples.txt`. Their licenses remain with the installed distributions. These examples call the public APIs; they do not copy the libraries' source implementations. The packages are installed for checks and reader exercises, and are not bundled into the static website or the 12 standard-library project archives.

The private repository does not currently grant a general open-source or content-reuse license for the original project material. A publication license can be selected as part of a later release task; third-party license obligations remain applicable.
