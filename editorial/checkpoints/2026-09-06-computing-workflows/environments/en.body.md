<h2 id="intuition">An activated environment may still be the wrong environment</h2>

A terminal prompt shows `.venv`, NumPy imports, and a colleague's notebook still fails. The prompt is only a clue. The interpreter might have a different patch version, the notebook might use another kernel, or a required library might be missing from the environment that actually runs the code.

For the AI Wiki examples, the local reference is CPython 3.12.4 with NumPy 1.26.4 and pandas 2.2.3. The repository's `requirements-examples.txt` also pins four supporting distributions. That package file does not install or pin the Python executable. A different CPython 3.12 patch release can be a valid separately tested environment, while differing from this exact reference.

We will inspect the running interpreter, compare declared versions, create a genuinely empty temporary virtual environment, and run a small numerical/table workload. Those checks answer different questions; none alone means that every experiment is reproducible.

<h2 id="theory">Separate isolation, identity and behavior</h2>

### A virtual environment starts from an existing interpreter

Python `venv` creates an environment with its own package installation directories, based on an existing Python installation. By default it excludes system site packages. Activation changes shell command lookup; using the environment's Python path directly also works. The documented runtime test is `sys.prefix != sys.base_prefix`, rather than trusting the prompt or `VIRTUAL_ENV`. Environments are generally recreated at their destination, not copied as portable folders. [Python venv](https://docs.python.org/3.12/library/venv.html)

Creating a venv does not select a different Python release or automatically install NumPy. It also does not isolate a kernel, filesystem, GPU driver or network service. This chapter uses a Python virtual environment; its experiment does not build or run a container.

### Version pins describe a requested installation

The reference package list is:

| Distribution | Version |
|---|---|
| numpy | 1.26.4 |
| pandas | 2.2.3 |
| python-dateutil | 2.9.0.post0 |
| pytz | 2026.2 |
| six | 1.16.0 |
| tzdata | 2024.1 |

Pinning only top-level packages leaves room for their dependencies to change. Pinning all requested distributions narrows that variation. Artifact hashes constrain the downloaded files further; retaining suitable wheels also helps when an index is unavailable. Compiled wheels can be platform-specific. The project's version-pinned text file contains no artifact hashes and is not a complete cross-platform environment lock. [pip repeatable installs](https://pip.pypa.io/en/stable/topics/repeatable-installs/)

The example compares strings exactly. Let R contain the expected field/value pairs for the Python implementation, Python version and six selected distributions, and let O contain their observed pairs. The difference identifies expected items that do not match; the report also supplies each observed value:

$$\Delta=R\setminus O,\qquad \mathrm{matches\ reference}\iff\Delta=\varnothing.$$

This includes the Python implementation and patch version. It is identity checking for a declared subset, not dependency resolution or a judgment that every differing version is incompatible. Extra installed distributions are outside its comparison scope.

### Metadata compatibility is not execution

`importlib.metadata` reads installed distribution metadata. A distribution name need not equal the import name: `python-dateutil`, for instance, is a distribution identifier. Metadata discovery is not proof that an extension imports successfully or that a particular numerical operation works. [Package metadata](https://docs.python.org/3.12/library/importlib.metadata.html)

`python -m pip check` asks whether installed distributions satisfy their declared dependencies. It does not run a project's tests. A separate smoke test should exercise the behavior the project needs. [pip check](https://pip.pypa.io/en/stable/cli/pip_check/)

Our tiny workload solves a well-conditioned linear system and processes a nullable integer column:

$$\begin{pmatrix}2&1\\1&2\end{pmatrix}\begin{pmatrix}x_1\\x_2\end{pmatrix}=\begin{pmatrix}3\\3\end{pmatrix},\qquad (x_1,x_2)=(1,1).$$

The table values `[0, missing, 6]` contain two known measurements with subtotal six. A residual tolerance of `1e-12` is chosen for this specific small system, not all linear algebra workloads.

<h2 id="implementation">Collect evidence from the interpreter that runs the code</h2>

Run the complete program with the intended environment's Python. The package workload requires NumPy and pandas; the inspector and empty-environment probe use the standard library. In the checked local environment, Python is 3.12.4, NumPy 1.26.4 and pandas 2.2.3. The output below avoids machine-specific paths and patch-version values so it can also be checked on another tested CPython 3.12 environment.

`observe` returns actual version strings, interpreter path, prefixes, system and machine. `audit` accepts that unmodified result or the same declared schema; it returns explicit mismatches and a separate venv flag. It does not repair, install or remove anything. Missing distributions are represented by `None`.

`fresh_venv_probe` creates and deletes a temporary environment with system site packages disabled and no pip bootstrap. It invokes that environment's Python directly in isolated mode, with no package downloads. The synthetic reports at the end are labeled as such; they demonstrate a patch difference and a missing distribution without changing the real installation.

@@CODE@@

Output in the tested environment:

@@OUTPUT@@

The fresh environment uses the same Python version, yet has neither NumPy nor pandas installed. This separates interpreter selection from package installation. The numerical/table workload runs in the original environment and passes its stated checks. `None` in the synthetic difference list means missing metadata, not version zero.

To inspect the actual machine-specific report interactively, evaluate `audit(observe())`; `main()` also returns the observed fields and audit. An Ubuntu interpreter on another 3.12 patch will correctly report its difference from 3.12.4, even if the workload passes. The portable output is not an assertion that all hosts match the reference.

For a new project environment, create it from the intended Python executable and install with that environment's interpreter, for example `path/to/environment/python -m pip install -r requirements-examples.txt`. The executable path differs on Windows and POSIX. Calling `pip` by an unrelated shell path may target a different interpreter. After installation, run its `-m pip check` and the project's relevant tests. These are reconstruction instructions; the program above performs no installation.

With q requested distribution names, the explicit comparison is `O(q log q)` because package names are sorted, using `O(q)` returned state. Metadata discovery and creating a venv also involve filesystem work whose cost depends on the installation. The workload here has fixed size. This accounting does not make environment creation constant-time or certify package-download speed.

<h2 id="limitations">A passing audit is scoped evidence</h2>

The reference manifest is not an inventory of every installed package. It omits pip's own version from equality checking, and it does not inspect dependency constraint expressions, wheel hashes, build flags, shared libraries or drivers. System and machine are recorded but not judged equal. Metadata can also be stale, and a same-named local import can differ from the installed distribution a metadata query describes. Inspect actual imports when diagnosing that situation.

The smoke test covers one solve and one nullable reduction. It cannot establish that all NumPy and pandas operations work, that a workload is fast, or that a long stochastic training run has identical outputs. Add tests for the behavior that matters to the actual project, including numerical tolerances and data invariants.

Version pins and immutable artifacts aid reconstruction, but a successful install also needs compatible interpreter and platform builds. Keep the requirements source and tested interpreter information in version control, recreate disposable environments, and retain necessary external artifacts separately. An environment folder is not a substitute for that recipe.

This example uses trusted local tooling and its own short probe. A virtual environment manages Python packages; it is not a security boundary for untrusted code.

<h2 id="exercises">Read each check at its actual strength</h2>

1. **Explain the empty environment.** Why does the temporary venv keep the Python version but lose NumPy and pandas?

<details>
<summary>Separate interpreter and site packages</summary>

<strong>Answer:</strong> It is built on the current interpreter while creating separate package directories and excluding system site packages. The program installs nothing there. Selecting a Python release and installing distributions are separate steps.

</details>

2. **Interpret a patch mismatch.** The observed interpreter is CPython 3.12.5, while the reference says 3.12.4. What does this program conclude?

<details>
<summary>Identity is stricter than compatibility</summary>

<strong>Answer:</strong> It lists the Python mismatch and reports that the exact reference does not match. It does not conclude that 3.12.5 is incompatible. Run the required tests and record that interpreter as a separately validated environment if appropriate.

</details>

3. **Combine checks.** `pip check` succeeds, but importing a compiled package fails. Is that contradictory?

<details>
<summary>Metadata and loading are different operations</summary>

<strong>Answer:</strong> No. Declared package dependency requirements can be satisfied while binary loading or an application operation fails. Use the actual environment's interpreter to reproduce the import and workload failure; a metadata check is not a test suite.

</details>

4. **Strengthen a recipe.** Does a file containing all six `==` pins preserve Python, package artifact bytes and GPU drivers?

<details>
<summary>Locate what the pins do not name</summary>

<strong>Answer:</strong> No. It requests six distribution versions. Record the interpreter separately; hashes and retained platform-appropriate artifacts constrain package bytes; relevant system and driver details need their own record. This chapter did not run a GPU or container experiment.

</details>

<h2 id="research">Use installation records together with executable checks</h2>

The [venv reference](https://docs.python.org/3.12/library/venv.html) explains package isolation and interpreter identity. The [pip installation guide](https://pip.pypa.io/en/stable/topics/repeatable-installs/) distinguishes version pins, artifact hashes and retained installation bundles. [Package metadata](https://docs.python.org/3.12/library/importlib.metadata.html) and [pip check](https://pip.pypa.io/en/stable/cli/pip_check/) provide observable installation facts; workload tests establish a different kind of evidence.

[Git and reproducibility](/en/catalogue/?q=git-reproducibility#git-reproducibility) covers source and artifact identity. [Numerical code testing](/en/catalogue/?q=testing-numerical-code#testing-numerical-code) explains how to choose a meaningful result check. Together, these pieces turn “it runs on my machine” into a recipe another person can inspect and test.
