# Upstream outreach — first wave (5-10 respectful issues, week of 2026-01-05)

Selection logic: behavioral-pass conversions, mid-size (audience big enough to matter, small enough
that a maintainer actually reads issues), active maintainer, evidence artifacts ready. Owner reviews
the FIRST issue before any are sent — tone is set once, correctly.

## Wave 1 candidates (refine receptivity before sending)

| project | why | artifact |
|---|---|---|
| sqlite-utils (simonw) | simonw writes about packaging constantly; byte-exact rows+schema conversion in corpus; a "yes" here is a credibility cascade, a "no thanks" costs nothing | spikes/sqlite-utils/ |
| ssh-audit | security tooling, often deployed where python isn't; single-file is a real user win | spikes/ssh-audit/ |
| buku | 8.8x size win in corpus; active maintainer; CLI distribution friction is real | spikes/buku/ |
| jc | CLI converting output of many tools — distribution matters | spikes/jc/ |
| watson | time-tracking CLI, pip-only today | spikes/watson/ |
| yq (python yaml wrapper) | users install it as a binary tool, not a library | spikes/yq/ |
| pgcli | 5x smaller; dbcli org is professional/receptive | spikes/pgcli/ |
| litecli | same org, same logic | spikes/litecli/ |

## Issue shape (template lives in docs/upstream-issue-template.md)

- Subject: factual — "Single-file binary build of X — measurements inside"
- Body: what we did (compiled X with an embedded-interpreter compiler), the numbers table,
  byte-exactness evidence link, showcase binary link, EXPLICIT framing of what it is and isn't,
  the opt-in question: "want this as a CI lane PR? happy to prepare or to close this — either is fine"
- Never: feature-list pitch, comparison to their choices, asking for stars/endorsement, second
  messages on a declined/ignored thread.

## Anti-goals (adversarial self-check)

- Not yt-dlp or framework/SDK flagships this wave. yt-dlp is measurement-only launch proof;
  framework/SDK names do not meet the self-contained evidence boundary. Maintainers of large
  projects need a working PR with CI green, which is a January-implementation project, not an issue.
- No mass-sending: wave 1 is 5-10, hand-checked, spread over days. Identical timing across repos
  reads as a campaign — because it is one, but it must never read as one.

## Drafts

- `upstream-issues/ssh-audit.md` is the first owner-review draft. Do not send it until v0.13.2 artifacts exist and the owner approves the wording.
- `upstream-issues/sqlite-utils.md` is prepared as the second review draft, held behind the same release-artifact and owner-approval gates.
- `upstream-issues/buku.md` is prepared as a wave-1 review draft behind the same gates.
- `upstream-issues/jc.md` is prepared as a wave-1 review draft behind the same gates.
- `upstream-issues/litecli.md` is prepared as a wave-1 review draft behind the same gates.
- `upstream-issues/yq.md` is prepared as a wave-1 review draft behind the same gates. It should be posted as a comment on the existing upstream binary-request issue, not as a new issue.
- `upstream-issues/yt-dlp.md` is a measurement-only draft outside wave 1 under the anti-goal above. Hold it unless the owner deliberately overrides that anti-goal after launch.

## Receptivity evidence (gathered 2026-12-25)

- **ssh-audit — STRONGEST**: already ships ssh-audit.exe manually per release (windows-only,
  pyinstaller-built). the maintainer already pays the binary-packaging cost by hand; pyscriptc
  makes an existing behavior cheaper/wider (linux+macos single files, no tempdir unpack).
  this is the same shape as bilix (homebrew pain). wave-1 lead candidate.
- **jc — strong**: ships rpm + darwin tarballs manually per release. linux/mac coverage exists
  but the packaging is per-format labor; one binary per platform simplifies.
- sqlite-utils: pip+homebrew philosophy, no binaries. simonw is a reach — the pitch must be
  measurements-first and explicitly opt-in. keep in wave 1 but expect nothing; the cost of a
  polite no is zero.
- buku: pip-only, no binary assets, 7 open issues (very responsive maintainer), binary gap real.
- yq: strong tracker evidence refreshed 2026-12-28. `kislyuk/yq#14` is an open self-contained-binary request from 2018, and recent releases carry wheels rather than binaries. The validated build needs no vendor patching, but cold start and RSS are honest regressions, so outreach belongs as a comment on #14 rather than a new issue.
- watson: 129 open issues — maintainer bandwidth questionable, deprioritize within wave 1.
- pgcli/litecli: dbcli org is pipx-oriented, professional. the pitch there is pipx-adjacent
  (no-python-needed installs). medium.
