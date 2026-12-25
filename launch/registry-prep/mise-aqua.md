# mise + aqua registration prep (workstream 6, due 01-02)

pyscriptc ships per-platform single-file binaries on every GitHub release:
`pyscriptc-{linux,macos}-{x86_64,aarch64,arm64}` + `pyscriptc-windows-x86_64.exe`
+ `sha256sums.txt`. this is the exact shape both registries consume.

## mise

mise's registry lives in the mise repo (registry/ or built-in table). entry shape
for a github-release binary tool, to upstream as a PR post-launch:

```toml
# mise registry entry shape (aqua-style shorthand for github binaries)
pyscriptc = "gh:sigilco/pyscriptc"
```

mise's `gh:` shorthand works when asset names follow the os-arch pattern. ours do,
modulo the macos arm64 naming (arm64 not aarch64 - consistent with the org's other
releases). verification path post-registration: `mise use -g pyscriptc` on a clean
machine, then `pyscriptc --version`.

fallback if the shorthand chokes on naming: a small asdf-style plugin repo or a
ubi backend entry (`ubi:sigilco/pyscriptc` works today with zero registration -
ubi resolves arbitrary github release assets by pattern). NOTE: `mise use ubi:sigilco/pyscriptc`
may already work unregistered - verify on the clean-machine pass (workstream 8).

## aqua

aqua-registry entry shape (upstream PR to aquaproj/aqua-registry):

```yaml
packages:
  - type: github_release
    repo_owner: sigilco
    repo_name: pyscriptc
    asset: 'pyscriptc-{{OS}}-{{Arch}}'
    format: raw
    replacements:
      darwin: macos
      amd64: x86_64
      arm64: arm64   # hmm - linux arm64 asset is aarch64, macos is arm64: needs per-os overrides
    overrides:
      - goos: linux
        replacements:
          arm64: aarch64
    checksum:
      type: github_release
      asset: sha256sums.txt
      algorithm: sha256
```

the linux-aarch64 vs macos-arm64 naming asymmetry needs the overrides block - flag for
the release engineering pass whether to unify asset naming at v0.14.0 (cheaper for every
registry integration downstream).

## ordering note

both registry PRs should land AFTER the launch content is live (01-06) or at earliest
in the days just before - a registry entry pointing at a project nobody can read about
yet wastes the first-impression surface. owner call on exact timing.
