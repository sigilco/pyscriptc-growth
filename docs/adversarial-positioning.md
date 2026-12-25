# Adversarial positioning — what a skeptical maintainer will ask, and honest answers

Every upstream-facing artifact must survive these questions. If a claim can't, the claim does not ship.

## "How is this different from PyInstaller / Nuitka / cx_Freeze?"

Honest answer for island binaries:
- **Same-interpreter packaging, like PyInstaller.** We never claim native compilation of payload
  logic in island mode. The embedded CPython executes the project's own sources.
- Differentiators that ARE true: (1) single binary, **no tempdir unpack at runtime** (PyInstaller's
  onefile extracts to /tmp every launch — measurable cold-start and AV-scan cost); (2) size — the
  staging closure drops stdlib/tests and unused deps, measured 2-25x smaller than the pip venv
  across the corpus; (3) cold-start parity-to-faster because the embedded interpreter boots with
  frozen-path imports, no site scanning.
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
