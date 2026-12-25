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

- Not yt-dlp/fastapi/django-class flagships this wave — they become launch-day proof, and an early
  ignored issue there burns nothing but gains nothing either; maintainers of that size need a
  working PR with CI green, which is a January-implementation project, not an issue.
- No mass-sending: wave 1 is 5-10, hand-checked, spread over days. Identical timing across repos
  reads as a campaign — because it is one, but it must never read as one.
