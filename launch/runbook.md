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
| 1 | done for master `e6e48403`; artifacts in `comparison-table.md` and `comparison-raw.json` |
| 2 | action source exists in `sigilco/pyscriptc`; declared-dependency dogfood targets are prepared and pre-release-compiled here, final Action matrix validation waits for the v0.13.2 tag. Known polish gap: the Action still calls deprecated `compile`. A pyproject program directory can use `build --program`, but that is not byte-identical to the current auto-detected `compile DIR` shape (the island program flag changes), so this needs an explicit v0.14 CLI decision rather than a mechanical spelling swap |
| 3 | tap formula and checksum bump script exist; running the bump waits for the release tag. Live Linuxbrew verification found and fixed two install-path issues: Homebrew 7 needs `brew trust sigilco/tap`, and the formula now refuses glibc older than 2.38 with a PyPI-wheel message instead of installing a non-runnable binary. The published Linux x86-64 binary itself prints `pyscriptc 0.13.1` correctly inside a clean `ubuntu:24.04` container |
| 4 | mise verified working through `github:sigilco/pyscriptc` with no registry PR; aqua entry remains prepared but unsent by design |
| 5 | done; `metrics/fence-stats.json` is the public corpus-stats artifact |
| 6 | first-wave plan plus six owner-review drafts prepared (ssh-audit, sqlite-utils, buku, jc, litecli, yq); all linked public evidence pages and the temporary ssh-audit showcase artifact return HTTP 200. Nothing sent before owner review |
| 7 | Show HN, full longform, r/Python and social-thread drafts exist with corrected corpus counts and the marquee evidence boundary applied (`design/marquee-evidence-2026-12.md`); a 15-second yt-dlp demo clip draft also exists at `launch/media/yt-dlp-demo-draft.mp4` with its parameterized generator at `launch/bench/make_demo_clip_draft.py`. Owner voice/edit pass and regeneration against the final v0.13.2 artifact are still required. Final regeneration shape: `python3 launch/bench/make_demo_clip_draft.py --comparison-json <final comparison raw> --artifact-label <final onefile name> --version-output <final yt-dlp version output> --output-prefix yt-dlp-demo-v0.13.2 --final` (repeat `--compile-line` when the final CLI spelling is known) |
| 8 | quickstart and exact-commit rehearsal are green through `e6e48403` (`52199470123`); landing update is in pyscriptc PR #2633, with its comparison copy refreshed to the exact `e6e48403` measurements, the corpus count corrected to 97 assessed / 77 behavioral-validation verdicts, and desktop/mobile renders verified |
| 9 | verified as a no-op: the GitHub language endpoint already reports Python as the dominant language by a wide margin, so no `.gitattributes` PR is needed |

## Owner critical path

1. Decide the merge train before cutting. As of 2026-12-28, 35 non-stacked pyscriptc PRs remain green and individually mergeable on the latest check runs. #2667 is already merged to unblock browser wasm users, so `0db088ef` is no longer current master and the exact rehearsal parent must be chosen after the merge decision. The conflict/order assessment is `launch/merge-train.md`.
2. Decide whether pyscriptc PR #2652 joins v0.13.2. It is launch-scope adoption correctness, but including it requires the full refresh loop again.
3. Decide whether the consumer-reported patch cluster joins v0.13.2: #2681 (wasm memory retention), #2682 (numeric-loop lowering), #2683 (rfind scan), #2684 (wasm binding ABI/stripped reactor), #2685 (ranged affix/object reverse) and #2686 (`object | None`). All six are green; including any of them requires the same quickstart/benchmark/exact-rehearsal refresh. Their consumer-first integration order and sole census intervention are recorded in `launch/merge-train.md`. Fully-green #2663 is the separate small CLI discoverability repair for the consumer-reported wasm artifact confusion.
4. Decide whether the follow-up consumer-performance tail joins the same train: #2704 (reverse Unicode walks, green), #2705 (wasm ownership root-set skip, fully green including `ci-ok` after the capacity rerun), #2706 (slice scan seeding, fully green including `ci-ok` after the capacity rerun), #2707 (allocation-free slice comparisons, fully green including `ci-ok`) and the #2715 numeric list-access stack (#2682, then fully-green #2714 scalar writes, then #2716 spare-capacity scalar appends). `launch/merge-train.md` records their order and the measured combined-tree evidence. #2708 is a separate fully-green correctness candidate for slice evaluation order, not part of the #2677 performance cluster.
5. Decide whether #2711 joins before the next implementation batch. It is not release content, but it keeps the same Apple coverage while halving the number of scarce macOS jobs each PR queues.
6. Decide whether #2709, #2710 and #2717 join before the next rc. #2709 is fully green and pins, repairs and verifies the GitHub draft-release tag for #2273; #2710 is also fully green and makes the bench workflow wait for that draft instead of dropping the bench assets during the same-tag race; #2717 is fully green and fixes the duplicate runtime rows in the checksum manifest. #2709 and #2710 have one mechanical shared-test-helper conflict; the validated resolution keeps #2710's generic helper and passes `RELEASE_YML` in the #2709 test. With that resolution all three merge cleanly and pass 12/12 release-step tests.
7. Configure `RELEASE_TOKEN` or plan to push the rc tag manually; the exact-commit rehearsal for `e6e48403` is green, and any later merge still requires the same rehearsal refresh.
8. Cut `v0.13.2-rc.1`, verify the produced artifact shape with `python3 launch/bench/verify_release_assets.py v0.13.2-rc.1`, then cut stable v0.13.2 and rerun the verifier against the stable tag.
9. Review the landing-page PR and the first upstream issue before anything public goes out.
10. After the GitHub release assets exist, run `scripts/bump-pyscriptc 0.13.2` in `homebrew-tap`, test the formula, and push it. The bump script was validated against the published v0.13.1 asset set on 2026-12-28: it found all four required binaries and left the already-current formula unchanged.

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
