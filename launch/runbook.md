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
| 1 | done on product-identical master `1039d876a`; artifacts in `comparison-table.md` and `comparison-raw.json`, with copy mechanically refreshed by `launch/bench/refresh_comparison_copy.py`. The final head `0d83649e` differs only in `ARCHITECTURE.md`, `docs/reference/cli.md`, `scripts/differential_fuzz.py` and `tests/test_differential_fuzz.py` |
| 2 | action source exists in `sigilco/pyscriptc`; declared-dependency dogfood targets are prepared and pre-release-compiled here, final Action matrix validation waits for the v0.13.2 tag. Known polish gap: the Action still calls deprecated `compile`. A pyproject program directory can use `build --program`, but that is not byte-identical to the current auto-detected `compile DIR` shape (the island program flag changes), so this needs an explicit v0.14 CLI decision rather than a mechanical spelling swap |
| 3 | tap formula and checksum bump script exist; running the bump waits for the release tag. Live Linuxbrew verification found and fixed two install-path issues: Homebrew 7 needs `brew trust sigilco/tap`, and the formula now refuses glibc older than 2.38 with a PyPI-wheel message instead of installing a non-runnable binary. The published Linux x86-64 binary itself prints `pyscriptc 0.13.1` correctly inside a clean `ubuntu:24.04` container |
| 4 | mise verified working through `github:sigilco/pyscriptc` with no registry PR; aqua entry remains prepared but unsent by design |
| 5 | done; `metrics/fence-stats.json` is the public corpus-stats artifact |
| 6 | first-wave plan plus six owner-review drafts prepared (ssh-audit, sqlite-utils, buku, jc, litecli, yq); all linked public evidence pages and the temporary ssh-audit showcase artifact return HTTP 200. Nothing sent before owner review |
| 7 | Show HN, full longform, r/Python and social-thread drafts exist with corrected corpus counts and the marquee evidence boundary applied (`design/marquee-evidence-2026-12.md`); the final 15-second yt-dlp demo clip exists at `launch/media/yt-dlp-demo-v0.13.2.mp4` (plus webp), regenerated from the product-identical `1039d876a` measurement. Owner voice/edit pass is still required |
| 8 | quickstart verification is automated by `launch/bench/verify_quickstart.sh` and passes on product-identical master `1039d876a`; landing measurement copy is merged through pyscriptc PR #2633 and final refresh #2748, with owner review of the final public page still required |
| 9 | verified as a no-op: the GitHub language endpoint already reports Python as the dominant language by a wide margin, so no `.gitattributes` PR is needed |

## Owner critical path

1. The fully rehearsed release head is `3adfea00aeb1f0fbf35469f7e53a978b4a46d0b9`: exact rehearsal `52844323225`, release-bundle checksum verification, the offline clean-container force-island smoke and final master CI `52844252507` are all green on that exact head. The downloaded release bundle passes all 8 `sha256sum -c` rows; in a networkless `ubuntu:24.04` container its Linux compiler plus the exact runtime pack compiled a fractions island program, and the relocatable output printed `release island 11/12` with exit 0 and empty stderr under `env -i`. Quickstart, comparison evidence, launch copy and the final demo clip were refreshed on product-identical `1039d876a`; none of the post-`1039d876a` deltas through `3adfea00a` touches the measured product surface.
2. Configure `RELEASE_TOKEN` or plan to push the rc tag manually; without that owner action the rc cannot be cut. Dry-run-only `cut-release` run `52851450239` passed the exact-head rc bar for `0.13.2rc1` / tag `v0.13.2-rc.1` (`BAR_PASSED=true`, including perf smoke), created no branch/PR/tag, and confirmed `HAVE_RELEASE_TOKEN=false`.
3. Cut `v0.13.2-rc.1`, verify the produced artifact shape with `python3 launch/bench/verify_release_assets.py v0.13.2-rc.1`, then cut stable v0.13.2 and rerun the verifier against the stable tag.
4. Review the final landing page and the first upstream issue before anything public goes out.
5. After the GitHub release assets exist, run `scripts/bump-pyscriptc 0.13.2` in `homebrew-tap`, test the formula, and push it. The bump script was validated against the published v0.13.1 asset set on 2026-12-28: it found all four required binaries and left the already-current formula unchanged.

## Post-rc implementation state (no owner action needed)

The v0.14 lanes are deliberately held so master stays at the rehearsed exact head. The prepared merge order after the rc freeze lifts is #2775 first, because both #2750 and #2753 hit the cold-cache host-libpython macOS timeout it fixes, then #2750, #2755 and the integrated #2753 head. #2769 is independent and fully green (43 passed, 0 failed). The combined #2750/#2755/#2753/#2769 tree has passed 34 focused tests plus 5 expected xfails, and all four relevant differential probes (`pool_map`, `island_compat_surface`, `asyncio_reverse_bridge_deterministic`, `arc_immortal_strings`) byte-match CPython. Additional independent post-freeze correctness lanes are #2780 (`int(text, 0)` base inference, fully green), #2784 (iterator identity, fully green), #2786 (operator boolean helper aliases, fully green), #2787 (Windows arm64 island DLL loading plus restoration of the always-compiles default, fully green), #2789 (`bytes(bytes)` copy construction, fully green) and #2792 (None string/bytes scan and affix bounds, fully green), plus #2794 (bounded tuple affixes, fully green) and #2796 (`str.replace` count keyword, strict MIR/direct plus the extracted CPython probe byte-exact; CI green so far). #2798 adds the extracted `str` constructor keyword slots, with strict MIR/direct differential probes and the extracted CPython probe byte-exact before CI. Non-product validation/CI lanes are #2776 and #2778 beyond the prerequisite #2775; #2778 is fully green, while #2776 has widened extraction evidence (67/67 CPython corpus probes and 3200/3200 fuzz seeds byte-exact) and must land after #2784 with its iterator probe restored. Nightly `52852104037` is fully green on the exact release head, so umbrella issue #2758 is closed; the remaining performance follow-up stays in #2765/#2769. The widened oracle-fuzz lanes #2760 and #2764 are already merged. A pairwise merge-tree scan of the twelve prepared product lanes found seven textual conflict pairs, now de-risked by local integration branch `work/postfreeze-string-integration` at `379ef424b`: it merges current master with #2780, #2784, #2786, #2789, #2792, #2794, #2796, #2776 and #2798, regenerates the compat artifacts rather than hand-merging them, intentionally keeps the stale `test_pylong_str_to_int` removal while restoring `test_iter_idempotency`, passes 112 focused tests plus the 12-test constructor/string/compat integration selection, all eight new differential probes byte-match, the new corpus extraction probes byte-match, the first 400 integrated oracle-fuzz seeds remain byte-exact with zero fences/errors, `test_iter_idempotency` remains byte-exact, and a strict tuple-affix plus None-bound interaction case is byte-exact in both MIR and direct lanes. Generated compat artifacts should still be regenerated rather than hand-merged during the real post-freeze rebases.

The two non-product release-infrastructure fixes are merged: PR #2772 fixed the prerelease `cut-release` tag spelling, and PR #2773 fixed the Apple concurrency group's older-queued-job cancellation with the documented `queue: max` FIFO shape. PR #2778 is prepared post-freeze hardening that would move the macOS runtime-pack packaging step off the Apple runner pool, but it was not needed for the successful `3adfea00a` rehearsal and remains unmerged to preserve the exact release head.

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
