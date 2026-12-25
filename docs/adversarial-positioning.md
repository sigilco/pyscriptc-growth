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

## The distribution shapes, verified empirically (2026-12-25)

Three output shapes exist; the pitch must name which one any artifact uses:

1. **host-mode binary + pyscriptc-data tree** (what the spike corpus measured): smallest artifacts,
   but requires the exact host libpython at runtime — a build-machine shape, NOT a distribution
   shape. Never publish these.
2. **embed-bundle directory** (`--embed-python bundle`): binary plus a bin/lib/share tree carrying
   the pinned CPython runtime — relocatable, no host python needed. The onedir-shape answer.
3. **embed-bundle onefile** (`--embed-python bundle --onefile --strip-runtime`): ONE file,
   verified bit-identical output in isolation. First run extracts the payload into a cache keyed
   by the payload sha256 (once per binary version, not per launch — the PyInstaller onefile
   every-launch extraction cost does NOT apply after first run). qrcode reference: 17.5MB.

The honest size economics: onefile carries the embedded interpreter + stdlib (~14MB fixed cost
after stripping). For ultra-light closures the onefile can be LARGER than the pip venv it replaces
(qrcode: 17.5MB vs 14MB) — the pitch there is distribution convenience (zero-install single file),
not size. For real-application closures the fixed cost amortizes: awscli-class venvs are 50-180MB
against the same fixed cost. Size claims must therefore always name the closure weight class.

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
