# r/Python post draft

Title: We compared 97 real Python projects against the CPython oracle; 77 reached behavioral validation

Body draft:

This is a validation-corpus post first and a project post second.

We have been compiling real Python projects with pyscriptc and comparing the resulting binaries with the CPython oracle on the tested surface: stdout, stderr and exit status, including failure paths where those paths were part of the test. The current reproducible count is 97 distinct projects assessed and 77 behavioral-validation verdicts.

The useful part is not the pass count by itself. It is that the failures are catalogued next to the passes. Process-model assumptions, dynamic discovery, package metadata, resource lookup and compiler fences show up as distinct failure families rather than a single vague "some programs do not work".

The validation data and per-project notes are public here: https://github.com/sigilco/pyscriptc-growth

We also measured the packaging behavior directly against PyInstaller onefile on three reference programs, same machine and same hour:

| program | PyInstaller warm start | pyscriptc warm start |
|---|---:|---:|
| hello-cli | 219.4 ms | 87.6 ms |
| sqlite-utils | 397.3 ms | 222.0 ms |
| yt-dlp | 396.4 ms | 224.5 ms |

PyInstaller created 37-84 files under `/tmp` per launch in those builds; pyscriptc created zero because it reuses a persistent extraction cache. PyInstaller still wins size everywhere and uses less RSS in the measured `--help` cell; the single-run first-cold cells ship exactly as measured. The full table and raw data are here: https://github.com/sigilco/pyscriptc-growth/blob/main/launch/comparison-table.md

The project is pyscriptc: `pip install pyscriptc`. The broad-application lane embeds CPython rather than reimplementing it; the native typed-subset compiler is a separate roadmap lane. Limitations are documented here: https://github.com/sigilco/pyscriptc/blob/master/docs/reference/divergences.md

Happy to answer questions about the corpus methodology or the failure taxonomy. I am especially interested in which real-world programs you think are missing from the validation set.

Owner notes:

- r/Python readers will respond better to the dataset than to a launch pitch. Keep the project mention short.
- Do not round 77 up. If the count changes before posting, regenerate it with `python3 metrics/project_counts.py` and edit the title plus first paragraph together.
- Expect questions about PyInstaller, Nuitka, PyOxidizer, licensing of embedded CPython, and whether "behavioral validation" means full program equivalence. Answer with the tested-surface definition, not a broader claim.
