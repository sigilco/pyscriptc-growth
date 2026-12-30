# Launch runbook — pyscriptc public launch

Status: GREENLIT by owner 2026-12-25 ("proceed with your recommendation do it end to end").
Target launch day: **Tuesday 2026-01-06** (first full attention week of January; the
Christmas-New-Year dead zone is terrible for Show HN velocity, and GitHub Trending rewards
concentration — one day, everything at once).

## The story (honest frame, adversarially reviewed)

Lead: "PyInstaller without the unpacking tax." One file, same CPython semantics, no per-launch
tempdir extraction, faster warm starts — supported by a public corpus where 97 distinct projects
were assessed and 77 reached behavioral-validation verdicts. Size, RSS and first-run cold results are reported exactly as measured, including the
honest losses. The native-subset compiler is the roadmap upside, mentioned honestly, never the headline.

Proof hierarchy, strongest first:
1. The corpus: 97 distinct projects assessed, 77 behavioral-validation verdicts, methodology fully
   public in this repo.
2. The head-to-head table: pyscriptc vs PyInstaller on 3 reference apps (size, first-run cold,
   warm start, RSS) — measured, not asserted. SEE comparison-methodology.md — MUST exist before launch.
3. Marquee conversions with self-contained evidence: yt-dlp bit-identical media downloads,
   sqlite-utils stateful sqlite behavior, and ssh-audit live network output. Framework and SDK
   examples stay out of the marquee claim unless they meet the evidence boundary in
   `design/marquee-evidence-2026-12.md`.

## Workstreams and owners

| # | workstream | artifact | owner | due |
|---|---|---|---|---|
| 1 | PyInstaller head-to-head benchmark | comparison table + raw data, in this repo | main thread | 12-29 |
| 2 | GitHub Action (`uses:` one-liner) | action.yml in sigilco/pyscriptc + docs | main thread | 12-30 |
| 3 | Homebrew formula | org tap repo pattern | main thread | 12-30 |
| 4 | mise/aqua registry entries | registry PRs or local plugin docs | main thread | 01-02 |
| 5 | fence-stats.json backfill | honest corpus stats | main thread | 12-29 |
| 6 | Upstream respectful issues (5-10) | issues linking showcase artifacts | main thread, owner reviews first one before sending | 01-02 |
| 7 | Launch content | show-hn-draft.md, devto-article-draft.md — owner edits/approves | this side chat drafts, owner final voice | 01-04 |
| 8 | Release hygiene | v0.13.x readme quickstart verified cold on a clean machine; pyscriptc.dev landing matches the story | main thread | 01-05 |
| 9 | `.gitattributes` linguist fix | repo trends as Python | main thread | 12-29 |

## Status at 2026-12-28

| # | state |
|---|---|
| 1 | done for exact final master `1039d876a`; artifacts in `comparison-table.md` and `comparison-raw.json`, with copy mechanically refreshed by `launch/bench/refresh_comparison_copy.py` |
| 2 | action source exists in `sigilco/pyscriptc`; declared-dependency dogfood targets are prepared and pre-release-compiled here, final Action matrix validation waits for the v0.13.2 tag. Known polish gap: the Action still calls deprecated `compile`. A pyproject program directory can use `build --program`, but that is not byte-identical to the current auto-detected `compile DIR` shape (the island program flag changes), so this needs an explicit v0.14 CLI decision rather than a mechanical spelling swap |
| 3 | tap formula and checksum bump script exist; running the bump waits for the release tag. Live Linuxbrew verification found and fixed two install-path issues: Homebrew 7 needs `brew trust sigilco/tap`, and the formula now refuses glibc older than 2.38 with a PyPI-wheel message instead of installing a non-runnable binary. The published Linux x86-64 binary itself prints `pyscriptc 0.13.1` correctly inside a clean `ubuntu:24.04` container |
| 4 | mise verified working through `github:sigilco/pyscriptc` with no registry PR; aqua entry remains prepared but unsent by design |
| 5 | done; `metrics/fence-stats.json` is the public corpus-stats artifact |
| 6 | first-wave plan plus six owner-review drafts prepared (ssh-audit, sqlite-utils, buku, jc, litecli, yq); all linked public evidence pages and the temporary ssh-audit showcase artifact return HTTP 200. Nothing sent before owner review |
| 7 | Show HN, full longform, r/Python and social-thread drafts exist with corrected corpus counts and the marquee evidence boundary applied (`design/marquee-evidence-2026-12.md`); the final 15-second yt-dlp demo clip exists at `launch/media/yt-dlp-demo-v0.13.2.mp4` (plus webp), regenerated from the exact `1039d876a` measurement. Owner voice/edit pass is still required |
| 8 | quickstart verification is automated by `launch/bench/verify_quickstart.sh` and passes on exact final master `1039d876a`; landing measurement copy is merged through pyscriptc PR #2633 and final refresh #2748, with owner review of the final public page still required |
| 9 | verified as a no-op: the GitHub language endpoint already reports Python as the dominant language by a wide margin, so no `.gitattributes` PR is needed |

## Owner critical path

1. The exact release head is now `1039d876aa0ee288d9bbbe55edb4b17f9fe13aaa` after the launch-blocking static-musl fix (#2762) and non-product validation/CI lanes (#2759/#2760/#2763). Replacement rehearsal `52795957916`, master CI `52795175378`, release-bundle checksum verification and the offline clean-container smoke are all green on that exact head. Quickstart, comparison evidence, launch copy and the final demo clip are already refreshed on `1039d876a`.
2. Configure `RELEASE_TOKEN` or plan to push the rc tag manually; without that owner action the rc cannot be cut. Dry-run-only `cut-release` run `52805491739` passed the exact-head rc bar for `0.13.2rc1` / tag `v0.13.2-rc.1` (`rc count`, `perf smoke`, and `rehearsal` all pass), created no branch/PR/tag, and confirmed `HAVE_RELEASE_TOKEN=false`.
3. Cut `v0.13.2-rc.1`, verify the produced artifact shape with `python3 launch/bench/verify_release_assets.py v0.13.2-rc.1`, then cut stable v0.13.2 and rerun the verifier against the stable tag.
4. Review the final landing page and the first upstream issue before anything public goes out.
5. After the GitHub release assets exist, run `scripts/bump-pyscriptc 0.13.2` in `homebrew-tap`, test the formula, and push it. The bump script was validated against the published v0.13.1 asset set on 2026-12-28: it found all four required binaries and left the already-current formula unchanged.

## Post-rc implementation state (no owner action needed)

The v0.14 lanes are deliberately held so master stays at the rehearsed exact head. The prepared merge order after the rc freeze lifts is pyscriptc PR #2750, then #2755, then the integrated #2753 head; the combined tree has already passed targeted async/pool/packaging tests and all three relevant differential probes. #2755 is fully green on its pre-freeze head, and #2750 has now been locally merged onto current master with its 11 focused tests passing. The first widened oracle-fuzz lane merged as #2760; the object/generator widening is PR #2764, validated locally at 400/400 byte-exact seeds and held behind the same rc freeze.

## Launch day timeline (all times CET)

- 07:00 — final checks: quickstart cold-run, action works from a fresh repo, showcase release links alive, `python3 launch/check_launch_copy.py` green
- 08:00 — Show HN posted (owner's account — a founder-posted Show HN massively outperforms)
- 08:05 — dev.to article live (canonical link to repo)
- 08:10 — r/Python post: the dataset angle, not the product pitch
- 08:15 — X/Bluesky/Mastodon thread with the 15-second demo clip (compile yt-dlp, run single file)
- rest of day — owner answers every HN comment within the hour; nothing converts like author-in-thread
- 20:00 — measure: stars velocity, pip downloads, release asset downloads, HN position

## Hard rules

- No launch before workstreams 1-3 exist. A visitor who can't act in 10 minutes is lost.
- Every public number traceable to a reproducible artifact in this repo. No rounding up.
- Island framing discipline: "single-file repackaging with identical interpreter semantics, plus
  a native-compile subset in active development" — never "compiles Python to native" unqualified.
- One day, one push. No trickle.
