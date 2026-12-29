# dev.to / blog long-form draft: "We ran 97 real Python projects through a compiler; 77 matched CPython on the tested surface"

Owner note: this is a full first draft, not final voice. Bracketed links need final URLs.

---

Python packaging tools all make the same promise: your program still works after it is packaged. The evidence usually stops there. You get a binary, a compressed archive, or a container recipe, and whether the behavior survived is your problem.

We wanted the evidence to be the product of the validation work, not a screenshot in a launch post. So we built a public corpus around a simple rule: compile a real project, run the result next to the CPython oracle on the same inputs, and compare stdout, stderr and exit status. When the binary fails, that failure goes in the corpus too. The point is not to prove that pyscriptc never fails. It does. The point is that a reader can inspect exactly where it works, where it does not, and what kind of failure it is.

The current reproducible count is 97 distinct projects assessed and 77 behavioral-validation verdicts. A behavioral-validation verdict means the tested surface was compared with CPython, including error paths where those paths were part of the test. The count comes from `metrics/project_counts.py` in the validation repository, not from a marketing spreadsheet: https://github.com/sigilco/pyscriptc-growth.

## The packaging comparison

The launch comparison is smaller and more direct. We took three programs and packaged each one twice on the same Linux x86-64 machine, in the same hour, with no warmup tricks:

- `hello-cli`, a small argparse control case
- `sqlite-utils`, a real command-line application with a real dependency closure
- `yt-dlp`, the heavy pure-Python marquee case

One build used PyInstaller 6.22.3 with default onefile behavior. The other used pyscriptc's force-island onefile shape. Both approaches carry a Python runtime. This is not a native-versus-interpreted benchmark. It is a packaging-mechanics benchmark.

Warm start, median of 20 `--help` runs:

| program | PyInstaller onefile | pyscriptc onefile |
|---|---:|---:|
| hello-cli | 187.3 ms | 58.7 ms |
| sqlite-utils | 342.7 ms | 209.5 ms |
| yt-dlp | 354.0 ms | 212.9 ms |

That is a 1.6x to 3.2x warm-start win for pyscriptc. The reason is not magic. PyInstaller onefile creates a fresh temporary directory and unpacks itself there on every launch. In these builds it created 37 to 84 files under `/tmp` per launch. pyscriptc extracts once into a persistent cache and later launches read from that cache. It created zero files under `/tmp` per launch in the strace measurement.

The losses are part of the table too. PyInstaller was smaller in every measured cell, by 0.16 MB to 2.84 MB. It was faster on two of the three first cold launches, by 12 ms to 70 ms where it won. It also used less peak RSS in the `--help` cell, roughly 2.8 MB to 3.6 MB less. Those cells ship exactly as measured.

The useful distinction is repeat-launch cost. If a command runs once a month, the difference is noise. If it runs inside editor integrations, shell pipelines, test harnesses, or automation that invokes the same tool repeatedly, paying the unpacking cost every time becomes visible.

The full table, raw JSON, exact build commands and measurement harness are here: https://github.com/sigilco/pyscriptc-growth/blob/main/launch/comparison-table.md.

## Behavior first

Startup numbers are easy to game. Behavioral diffs are harder.

The validation corpus is built around real programs rather than synthetic examples. The marquee cases are deliberately ordinary and therefore more useful:

- yt-dlp matched the pip-installed oracle byte for byte on a live extraction surface, including warning paths. A real media download produced bit-identical files.
- sqlite-utils produced byte-exact rows and schema output over a real SQLite database.
- ssh-audit completed a live network audit against github.com with the same output as the oracle.
- fastapi served correct success responses and the same validation-error shape for malformed input, with pydantic validation running inside the embedded interpreter.

These are not proofs that every Python program works. They are evidence that the packaging layer is not changing the language underneath the program. The corpus includes the opposite evidence as well: projects that hit compiler fences, runtime limits, process-model assumptions, or validation surfaces too shallow to count.

That negative space is the part we expect readers to check first. It is public because a compatibility claim without visible failures is not worth much.

## Where it breaks

The honest failure families are specific.

One family is process modeling. Python programs often assume that `sys.executable`, forked workers, subprocesses, or re-exec behave like they do in a normal installation. A single-file binary has to decide what those operations mean. Some shapes now work; others still expose the difference. Ansible-style worker machinery is the clean example of why this is hard.

Another family is dynamic discovery. Plugin systems, import-time mutation, package metadata, data files, and module enumeration all stress the difference between a source checkout and a packaged payload. Several of those payload-fidelity gaps have been closed during the validation program, but the rule remains: if a program depends on the layout of a virtual environment, the package has to reproduce enough of that layout honestly.

A third family is the boundary of the native compiler. pyscriptc has a native lane for typed Python, but that lane is not the compatibility story for arbitrary applications. The broad-application lane embeds CPython. When code cannot be compiled natively today, the honest answer is a fence or the embedded-interpreter lane, not a silently different runtime.

## The two lanes

This is the part most launch posts would blur, so it is worth saying plainly.

The island lane packages CPython with the program closure. Python semantics stay CPython semantics because the interpreter is CPython. That is the lane covering real applications today.

The native lane compiles a typed subset of Python ahead of time. It exists, it is measured, and it is where the deeper performance and memory-management work goes. It is also not the reason an arbitrary application works today. Treat it as the roadmap upside, not as the compatibility claim.

That distinction is deliberate. A tool that overclaims native coverage will eventually be judged by the first real closure a user gives it. We would rather ship the less exciting sentence: pyscriptc packages real Python programs as single files without per-launch unpacking, and it also has a native compiler for a typed subset.

## Try it

```bash
pip install pyscriptc
```

The quickstart, the comparison harness, the validation corpus and the divergence list are public:

- quickstart: https://github.com/sigilco/pyscriptc#quick-start
- measured comparison: https://github.com/sigilco/pyscriptc-growth/blob/main/launch/comparison-table.md
- validation corpus: https://github.com/sigilco/pyscriptc-growth
- numbered divergences and limitations: https://github.com/sigilco/pyscriptc/blob/master/docs/reference/divergences.md

The questions we expect are the right ones. How does this differ from PyInstaller? Mostly packaging mechanics and repeat-launch behavior. How does it differ from Nuitka? The compatibility layer is embedded CPython rather than a reimplementation of the execution semantics. Why does the typed subset exist? Because packaging is the adoption surface, but the long-term performance ceiling still requires a native compiler with explicit memory-management architecture.

The failures are public for the same reason as the passes. If the tool does not fit a program, that should cost the user minutes, not a day.

---

Owner editing notes:

- Keep the loss paragraph. Do not let edits turn this into a universal startup win.
- Keep the two-lane explanation. It is the main anti-overclaim safeguard.
- The corpus count must be regenerated with `python3 metrics/project_counts.py` before publication.
- Replace bracketed links after the release URLs exist.
- The title can be shortened to "We ran 97 real Python projects through a compiler" if the full version feels too dense, but do not round the validation count up.
