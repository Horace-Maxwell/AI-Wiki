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
