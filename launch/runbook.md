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

The v0.14 lanes are deliberately held so master stays at the rehearsed exact head. The prepared merge order after the rc freeze lifts is #2775 first, because both #2750 and #2753 hit the cold-cache host-libpython macOS timeout it fixes, then #2750, #2755 and the integrated #2753 head. #2769 is independent and fully green. Independent correctness lanes #2780, #2784, #2786, #2787, #2789, #2792, #2794, #2796, #2798, #2800, #2802, #2804, #2806, #2808 and #2810 are fully green; #2750 is now fully green too (43 passed, 0 failed) after the deterministic reverse-bridge consolidation. #2813 implements scalar builtin `format`, has the expected one-row TIR baseline regeneration, and is fully green. #2815 is stacked on #2780 for Unicode explicit/base-zero integer digits, with byte-oriented bytes parsing preserved; it is in fresh CI after the canonical two-row TIR regeneration and the D39 ledger closure. The format stack now continues #2813 -> #2818 -> #2821: #2818 rejects integer precision byte-exactly and #2821 fixes minus-sign/string-specifier validation byte-exactly. Non-product validation/CI lanes are #2775, #2776 and #2778; #2776 must land after #2784 with its iterator probe restored. Local integration branch `work/postfreeze-string-integration` previously included #2750/#2780/#2784/#2786/#2789/#2792/#2794/#2796/#2776/#2798/#2800/#2802/#2804/#2806/#2808/#2810/#2813 at head `02b672539`; the pre-format integration passes 156 focused cross-lane tests, the final head passes 38 focused format/async tests plus 16 protocol/format tests, and the final head is byte-exact for the scalar-format probe in MIR and direct lanes, all four reverse-bridge probes, the Unicode integer-base probe and the format sign/precision probes; focused integration reruns pass 42 format/int/async tests, 25 int/ABI tests and 26 format/int tests. Earlier integration evidence at `d252e9608` remains 214 focused tests plus 19 relevant probes byte-exact and 400/400 integration fuzz seeds. Separately, #2776 oracle evidence is now 8400/8400 contiguous seeds byte-exact across seeds 0-8399. The reverse-bridge lane is also clean under TSan and ASan+UBSan locally. That integration exposed two cross-lane test interactions, so #2780 no longer asserts the separate nullary `int()` fence and #2804 asserts only an unknown constructor keyword rather than the keyword slots owned by #2798. A fresh current-master integration of #2750/#2755/#2753 (`scratch/pool-facade-current`, head `8199b22d9`) passes 72 focused tests with 5 expected xfails, all three relevant probe lanes byte-exact, and a bundled force-island `pool_map` smoke. Generated support and compat artifacts were unioned then regenerated, never hand-merged; when a regenerated `compat.json` is merge-conflicted the history-preserving command needs `--previous` pointed at a valid pre-merge copy. Nightly `52852104037` is fully green on the exact release head, so umbrella issue #2758 is closed; the remaining performance follow-up stays in #2765/#2769. Project-board writes remain permission-blocked.

2026-12-31 post-freeze update: #2815, #2818 and #2821 are fully green but remain frozen in their dependency stacks. The extraction-driven bytearray lane now runs #2823 display, #2825 truthiness, #2827 list-copy, #2829 int-list extension, #2831 contiguous slice deletion, #2833 repetition, #2835 identity, #2837 int-list splice and #2839 live iteration. #2823, #2825, #2827, #2829, #2831, #2833, #2835, #2837 and #2839 are fully green; #2839 carries the full strict-MIR iterator proof at `961f8b1a7`. The local integration branch `work/postfreeze-string-integration` is at `7535ed580` and includes the whole lane through follow-on #2841 bytearray tuple construction and #2843 chained immutable memoryview bytes slices; both follow-on PRs are fully green, and #2843 now also carries the extracted CPython `test_int_memoryview` probe byte-exact in MIR and direct lanes. The branch itself passes 107 focused iterator/bytearray/ABI/borrow/MIR/census/coverage/fence tests, its formal probe emits 2 strict-MIR functions with no direct-path skips, and the iterator differential probe is byte-exact, and eight extracted CPython `test_bytes` cases now compile strictly and byte-match: `test_compare_bytes_to_bytearray`, `test_irepeat`, `test_irepeat_1char`, `test_iterator_length_hint`, `test_repeat_after_setslice`, `test_reverse`, `test_setslice_extend` and `test_setslice_trap`. The same integrated tree measures 150,321 compiler lines before the two follow-on lanes, just above the current 150k self-census ceiling, so the final merge wave needs an explicit ceiling update with the accumulated-line justification. The follow-on integration passes 69 focused bytes-slice/bytearray/iterator tests and byte-exact memoryview/tuple probes; it also byte-matches six extracted CPython `test_str` cases (`test_casefold`, `test_concatenation`, `test_constructor_keyword_args`, `test_isidentifier`, `test_printable_repr` and `test_utf8_decode_valid_sequences`) and three small extracted CPython `test_int` cases (`test_invalid_signs`, `test_issue31619` and `test_no_args`). Oracle validation covers 10400/10400 contiguous byte-exact seeds across seeds 0-10399, published on issue #2326.

2026-12-31 memoryview follow-on update: #2845 transient immutable memoryview split separators now also carries the extracted CPython split/rsplit probes and is fully green; #2850 chained immutable `bytearray(memoryview(bytes))` copies is fully green; #2854 transient immutable memoryview splice sources is fully green. All remain rc-frozen. The postfreeze integration branch is at `82728e9c1`, passes 56 focused bytes/bytearray/memoryview tests, and carries all three lanes after composing #2854 with the #2837 int-list splice logic. Oracle validation now covers 15200/15200 contiguous byte-exact seeds across seeds 0-15199, published on issue #2326. The broader corpus rescan added exactly two compile-clean extracted probes to frozen lanes: #2843 carries `test_int/test_int_memoryview` and #2813 carries `test_format/test_g_format_has_no_trailing_zeros`; both byte-match in MIR and direct lanes. Corpus rescans on the same integration add no new full `test_bytes` or `test_str` extraction wins: the valid `test_setslice` prefix now compiles strictly and byte-matches only in the composed postfreeze tree, while the full case still compile-drops on the checker union artifact in its deliberate negative-test loop rather than a newly proven lowering gap. The generated nightly snapshots #2846/#2847 are reviewed as safe postfreeze data lanes: #2846 refreshes only the receipt metadata to `3adfea00a`; #2847 has exactly two fence-to-pass outcome changes (`lang.MatchClass.function` and `lang.MatchClass.method`) and zero pass-to-fence regressions. Nightly issue #2848 is partly root-caused: the scaling row was endpoint-noise methodology rather than a product regression, fixed by fully green but frozen #2852, while controlled reference-era-versus-master adjudication shows the file-I/O baseline rows are dominated by startup/cross-host noise rather than fresh product regressions. `ssl-const` is a real ARC regression of the same shape as `sys-const`: actual #2769 codegen removes the per-loop count/retain/release sequence and improves the same-host median from 1.309 ms to 0.782 ms.

2026-12-31 mutable scalar-conversion update: #2856 immutable `float(bytes)` is fully green but rc-frozen; stacked #2858 implements mutable `float(bytearray)`, is registered behind it in stack #2859, and has 35 green lanes with only unit shard 3 plus the two long zig lanes pending. Independent #2861 implements one-argument `int(bytearray)` and is in CI after local validation of 28 focused/support/census tests, strict direct lowering, MIR leaf admission and byte-exact direct/MIR probes. The postfreeze integration branch now carries #2861 at `a3fd32555`; the composed tree passes 18 focused int/float constructor tests, 7 support/census tests, and byte-exact direct/MIR probes for both mutable scalar constructors. That tree measures 150,507 compiler lines, so the integration now carries the explicit 151k census-ceiling update required by the final merge wave. Composition with the memoryview lanes also makes the extracted CPython `test_float_memoryview` probe compile and byte-match in both direct and MIR lanes; the targeted test-float extraction filter keeps 8 byte-exact probes, while test-int still keeps the same 4 already-known probes. Oracle validation now covers 15600/15600 contiguous byte-exact seeds across seeds 0-15599.

2026-12-31 bytes-memoryview update: #2863 implements chained immutable `bytes(memoryview(bytes))` copies and is stacked behind #2850 in stack #2864, with strict direct validation byte-exact for content, nonempty-copy identity, empty-source identity and evaluation count; it is in CI and rc-frozen. The postfreeze integration branch carries it at `2efe05c26`; the composed tree passes 46 focused bytearray/memoryview tests and the new probe byte-matches in direct and MIR lanes. Oracle validation is now published as 16000/16000 contiguous byte-exact seeds across seeds 0-15999.

2026-12-31 int-memoryview update: #2866 implements chained immutable `int(memoryview(bytes))` conversions and is stacked behind #2863 in stack #2864, with strict direct validation byte-exact for signs, separators, ASCII byte whitespace, invalid literals, empty input and source evaluation order; it is in CI and rc-frozen. The postfreeze integration branch carries it at `6a600faed`; the composed tree passes 64 focused int/bytes/bytearray/memoryview tests and the new probe byte-matches in direct and MIR lanes. #2858 is fully green, #2861 is failure-free with one zig lane pending, and #2863 is failure-free with unit/zig lanes pending. Oracle validation is now published as 16400/16400 contiguous byte-exact seeds across seeds 0-16399.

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
