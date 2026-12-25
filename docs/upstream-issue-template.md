# Upstream issue template — the respectful mid-size project pitch

Rules: one issue per project ever. Question, not a merge request. Disclosure first. Numbers carry
repro commands. This template filled per project; nothing boilerplate beyond this skeleton.

---

**Title**: Single-file binary builds of `<project>` — interest in upstreaming the packaging?

Hi — I've been validating a python application packager
([pyscriptc](https://github.com/sigilco/pyscriptc)) against real-world CLIs, and `<project>` was
one of the cleanest conversions in the corpus.

**What this is, honestly**: the tool embeds a stock CPython runtime plus your package's own sources
into a single-file binary. It is same-interpreter packaging — your python code executes on CPython
semantics, exactly as written; nothing is native-compiled. The pitch is distribution, not speed:
no python install or venv needed on the target machine.

**Measured on `<project>`** (linux x86-64, pip venv oracle, best-of-4):
- binary size: X MB vs Y MB venv (Nx smaller)
- cold start: Ams vs Bms
- behavioral validation: <what was byte-exact — help text, real workload outputs, generated files>

Binary + validation writeup: <showcase link>
Exact vendor steps: <growth spike one-pager link> — the only touches needed were <list, usually none/trivial>.

**The question**: would you be interested in this as a PR — e.g. a release workflow that attaches
single-file binaries? Totally fine if not; either way thanks for `<project>`, it was a pleasure to
validate against because <specific honest reason>.

---

## Candidate triage notes (from the corpus)

- best first targets: projects whose maintainers already care about distribution pain — install
  instructions longer than one pip line, dockerfiles for a CLI, "how do I install without python"
  issues in their tracker.
- scan their tracker for those issues BEFORE writing; referencing a real user pain point in their
  own words is the difference between a pitch and a service.
