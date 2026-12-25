# Distribution-channel track — backlog (post-publish)

pyscriptc is on PyPI (0.13.1). The adoption surfaces beyond upstream issues:

## mise/aqua registries

- mise (rtx) and aqua are binary-version-manager registries. Registry entries point at release
  assets — a registry PR is ~20 lines of yaml and registries do not care how binaries are built.
- Prereq: pyscriptc's own release assets (already shipping in the 9-asset shape) OR downstream
  projects' assets once upstream conversions land.
- Backlog: aqua-registry PR for pyscriptc itself; mise plugin/aqua entries for converted tools
  once upstreams adopt.

## pyscriptc GitHub Action

- One-line adoption shape: `uses: sigilco/pyscriptc-action@v1` in a release workflow — inputs:
  entry module, vendor mode, output name; produces the binary as a workflow artifact or release asset.
- The Action is the real adoption vector: maintainers who would never read a packaging essay will
  paste three lines of yaml. Design notes: cache the compiler install, pin versions by default,
  expose the vendor-scan script as a pre-step.
- Backlog: scaffold in sigilco once the first upstream says yes — build it against their repo as
  the reference consumer.

## homebrew

- homebrew-core accepts formulas for binaries built from source OR casks for upstream binaries.
  pyscriptc itself could go in as a formula (pip-installable → formula is mechanical).
  Converted tools become casks once upstreams ship assets.
- Timing: homebrew is a credibility surface but a maintenance treadmill; do it after the first
  2-3 upstream adoptions, not before.

## Sequencing

1. Action scaffold (highest leverage per effort — wait for first upstream yes)
2. aqua/mise entries for pyscriptc itself (cheap, immediate)
3. homebrew formula for pyscriptc itself (mechanical, moderate value)
4. registry entries per-converted-tool as adoptions land
