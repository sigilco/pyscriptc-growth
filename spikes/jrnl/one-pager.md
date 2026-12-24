# jrnl spike

Project: jrnl-org/jrnl - the command-line journal. Entry `jrnl.main:run`.
Closure: rich, ruamel.yaml, parsedatetime, python-dateutil, keyring +
cryptography/cffi (LAZY - encryption feature only), pyxdg, tzlocal et al.
GPL-licensed upstream (matters for contribution, not for measurement).
53 MB venv, 138.8 ms cold pip baseline.

## Result (2026-12-24): island-lane success, behavioral - with the lazy-extension data point

Compiles end-to-end (7.5 MB binary) and does real stateful work:
config migration, YAML parsing, and **writing a journal entry** -
`[2026-12-24 22:23] test entry one` correctly formatted and appended;
pip jrnl then interoperates on the same journal file. Third behavioral
validation in the program.

| metric | pip | pyscriptc | delta |
| --- | --- | --- | --- |
| install size | 53 MB | 7.5 MB | 7.1x smaller |
| cold start | 138.8 ms | 115.3 ms | 1.20x faster |

## The lazy-extension data point

The vendored closure INCLUDES cryptography and cffi with their compiled
artifacts, yet the binary runs correct: extensions only fence the paths
that import them (pyscriptc#2510). jrnl never touches keyring/cryptography
on the write path, so the hard-fence never fires. Methodological consequence
for the queue: transitive compiled extensions are not an automatic skip -
the question is whether the application's CORE paths import them. The
batch scan's skips remain correct (cryptography was central in those:
aiohttp transport, pandas compute, image processing) but the boundary is
import-centrality, not presence. hatch's success already hinted this;
jrnl confirms it with a write-path validation.

Outcome: island-lane-success-behavioral.
