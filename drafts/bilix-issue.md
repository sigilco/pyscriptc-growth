# DRAFT — issue for HFrost0/bilix — NOT YET POSTED, awaiting owner go

**Title**: Single-file binary builds of bilix — interest in upstreaming the packaging?

---

Hi — first, thanks for bilix. I've been validating a python application packager
([pyscriptc](https://github.com/sigilco/pyscriptc)) against real-world CLIs, and bilix was one of
the clean conversions in the corpus. Opening this because of your tracker, not despite it:
[#165](https://github.com/HFrost0/bilix/issues/165) and the homebrew-install requests show users
already want bilix without the python-install dance, and the homebrew python-dependency builds are
fragile in exactly the way single-file binaries sidestep.

**What this is, honestly**: the tool embeds a stock CPython runtime plus bilix's own sources into
one file. It is same-interpreter packaging — bilix's python executes on CPython semantics exactly
as written; nothing is native-compiled. The win is distribution: no python, no pip, no venv on the
target machine.

**Measured** (linux x86-64, pip venv oracle, best-of-4):
- single file: 25.4MB vs 53MB venv
- full `--help` output byte-exact vs `pip install bilix` — the complete bilingual rich-rendered
  surface, boxes and padding identical
- download-validated binary: [showcase release](https://github.com/sigilco/pyscriptc-growth/releases/tag/showcase-v0.1)
  (the exact file attached there is what I tested)

Validation writeup + exact vendor steps: https://github.com/sigilco/pyscriptc-growth/tree/main/spikes/bilix
The only touches your tree needed: two trivial packaging-mechanics shims (namespace `__init__`
files and one unicode-data filename pattern), both documented in the writeup.

**The question**: would you be interested in this as a PR — e.g. a small release workflow that
attaches single-file binaries to your GitHub releases? Totally fine if not — either way, no
follow-ups from me beyond this issue.

One honest caveat: this is linux x86-64 evidence. The compiler targets macOS and Windows as well,
but I have only validated the linux artifact end-to-end, and I'd want the macos/windows legs
proven in CI before anyone ships them to users.

---

## Pre-post checklist

- [x] artifact live + download-verified (showcase-v0.1)
- [x] numbers reproduced from the validated binary
- [x] distribution pain evidenced in their own tracker (#165 + homebrew requests)
- [x] same-interpreter disclosure in the first paragraph
- [x] one-issue-ever commitment explicit
- [ ] owner go
