<h2 id="intuition">“Same commit” did not produce the same result</h2>

A teammate reports a result and supplies a Git commit. You check out that commit, run the command and obtain a different number. Neither person needs to have made a mathematical mistake. One may have run an unstaged configuration; the other may have used a different data file that Git ignored.

Git preserves selected project snapshots. An experiment also depends on the actual input bytes, configuration, runtime and execution choices. This chapter makes that distinction visible in a disposable repository: three versions of a configuration coexist, and a later data change alters the result while `git status` remains clean.

The calculation is deliberately small: multiply the sum of two observations by a configured factor. There is no trained model or random optimizer to obscure which dependency changed.

<h2 id="theory">A commit is one part of an experiment record</h2>

### The working tree, index and commit are separate

The **working tree** contains the files a normal program reads. The **index**, also called the staging area, holds the version prepared for the next commit. `HEAD` names the current commit in this example. Editing a file after `git add` does not update its staged version; a plain `git commit` records the index. These snapshot concepts are described in [Pro Git, second edition](https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F).

Our configured factor moves through these states:

| Moment | HEAD | Index | Working tree | Result on [2,3] |
|---|---:|---:|---:|---:|
| Initial commit | 1 | 1 | 1 | 5 |
| Stage 2, then edit to 3 | 1 | 2 | 3 | 15 |
| Commit the index | 2 | 2 | 3 | 15 |
| Restore the working file from the index | 2 | 2 | 2 | 10 |

`git diff` compares the working tree with the index. `git diff --cached` compares the index with `HEAD` by default. Both differences matter when reconstructing an uncommitted run. A commit recorded next to a metric does not silently include either difference. [Git diff reference](https://git-scm.com/docs/git-diff/2.52.0)

### Clean status has a defined scope

For ordinary tracked paths, status distinguishes changes in the index and working tree. The program requests stable porcelain version 1 with NUL-separated paths and all untracked files. `MM config.json` means the index differs from `HEAD` and the working file differs from the index. `?? note.txt` is untracked. This tiny example has no conflicts, renames or submodules. [Git status reference](https://git-scm.com/docs/git-status)

An ignored, untracked file normally does not appear. `.gitignore` does not archive that file, and it does not stop tracking a file already in Git. Here `observations.json` is intentionally excluded to represent separately managed data. A clean status therefore says nothing about whether its bytes changed. [Git ignore reference](https://git-scm.com/docs/gitignore/2.52.0)

### Record the dependency boundary

For our deterministic calculation, the result is a function of the executed source, configuration and observations:

$$r=F(S,C,D)=C.\mathrm{factor}\;\sum_{x\in D}x.$$

The experiment report records the commit, status, SHA-256 of those three files, the result, and actual Python and Git versions. File hashes identify the bytes observed by this recorder; they do not store the bytes or prove their origin. An artifact must still be retained somewhere accessible. The Git commit ID and the separate SHA-256 file fingerprints are different identifiers.

The example demonstrates a failed implication:

$$\mathrm{same\ commit}\ \land\ \mathrm{clean\ status}\ \not\Rightarrow\ \mathrm{same\ input\ bytes\ or\ result}.$$

In a training pipeline, enlarge the record to cover preprocessing, split IDs, hyperparameters, seeds and relevant environment details. A seed constrains a random stream under specified conditions; it does not pin a dataset, a library implementation or nondeterministic hardware execution.

<h2 id="implementation">Run the failure and its reconstruction</h2>

The complete program requires Python 3.12 and a Git executable. It creates one temporary repository, uses no remotes, runs only its own short Python calculation, and deletes that repository afterward. Git settings and illustrative author identity are passed to the subprocess, with global/system configuration and inherited Git overrides excluded. An empty template and hook directory keep the demo independent of user hooks. No existing repository or global configuration is modified.

The fixed author date makes the demonstration commits less variable; it is not a claimed date of a real experiment. The repository explicitly uses SHA-1 Git objects. The program's SHA-256 file fingerprints are unaffected by that choice.

@@CODE@@

Output:

@@OUTPUT@@

After staging factor 2 and editing to 3, the actual calculation still reads 3 and produces 15. Committing does not replace that working file. The later `restore` is deliberately limited to this temporary repository; it copies factor 2 from the index into the working tree, producing 10.

Changing ignored observations from `[2,3]` to `[2,4]` produces 12 with the same commit and a clean status. The data fingerprint changes. Restoring the saved input bytes recovers 10. Finally, a new untracked note is reported by status even though the calculation does not read it. Being dirty is a reason to inspect dependencies, not proof that every reported change affected a result.

`record` compares the three files before and after execution. That catches an ordinary persistent edit during the run, but it is not an atomic filesystem snapshot: a concurrent process could change and restore a file between reads. This demo has no concurrent writer. A production recorder needs an immutable input location or a stronger snapshot mechanism.

If the three recorded files contain B bytes, hashing and retaining their pre/post snapshots takes `O(B)` work and memory. The deliberately simple calculation is linear in the number of observations it reads. Git status, object lookup and commit costs also depend on repository size and storage; the example makes no constant-time or throughput claim. Returned reports are evidence for a few fixed inputs, not a complete experiment-tracking service.

<h2 id="limitations">Reconstruction requires more than a fingerprint</h2>

The report is scoped to three files and two version strings. It does not freeze the Python executable, operating system, transitive dependencies or external services. This integer-only example reproduces locally, but a GPU training job may require tolerance-based checks rather than bitwise-identical outputs. Choose the acceptance test before comparing reruns: same input identities, same metric within a stated tolerance, or the same scientific conclusion are different requirements.

Git does not provide a data-retention policy. Large or restricted artifacts can remain in separate storage with immutable identifiers and a recorded retrieval procedure. A hash is useful for checking a retrieved artifact; a missing artifact cannot be reconstructed from its hash. Ignoring a file also does not remove earlier committed versions from history.

Prefer a recorded, retained commit for a shared experiment. Branch names can move. If an exploratory run uses uncommitted changes, save the actual source snapshot or appropriate staged and unstaged patches as well as the dependency record. The narrow recorder here does not capture arbitrary untracked code, renamed paths, submodule state or file permissions.

The temporary example contains no credentials or private data. It illustrates what to retain for reproducibility, not a reason to put every dataset or configuration value into a repository.

<h2 id="exercises">Identify the missing evidence</h2>

1. **Read the three versions.** Factor 2 is staged, then the working file is edited to 3. What does a plain commit store, and what does the program run?

<details>
<summary>Follow the two reads</summary>

<strong>Answer:</strong> The commit stores the staged factor 2. The program reads the working-tree factor 3, so `[2,3]` produces 15. To see both differences beforehand, inspect `git diff --cached` and `git diff`.

</details>

2. **Audit a clean run.** Why can two runs on the same clean commit produce 10 and 12 in the example?

<details>
<summary>Look outside tracked files</summary>

<strong>Answer:</strong> The ignored observations changed from `[2,3]` to `[2,4]`, while tracked factor 2 remained unchanged. The independent input hashes distinguish the runs; ordinary clean status does not.

</details>

3. **Recover the input.** A report contains a data SHA-256 but the artifact has been deleted. Is that sufficient for a rerun?

<details>
<summary>Identification is not storage</summary>

<strong>Answer:</strong> No. The hash can check candidate bytes but does not supply them. Retain the artifact or a reproducible acquisition procedure with an immutable source version, and verify the recovered bytes against the recorded fingerprint.

</details>

4. **Interpret a changed status.** The final report contains `?? note.txt`, but the result is still 10. Does an untracked file necessarily invalidate the calculation?

<details>
<summary>Check the dependency graph</summary>

<strong>Answer:</strong> No. This calculation never reads the note. The status reveals a file outside the commit, which should be assessed rather than silently ignored. An untracked module that the program imports would be a relevant missing dependency and would need to be captured.

</details>

<h2 id="research">Connect version control to experimental evidence</h2>

[Pro Git](https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F) gives the snapshot and staging model. The references for [diff](https://git-scm.com/docs/git-diff/2.52.0), [status](https://git-scm.com/docs/git-status) and [ignore rules](https://git-scm.com/docs/gitignore/2.52.0) make its observable boundaries precise. Their value for AI experiments is to establish which source version was retained and which differences remain outside it.

Continue with [environments and dependencies](/en/catalogue/?q=environments#environments) for runtime isolation and [randomness and seeds](/en/catalogue/?q=random-seeds#random-seeds) for stochastic execution. [SQL for AI data work](/en/catalogue/?q=sql-ai#sql-ai) shows why preserving a query still leaves its source data and information-time boundary to be recorded.
