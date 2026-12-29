# Marquee evidence boundary (2026-12-29)

Public launch copy must not turn "behaviorally validated in some compile shape" into
"self-contained onefile with no Python on the target". Those are different claims.

## Safe self-contained onefile examples

These are the programs with direct launch evidence in the self-contained bundle/onefile shape:

- `hello-cli`, `sqlite-utils` and `yt-dlp`: exact `e6e48403` comparison artifacts built with
  `--embed-python bundle --onefile --strip-runtime`; measured in `launch/comparison-raw.json`.
- `ssh-audit`: the temporary public showcase artifact is the proper
  `--embed-python bundle --onefile --strip-runtime` shape and its live audit evidence is in
  `spikes/ssh-audit/one-pager.md`.

## Behaviorally validated, but not self-contained proof

These are useful behavioral evidence, not proof of the no-Python target claim:

- Flask and FastAPI examples compile and serve through the island lane, but their documented
  self-contained bundle shape is refused because MarkupSafe/pydantic-core carry compiled
  extensions. The working examples are host-linked and need framework files importable at run
  time. See `docs/guide/web-frameworks.md` in the product repo.
- tox, hatch, pipx and pipenv have public behavioral one-pagers. Their evidence validates real
  workflows, but several measurements used host-linked island binaries and should not be cited as
  proof of a self-contained no-Python artifact.
- nox appears in `metrics/spike-outcomes.jsonl` as a behavioral pass, but has no public per-project
  one-pager in this repository. Do not use it as a named public marquee example until that evidence
  page exists.

## Unsupported marquee names

There is no public evidence in this repository for these as validated pyscriptc closures:

- openai SDK
- anthropic SDK
- Django

Do not name them in public launch copy as validated examples. A general statement that users can
try arbitrary Python programs is fine; naming them as evidence is not.

## Upstream outreach measurement shape

The small-binary numbers quoted in the upstream outreach drafts come from spike-time builds. They
are useful behavioral evidence, but they are not automatically measurements of the final
v0.13.2 self-contained onefile shape. Before any upstream issue or comment is sent, rebuild the
program with the exact release artifact, re-measure size, cold start, RSS and behavior in one run,
and replace the quoted cells if they move. This applies especially to buku, jc, litecli and yq,
whose quoted binaries are only 3.46-7.0 MB.
