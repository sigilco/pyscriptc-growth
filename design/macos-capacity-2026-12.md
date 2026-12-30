# macOS CI capacity after the shard migration

Date: 2026-12-28
Status: implemented in pyscriptc PR #2711; owner merge decision still needed

## Evidence

Issue #1946 moved the three full unit shards from `macos-26` to `ubuntu-24.04`. That fixed the
required shard bottleneck and concentrated the genuinely Darwin-specific coverage in the small
`macos-platform` lane. Two macOS jobs remain in each compiler-relevant PR generation:

1. `macos platform tests`
2. `mobile archives and link-checks (macos-26, android)` (despite the display name, the macOS cell
   skips Android and builds the Apple archives; Android runs in the Ubuntu cell)

On 2026-12-28 these two lanes repeatedly sat in the hosted-runner queue until GitHub cancelled them
before their first step. The cancellation appeared on #2705, #2706, #2708 and #2709. `ci-ok`
correctly treated the abandoned parents as failures. `rerun-failed-jobs` eventually made #2705 fully
green, so this is capacity starvation rather than a product failure, but the retry loop is manual and
each retry adds more demand to the same scarce pool.

## Decision options

| option | coverage effect | queue effect | cost/shape |
|---|---|---|---|
| combine both Apple-only responsibilities into one serial macOS job | none | halves concurrent macOS demand per PR | longer single-lane wall time, fewer runner slots |
| keep separate jobs but move them to an older macOS image | uncertain, depends on Xcode/SDK requirements | uncertain | may reduce queue pressure, may lose current-sdk coverage |
| make one lane informational or nightly | weakens PR coverage | halves demand | simplest, but hides regressions until later |
| status quo plus manual retries | none | no reduction | operationally expensive and nondeterministic |

Recommendation: combine the two Apple-only responsibilities into one serial macOS job. It preserves
coverage, follows the #1946 direction (spend scarce macOS capacity only where Darwin is required),
and halves the number of queued macOS jobs per PR. The separate Ubuntu Android cell should stay as
it is. PR #2711 implements exactly that shape. The closest same-day measurement makes the timeout
risk small: on #2713 the separate Darwin lane took 6.5 minutes and the Apple archive lane 2.4 minutes,
so the serial combined shape is about 9 minutes against the lane's 60-minute timeout.

A second operational fact fell out of the retry loop: the cancellations are not random mid-run runner
losses. On 2026-12-28 five Apple jobs across #2709, #2710 and #2711 were retried together; every one
sat queued for almost exactly 15 minutes and was then cancelled before its first step. Retrying several
PRs at once therefore recreates the starvation even when each individual PR is small. Until #2711 or an
equivalent lands, the retry policy is serial: rerun one Apple lane, wait for it to start or finish, then
retry the next.

A later same-evening serial retry strengthens that reading: #2709's Apple archive job `162008171443`
was the only Apple lane this session retried, yet it still sat queued from 20:16:53Z to 20:31:54Z
and was cancelled with zero steps. Even a single repository job can lose the capacity lottery during
the peak; reducing the number of queued jobs is still the right mitigation, but it is not a guarantee
that every individual lane acquires a runner. The next serial retry, `162017363508`, queued at
20:32:30Z, started at 20:42:33Z and completed successfully at 20:45:21Z, so a solitary retry can still
win the pool outside the worst peak. The following serial retry, #2714's `162025031502`, again queued
from 20:45:46Z to 21:00:47Z and was cancelled with zero steps, so success remains a lottery rather
than a stable post-peak window. #2710's `162034155334` then queued at 21:01:44Z, started at
21:11:46Z and completed successfully at 21:14:01Z. Serial retries do eventually clear lanes, but each
one can cost a 15-minute lottery ticket.

This is also a public GitHub-hosted-runner capacity pattern, not a repository-local defect. GitHub
[community discussion #211885](https://github.com/orgs/community/discussions/211885) and [actions/runner issue #4833](https://github.com/actions/runner/issues/4833) describe the same shape: macOS ARM64 jobs
sit queued for about 15 minutes, are cancelled before the first step, and report runner acquisition
failure during capacity peaks. Public answers in December 2026 say additional Mac capacity is planned
but not committed, so the repository-side mitigation remains reducing queued Apple jobs per PR.

- #2714 retry `162042864474` queued at 21:16:41Z, started at 21:21:43Z and succeeded at 21:23:25Z.
- #2716's initial macOS cells show why #2711 matters even with no competing PR: `macos-platform`
  `162055285918` queued 21:38:25Z to 21:53:26Z and `mobile-archives` `162055286826` queued
  21:38:26Z to 21:54:46Z, both cancelled with no runner assigned. Those two lanes are parallel by
  construction until #2711 lands, so a stacked compiler PR can recreate the starvation pattern on
  its own. The Linux mobile cell in the same matrix started in 78 seconds and passed.
- #2716's first serial retry of the mobile cell, `162072122761`, again queued the full cancellation
  window: 22:08:39Z to 22:23:40Z with no runner assigned. This was a solitary retry, so zero competing
  repository demand still did not guarantee placement during the peak window.
- #2716's second serial retry of the same mobile cell, `162083975377`, queued at 22:30:06Z, started
  at 22:40:10Z and succeeded at 22:42:49Z. The serial policy still clears lanes, but the timing remains
  a lottery rather than a queue-position guarantee.
- #2716's first serial retry of the Darwin lane, `162092271785`, queued 22:45:39Z to 23:00:40Z
  and was cancelled with no runner assigned. Even immediately after the mobile cell won placement,
  the second Apple responsibility did not inherit any queue advantage.
- #2716's second serial retry of the Darwin lane, `162102712173`, queued at 23:05:45Z, started
  at 23:15:48Z and succeeded at 23:23:00Z. With that, every Apple lane needed by #2716 is green;
  the cost was two zero-step mobile losses plus one zero-step Darwin loss before placement.
- #2717's first `macos-platform` lane, `162113071061`, was created at 23:25:46Z and cancelled
  with no runner at 23:40:47Z. The sibling mobile cell started within two seconds and passed, so
  this was another capacity abandonment rather than a product failure; one serial retry was opened.
- #2717's first serial retry of that lane, `162128677089`, likewise queued at 23:57:59Z and was
  cancelled with no runner at 00:12:59Z. Further immediate retries are paused: the lane is otherwise
  green, and the remaining red is GitHub hosted-runner scarcity rather than evidence about the patch.
- At 01:16Z the repository had zero queued workflow runs, so exactly one further serial retry was
  opened for #2717 (`162165900110`). This is a capacity-probing retry after the queue emptied, not
  a parallel retry loop.
- That capacity-probing retry worked: `162165900110` queued at 01:16:21Z, started at 01:26:25Z
  and succeeded at 01:33:46Z. #2717 is fully green including `ci-ok`; the earlier losses remain
  useful evidence because they were exact 15-minute zero-runner cancellations.


## 2026-12-29 macos-15 probe

The pull-request `macos-platform` lane on `macos-15` started and passed in PR #2741 while a same-hour `macos-26` lane in the row-train PR was cancelled before runner assignment. The macos-26 cancellations are therefore pool/queue starvation rather than a general absence of Apple runners. Merge #2741 before further Apple retries; otherwise a retry repeats the known zero-runner macos-26 shape.

Correction on pool shape: GitHub's hosted-runner table places `macos-latest`, `macos-15` and `macos-26` in the same arm64 standard-runner row, so the label change is not evidence of a separate hardware class. It is still useful operational hygiene (oldest sufficient image), but it is not sufficient capacity isolation. The durable repair is repository-level serialization of the Apple lane plus serial retry discipline. `macos-15-intel` is not a valid substitute while the embedded runtime lock only ships `macos-arm64`.
- #2742's first serialized-lane probe, `162766751956`, queued at 19:53:38Z and was cancelled with no runner at 20:09:52Z. This is the first zero-runner loss on the `macos-15` label after #2741, confirming the correction that the label change alone is not capacity isolation. The row train's refreshed lane was queued behind it and became the single Apple wait; no parallel retry was opened.
- 2026-12-30 01:10 UTC clarification: the job-level concurrency group admits only one running job and one pending waiter. With #2734 running and #2607 pending, the fresh #2721 Apple job `162940093189` was cancelled after nine seconds with zero steps. That is not a product failure and not runner scarcity: it is the concurrency group's second-waiter overflow. Retry such lanes only after the active Apple job completes and the first waiter starts.
- 2026-12-30 02:10 UTC: #2746's first serialized `macos-15` platform job `162959162369` was created at
  01:52:01Z, never started, and was cancelled at 02:10:34Z with zero steps. Unlike the nine-second
  waiter-overflow loss, this was ordinary runner-acquisition starvation after the serialized lane became
  the sole Apple waiter. No retry could be opened immediately because the same workflow's long zig lanes
  were still running; the correct retry point is when the workflow completes and `rerun-failed-jobs`
  recreates the Apple lane plus `ci-ok` together.
- The serial policy then cleared two lanes in a row: #2746's retry `162978691286` started at 02:34:29Z
  and succeeded, and #2721's retry `162979419377` started at 02:41:29Z and succeeded. Those successes do
  not remove the capacity problem; they show that a sole serialized waiter can still win the pool.
- 2026-12-30 03:16 UTC: #2734's serialized platform job `162990170564` was created at 03:00:41Z, never
  started, and was cancelled at 03:16:30Z with zero steps. This was another sole-waiter runner-acquisition
  loss, not a product signal. The correct retry point is when the same workflow's long zig lanes complete,
  so `rerun-failed-jobs` recreates the Apple lane plus `ci-ok` together.
- 2026-12-30 04:03 UTC: #2734's retry `163011158383` was created at 03:47:43Z as the sole serialized
  Apple waiter, never started, and was cancelled at 04:03:04Z with zero steps. This repeated the
  same runner-acquisition starvation shape on the next attempt. Because every substantive #2734 lane
  is green, the retry capacity is now better spent on #2724, the bottom of the dependent side chain.
