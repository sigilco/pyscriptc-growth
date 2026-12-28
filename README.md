# pyscriptc validation corpus

Public validation program for [pyscriptc](https://github.com/sigilco/pyscriptc): compile real-world
Python CLI tools, byte-compare their behavior against the CPython oracle, and publish the evidence.

## What's here

- `spikes/` — deep-dive directories with behavioral verdicts, byte-exactness evidence,
  baseline vs compiled metrics (size, cold start, RSS), fences hit and honest caveats. The complete
  event ledger is `metrics/spike-outcomes.jsonl`; newer force-island validations may appear there
  before they receive a full deep-dive directory.
- `metrics/` — rolling statistics across the corpus: fence frequency (which missing language
  surfaces block the most projects), outcome distribution, ROI aggregates.
- `project-queue.json` — the candidate queue, 1200+ Python CLI projects discovered through
  GitHub topic/code search, scored and consumed top-down.
- `spike-playbook.md` — the validation methodology: how projects are assessed, compiled,
  measured, and what contribution etiquette follows (no unsolicited PRs; artifacts first,
  maintainer opt-in always).
- `growth-plan.md` — the adoption strategy notes behind the program.

## Reading the evidence

Every spike reports behavioral fidelity first and performance second. "Byte-exact" means the
compiled binary's stdout/stderr/exit semantics match the CPython oracle on the tested surface —
including failure paths. Where compilation fails or diverges, the fences are catalogued instead:
that data drives the compiler's roadmap, and it's published because it's the honest picture.

Island-mode conversions run the same CPython interpreter, repackaged — the pitch for those is
distribution size, cold-start, and no-tempdir unpacking, never "native compilation".
Positioning corrections are documented in the spike one-pagers as they happen.

## For maintainers of projects in the queue

If your project appears here: no action is required or expected. Validation is permissionless
read-only analysis of public code. We never open unsolicited PRs; where a conversion shows real
value for your users we may open a single respectful issue with the numbers and artifacts,
and you can ignore it without cost. Want your project validated sooner, or removed from the
queue? Open an issue here.
