# aws-cli spike

date: 2026-12-25
verdict: blocked-on-compiler (the untyped-legacy bracket, in its most important instance)

## what it is

The AWS command line - arguably the most-installed python CLI in the world. Pure-python closure: awscli (with botocore vendored inside since 1.46.x), colorama, dateutil, docutils, jmespath, pyasn1, rsa, six, urllib3, yaml. No compiled extensions in the import-central paths (yaml falls back pure). 168MB vtree - the bulk is botocore's service-definition data files.

## compile

~23 minute compile across the largest closure attempted so far (3404 report notes). outcome: `fences`, no binary emitted, rc=0 - the third independent confirmation of #2513 (silent non-emission; the other two being pipx and mnamer).

census: 3350 PS2007 plane-assignment notes (island routing throughout), 48 PS1001 annotation fences, a scattering of PS1102/PS1106/PS1202/PS2002. The PS1001s center on urllib3's unannotated code:

    PS1001 parameter proxies needs an annotation | URLLib3Session
    PS1001 _get_ssl_context needs a return annotation | URLLib3Session

## why it matters

aws-cli is the bracket thesis in its purest form. The closure is pure python - nothing extension-gated. The CLI surface is enormous and battle-tested. But urllib3 sits at the bottom of every network operation, it is pervasively unannotated, and the usage cascade pulls it toward native-plane analysis where type-completeness is absolute. Same shape as mnamer/dateutil, but at the far end of the severity scale: this is not a niche legacy tool, it is the single highest-value target in the entire CLI ecosystem.

If the plane-boundary question resolves favorably (island-routed modules kept out of native analysis entirely), aws-cli should compile today - every observed fence is in a module that would island-route. If it does not, no significant unannotated-legacy python application will ever compile, which is a large fraction of the actually-deployed CLI world.

## predicted runtime fences even post-compile

botocore's service models are data files loaded at runtime - the resource fence would gate actual service operations the same way certifi gates TLS and virtualenv's seed wheels gate environment creation. The `--version`/`--help` surface would work; real operations would hit orphan-path reads. Consistent with the payload-fidelity epic's positioning as the top post-pause item.

## files

workdir /tmp/spike-awscli (168MB vtree, not committed). report: aws-bin.report.json outcome=fences.
