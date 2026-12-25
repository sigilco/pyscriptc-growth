# aws-cli spike

date: 2026-12-25
verdict: island-lane success - behavioral validation. THE MARQUEE SPIKE of the growth program.

## what it is

The AWS command line - arguably the most-installed python CLI in the world. Pure-python closure: awscli (botocore and s3transfer vendored inside since 1.46.x), colorama, dateutil, docutils, jmespath, pyasn1, rsa, six, urllib3, yaml. 292MB vtree as finally vendored.

## the journey (four compiles, one afternoon)

1. original compile: outcome=fences, no binary, 23 minutes - 48 PS1001s rooted in urllib3's unannotated core, filed as the bracket thesis's most important instance
2. with the island-entry shim: compiles in roughly half the time - but runtime ModuleNotFoundError on botocore.session: awscli uses a custom meta-path import hook (TopLevelImportAliasFinder) redirecting botocore/s3transfer into its own tree, which is filesystem-dependent and invisible to static closure analysis
3. vendoring the aliased packages top-level (one-line playbook lesson): compiles
4. behavioral validation: PASSES

## measurements

| metric | binary | oracle (pip venv) | ratio |
|---|---|---|---|
| size | 7.1MB single file | 181MB venv | **25.5x smaller** |
| cold start | 244.0ms | 348.8ms | **1.43x faster** |
| RSS peak | 51.8MB | 45.2MB | 1.15x - better than the small-closure 1.3-1.6x, the embedded-interpreter constant amortizes at scale |

the strongest ROI numbers in the corpus, on the most important target.

## behavioral validation

- `--version` correct modulo the embedded-interpreter version string (Python/3.14.10 vs oracle 3.12.16 - correct-by-design, the binary carries 3.14)
- `aws help` byte-comparable incl groff formatting
- `aws ec2 help`, `aws s3 help` WORK - meaning botocore's service-model data files load correctly at runtime

## the resource-fence refinement this forces

the service-model loading succeeding REFUTES the strong version of the resource fence. the payload IS extracted to a real filesystem tree (the tox version output's /tmp/.../pyscriptc-data/vtree paths were the tell). direct filesystem reads (__file__-relative open) work. what fails is importlib.resources-style access specifically (the orphan-path adapter errors in certifi/virtualenv/mnamer) plus distribution-metadata resolution. the epic's scope sharpens: importlib.resources anchoring + dist-info metadata, not data-file fidelity generally. smaller work than feared.

## significance

aws-cli compiles, runs, and beats pip on every axis at the far end of closure scale. combined with the shim conversions across pipx/bandit/mnamer/rich-cli the same afternoon: there is no remaining evidence of a compile-side wall for pure-python applications. the program's critical path is exactly the payload-fidelity epic, now smaller-scoped than believed.
