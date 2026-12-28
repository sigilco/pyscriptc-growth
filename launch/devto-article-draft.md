# dev.to / blog long-form draft: "We ran 97 real Python projects through a compiler; 77 matched CPython on the tested surface"

Structure (1500-2000 words, evidence-dense, zero hype):

## 1. The question
Every Python packager promises your program still works. Nobody publishes the diff. We built an
oracle harness: compile the program, run both the binary and CPython against the same inputs,
byte-compare stdout, stderr and exit codes. Include failure paths, because that is where
reimplementations cheat.

## 2. The corpus
How the 1200-project candidate list was built (GitHub topic search), what got honestly skipped
and why (dead upstreams, native-extension-only deps, non-CLI libraries), what the spike funnel produced.
The funnel table: queued → spiked → behavioral pass / runtime-fenced / blocked-on-compiler.

## 3. What the numbers look like
The conversion table with real artifacts: yt-dlp bit-identical downloads, sqlite-utils byte-exact rows and schema,
fastapi 422s matching. Size/cold-start table. Everything reproducible; each spike has a one-pager.

## 4. Where it breaks (the honest section)
The fence taxonomy with frequencies: dynamic plugin loading, process-model machinery (ansible's
worker forks), the finder precedence artifacts. This section is the credibility engine. Readers
believe the successes because the failures are specific.

## 5. How the two lanes work
Island: embedded CPython, semantics identical by construction, single-file no-unpack.
Native: typed-subset compilation, where it is today, why memory management architecture mattered.

## 6. Try it
pip install pyscriptc, the verified quickstart, the Action for CI.
Link-out: growth repo corpus, comparison methodology, limitations page.

Voice notes: first person plural, measured, no exclamation marks. Every number links to evidence.
