# socialscan — cli-surface pass, live-workflow divergence flagged

**Verdict**: cli-surface pass — `--help` correct. Live network workflow DIVERGES: oracle completes
the async query batch gracefully (even when rate-limited), the binary dies mid-workflow with
rc=141 (SIGPIPE) after partial tqdm output. First island-lane async-workflow divergence instance
in the corpus — unresolved within timebox; candidate for the async correctness probe list.
tqdm-in-closure makes #2515 adjacency plausible but unproven.

Vendor notes: dual-mode C extensions deleted pure (multidict/frozenlist/propcache .so removal —
fallbacks activate correctly, imports fine); #2509 route-around applied for `socialscan.__main__`.
