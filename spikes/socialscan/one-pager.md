# socialscan — cli-surface pass, live-workflow divergence flagged

**Verdict**: cli-surface pass — `--help` correct. Live network workflow DIVERGES: oracle completes
the async query batch gracefully (even when rate-limited), the binary dies mid-workflow with
rc=141 (SIGPIPE) after partial tqdm output. ROOT-CAUSED post-spike: the island binary did not ignore SIGPIPE, so any write into a
closed pipe killed the process (rc 141) where CPython exits 1 with BrokenPipeError. Fixed in
the emulation PR (signal(SIGPIPE, SIG_IGN) at boot); the async workflow itself was never
suspect. `binary | head` fatality affected every island binary — the widest-blast-radius
fidelity bug the queue has surfaced.

Vendor notes: dual-mode C extensions deleted pure (multidict/frozenlist/propcache .so removal —
fallbacks activate correctly, imports fine); #2509 route-around applied for `socialscan.__main__`.
