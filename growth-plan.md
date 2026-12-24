# pyscriptc growth plan — GTM and adoption funnel

Baseline (2026-12-24): 26 stars, 1 fork, v0.13.1 drafted but unpublished. Apache-2.0. Pre-launch stage. The compiler is real (typed-subset Python to native binaries, 80-90% smaller than PyInstaller-class artifacts) but the typed-subset constraint means adoption is earned project-by-project before any broadcast launch converts.

## Strategic frame

Three facts shape everything:

1. **The pain we solve is proven and measured by others.** PyInstaller onefile binaries unpack to a fresh tempdir on every launch (3-9 s startup for stdlib apps, 30+ s for pandas-class apps); PyInstaller/Nuitka artifacts run 10-70 MB; Nuitka builds take 5-15 min. Anyone who has shipped a Python CLI binary knows this. Our wedge: sub-3 MB native binaries, millisecond startup, one compile step.
2. **The typed subset is the adoption gate.** Most real projects do not compile today. Every broadcast impression we buy before the subset covers common CLI shapes is wasted — the visitor tries it on their project, hits PS1003, leaves. Therefore: proof before promotion.
3. **The contribution-spike loop is the only motion that compounds at our stage.** One motion produces five assets: proof metrics, content, backlinks (PRs in other repos), compat-gap discovery feeding the compiler roadmap, and maintainer relationships. Nothing else at 26 stars does that.

## The funnel, sequenced

### Phase 0 — Seed (now → v0.14.0, ~8-10 weeks)

The spike loop is the growth engine (see spike-playbook.md). One target project at a time, timeboxed. Outputs per cycle:

- a measured before/after artifact (binary size, cold-start ms, RSS vs the PyInstaller/venv baseline),
- a contribution (PR when the port compiles and CI passes; zip + issue otherwise),
- a compat-gap report feeding the pyscriptc roadmap (even failed spikes produce this),
- a short public writeup per successful spike (blog/dev.to/X thread — the metrics are the story).

Target exit criteria: 3-5 showcase adoptions, 2-3 public writeups, subset coverage of the common CLI shape (argparse/click-style dispatch, file IO, subprocess, json, HTTP).

### Phase 1 — Coordinated launch (at v0.14.0, one day)

GitHub Trending rewards velocity against a repo's own baseline — one concentrated day beats a month of trickle. All artifacts ship the same day:

- **Show HN** — artifact-first ("compile Python to a 2.8 MB native binary"), working quickstart, no signup. HN bans waitlists; we don't have one anyway.
- **Product Hunt** — self-hunted (79% of featured posts are self-hunted), Tuesday or Wednesday, tagline ≤60 chars in developer words, 240x240 thumbnail, gallery showing the terminal not slogans, maker comment in the first hour with a question that invites feedback. OSS audiences on PH respond to technical substance (architecture, license, why the subset) over benefit-pitch copy.
- **r/Python + r/programming** — the numbers post, not the announcement post.
- **Newsletters** — Python Weekly, PyCoder's, Console (devtools). Pitch 2 weeks ahead with the showcase metrics.
- **X/Bluesky/Mastodon** — 10-20 second demo clips (zero-to-binary), the Chakra UI playbook: curiosity through visible speed.

Pre-requisites before this day happens (hard gates):

- README quickstart runs in under 5 minutes on a fresh machine (exists since v0.13.1 — verify cold).
- Honest compat doc one click from the README — what compiles, what fences, no surprises.
- `.gitattributes` marks docs/examples linguist-documentation so the repo trends as Python, not HTML.
- The one-line repo description reads for the Trending card: it decides the click.
- 2-3 showcase projects linkable as proof.

### Phase 2 — Compound (post-launch, always-on)

- **SEO/docs-as-marketing**: the comparison pages people actually search — "pyinstaller alternative", "python compile to single binary", "nuitka vs", "reduce python docker image size". One honest measured page per query. Docs are the marketing; there is no SDR.
- **Integration guides**: GitHub Action, Docker multi-stage, AWS Lambda cold-start, Homebrew tap, pipx. Each is a searchable artifact and a distribution surface.
- **Enterprise/serious-project lane**: the arize/phoenix-style compat work — typed, well-tested codebases are the best subset fit and the highest-credibility adopters. Continue as second track.
- **Contributor funnel**: the OSS activation metric is first-PR-merged from a new contributor. good-first-issue triage, fast review, CONTRIBUTING.md that names rejection reasons up front.
- **Talks**: PyCon/EuroPython/FOSDEM CFPs with the memory-management rearchitecture story (it is genuinely novel engineering — refcount elision in a typed Python subset).

## Discovery: finding target projects incrementally

Two directions matter: targets we discover (feed the spike queue) and users who discover us (the funnel above). This section is target discovery.

### GitHub (primary — highest signal density)

Incremental search program, each query run weekly, new results scored into the queue:

- `language:python pyinstaller in:file filename:.yml` / `filename:spec` — projects already paying the packaging cost. The strongest signal: they have the pain and the CI machinery.
- `language:python nuitka` / `pyoxidizer` / `shiv` / `pex` — same pain, different tool.
- `topic:cli language:python stars:>500 sort:updated` — active CLIs.
- Reverse-dependency scan: who depends on h11/urllib3/click and ships binaries.
- Release-asset scan: repos publishing `.exe`/ELF/macos binaries per release — proof of distribution demand.

Scoring filter (details in spike-playbook): recently pushed, maintainer-responsive, typed-or-annotatable code, dependency closure small enough for the subset.

### Google / web

- Algolia HN search: "python native binary", "pyinstaller slow", "distribute python app" — threads name projects in pain.
- Reddit: r/Python "how do I distribute", r/learnpython packaging threads — same.
- Blog posts "how we ship X" — engineering blogs of Python-CLI products.
- Stack Overflow bountied packaging questions.

### Social

- X/Bluesky searches: "pyinstaller" + complaint vocabulary ("unpacking", "tempdir", "startup", "avast", "antivirus"). Antivirus false-positive complaints are pure gold — a native binary that isn't a self-extracting archive dodges the whole EDR category.
- Python Discord/Slack packaging channels.

### Product Hunt

Dual use: scan Developer Tools launches weekly for Python devtools (targets), and mine successful devtools launches for listing anatomy (our own launch input).

## Measurement

Weekly, in the open:

| metric | source | target trajectory |
|---|---|---|
| stars, forks, watchers | github api | velocity against own baseline, not absolutes |
| spike cycles completed | queue file | 1 per 1-2 weeks in phase 0 |
| showcase adoptions | merged PRs in target repos | 3-5 before launch |
| subset coverage | compat.json headline | monotonic increase per spike-driven fence lift |
| quickstart success | launch-day funnel, post-launch | measure at HN/PH spike |

## What we do not do

- No star campaigns detached from value — trending is a means, manufactured velocity without showcase proof converts to nothing.
- No broadcast launch before the gates above are met.
- No unsolicited PRs that don't compile end-to-end. A broken contribution in a stranger's repo is negative marketing with a permanent URL.
