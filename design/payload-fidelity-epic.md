# the payload-fidelity epic - design draft

synthesized from the growth-loop evidence (18 spikes, 13+ behavioral passes,
systematic capability probes). this is the growth program's recommended first
post-pause epic, ahead of extension execution and PS2002 breadth. status: draft
for owner review, not implementation.

## the thesis

the island lane is load-bearing: execution semantics for single-process python
are essentially complete (threading, sqlite, async, subprocess, exec - all
byte-exact, see metrics/island-capability-matrix.md). every remaining hole is a
payload artifact problem: the binary carries the closure's byte-compiled CODE
but not its non-code artifacts or the runtime conventions real applications
expect. one epic closes essentially every runtime fence the program has found.

## the artifact inventory

five artifact classes, each with measured casualties:

1. **dist-info metadata** (#2508). the dominant version-reading idiom
   (`importlib.metadata.version("x")`) resolves against the compile-time source
   tree. binaries work in the build directory and break when relocated - watson
   relocated dies with 'No package metadata was found for td-watson'. the
   console-script ecosystem reads versions this way nearly universally.
   design shape: carry dist-info METADATA/entry_points.txt in the payload and
   teach the island's importlib.metadata to resolve them (a meta-path hook or
   a payload-relative fast-path in the embedded interpreter startup).

2. **package data resources** (certifi, virtualenv seed wheels (the whole env-management class), dotdrop banner). importlib.resources
   anchor resolution fails with 'Can't open orphan path' because payload
   modules carry no filesystem anchor. startup-critical, not degrading:
   certifi resolves cacert.pem eagerly enough to wall the entire requests/httpx
   ecosystem; dotdrop reads its own banner before any command logic.
   design shape: payload files get real (extracted or virtual) paths. two
   candidate mechanics: (a) extract-on-first-run to a cache dir keyed by
   payload hash - the pyinstaller shape; (b) a virtual archive reader
   implementing importlib.resources.abc - no filesystem writes, but resources
   must be opened as streams, and anything passing paths to C libraries
   (certifi's openssl consumers!) needs extraction anyway. (a) is the honest
   general answer; (b) covers the pure-python reading majority.

3. **package `__main__.py` entry idiom** (#2509). discovery refuses
   `pkg/__main__.py` as importable, breaking `pkg.__main__:main` console
   scripts - the dominant entry shape in the CLI ecosystem. spike workaround
   is vendor-time copying to a real module name, which is fine for spiking
   but not a product answer.
   design shape: discovery treats pkg/__main__.py as importable under the
   synthesized name `pkg.__main__` (which is exactly how python itself
   imports it for `python -m pkg`).

4. **argv[0] fidelity** (#2512). the island seeds argv[0] from the program
   directory name instead of the invocation name. cosmetic for argparse,
   semantic for multicall-dispatch binaries.
   design shape: seed argv[0] from the actual process argv[0] - one line of
   runtime plumbing, no design question.

5. **multiprocessing re-exec** (#2515). sys.executable re-execs the binary
   with `-c resource_tracker` / spawn-bootstrap argv and nothing intercepts
   it - hang or fork-bomb. the frozen-binary freeze-support problem, solved
   in pyinstaller by argv-shape interception before program entry.
   design shape: the binary's entry trampoline inspects argv before dispatch:
   `-c` payloads matching the multiprocessing bootstrap shapes execute inside
   the embedded interpreter instead of the program entry. plus
   `multiprocessing.freeze_support()` semantics for the spawn methods.
   honest scope note: fork mode may work trivially (the runtime is already
   in-process); spawn mode needs the full re-exec protocol.

## what the epic is not

- not extension execution (#2510): compiled extension modules are a separate
  epic with linker/loader questions, not payload-shape questions.
- not the compile-plane bracket (#2514/PS1001/#2516): those prevent binaries
  from existing; this epic governs what existing binaries can do. ordering
  note: the compile-plane gates arguably come first in queue-unblocking terms
  (they gate more of the modern cohort), but they are harder and less
  self-contained. this epic is the highest certain ROI.

## acceptance evidence already in hand

the spike corpus is the test suite: watson-relocated, dotdrop-any-command,
youtube-transcript-api-startup, tqdm-any-pipe are ready-made repro cases that
turn green as each artifact class lands. fence-stats.json quantifies blast
radius per class for sequencing within the epic.


## importlib.resources root-caused to a small runtime item (2026-12-25)

minimal certifi probe: the staged files are present, the module spec is nearly perfect (`__file__`, `spec.origin`, `submodule_search_locations` all correct staged paths), yet `certifi.where()` dies orphan-path. mechanism traced through importlib/resources/_adapters.py: `files()` builds `CompatibilityFiles.SpecPath(spec, reader)` where `reader = spec.loader.get_resource_reader(spec.name)`; the island's `_PsLoader` has no `get_resource_reader`, so reader is None and every joinpath degrades to OrphanPath - the literal "can't open orphan path" wall.

the fix is small and precise: implement `_PsLoader.get_resource_reader` returning a `importlib.readers.FileReader` over the module's staged package directory. the loader already knows the real paths - it sets origin correctly - so this is tens of lines of runtime-plane work, no compiler analysis changes. expected cascade: certifi (the whole requests/httpx ecosystem), virtualenv seed-wheel reads (the whole env-management class), mnamer/gtts startup fences all clear at once. this is now the single highest-precision item in the epic and plausibly the highest value-per-line fix in the program.

## landed: the reader fix merged as PR #2520 (2026-12-25, v0.14.0)

exactly the predicted shape: 14 lines in the payload bootstrap template, `_PsLoader.get_resource_reader` answering `FileReader` over the staged directory. validated end-to-end beyond the probes: certifi.where() resolves and the full 223646-byte CA bundle reads byte-correct through both direct open and `importlib.resources.files()`; a tox binary compiled with the fix creates a virtualenv end-to-end (seed wheels load, venv machinery completes, commands run inside the venv). regression test fails pre-fix / passes post-fix, island suites green.

the validation surfaced the NEXT wall for the env-management class, and it is not resources: virtualenv seeds new environments from `sys.executable`, which in a frozen binary is the application binary itself - the created venv's `python` IS the tox binary, so `python -c ...` inside the venv re-runs tox. same family as the multiprocessing re-exec fence (#2515): frozen binaries need interpreter emulation. because pyscriptc embeds a full CPython runtime, the binary CAN act as a python interpreter when invoked with interpreter argv (the busybox multiplexer pattern) - one runtime feature closes both #2515 and the env-management seeding wall. promoting interpreter-emulation to a first-class epic item.


## conversion evidence post-merge (2026-12-25 night)

three runtime-fenced projects recompiled against the fix: mnamer (rename pipeline byte-exact: episode/movie parsing, ANSI output, exit codes), gTTS (generated mp3 byte-identical to oracle, 19008 bytes), ggshield recompile in flight. the fix's conversion rate on the resource-fenced population is so far 2/2 validated. note mnamer/gtts needed their shim entries restored - the shim remains mandatory until #2518's flag lands.
