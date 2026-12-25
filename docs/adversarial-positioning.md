# Adversarial positioning — what a skeptical maintainer will ask, and honest answers

Every upstream-facing artifact must survive these questions. If a claim can't, the claim does not ship.

## "How is this different from PyInstaller / Nuitka / cx_Freeze?"

Honest answer for island binaries:
- **Same-interpreter packaging, like PyInstaller.** We never claim native compilation of payload
  logic in island mode. The embedded CPython executes the project's own sources.
- Differentiators that ARE true: (1) **no tempdir unpack at runtime** — the default bundle is a
  binary plus its `pyscriptc-data/` directory, read in place (strace-verified: zero temp writes);
  PyInstaller's onefile extracts to /tmp every launch — measurable cold-start and AV-scan cost.
  (2) size — the staging closure drops stdlib/tests and unused deps; even counting the data
  directory (typically 0.1-2.4MB on top of the binary), measured 2-25x smaller than the pip venv
  across the corpus. (3) cold-start parity-to-faster because the embedded interpreter boots with
  frozen-path imports, no site scanning.

## CORRECTION (2026-12-25) — the distribution unit is a bundle, not a single file

An earlier draft of this doc said "single binary". Empirically wrong: the default compile produces
a binary that requires its sibling `pyscriptc-data/` tree at runtime (module sources embed, but
package data and dist-info metadata live in the staged tree). The honest distribution unit is a
two-part directory bundle, comparable to PyInstaller onedir — still self-contained, still no python
install required, but NOT one file. A `--onefile` mode exists (payload appended to a stub,
extracted at runtime) but currently fails metadata resolution in island payloads — treat as broken
until the gap closes. Size numbers in spike one-pagers compare binary-only vs venv; bundle totals
add the data sizes recorded per-spike, and the wins survive the correction.
- Nuitka DOES compile python to C — different category. We do not compare against it in island
  mode. The native lane is pyscriptc's separate mode and is never implied in island pitches.

## "Your numbers are cherry-picked"

Every published number must carry: the exact command, the oracle it compared against (pip venv,
same machine, best-of-N), and the spike one-pager link. Numbers a maintainer cannot reproduce do
not ship.

## "Why would I trust a pre-1.0 compiler?"

We don't ask for trust — the artifact-first ladder exists precisely because trust is earned by
inspectable artifacts. The issue template asks a question, it does not request a merge.

## "This is growth hacking / spam"

One issue per project, ever. No cross-posting. If the maintainer says no or doesn't respond, that's
the end — recorded in project-queue.json so no session ever re-asks.

## Reputational failure modes to pre-empt

- A maintainer publicly correcting an overclaim is permanent damage in a small community.
  Mitigation: the same-interpreter disclosure is the FIRST paragraph of every artifact, not a footnote.
- Binaries that fail on the maintainer's machine are worse than no binary. Mitigation: only publish
  artifacts validated byte-exact, and state the linux-only caveat explicitly.
- Looking like a drive-by: the issue includes the exact vendor steps so the maintainer can see the
  work was done in their tree, not generically.
