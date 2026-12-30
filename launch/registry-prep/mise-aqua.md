# mise + aqua registration prep (workstream 6, due 01-02)

pyscriptc ships per-platform single-file binaries on every GitHub release:
`pyscriptc-{linux,macos}-{x86_64,aarch64,arm64}` + `pyscriptc-windows-x86_64.exe`
+ `sha256sums.txt`. this is the exact shape both registries consume.

## mise

Verified 2026-12-27 with mise 2026.12.16: no registry PR is needed. The GitHub
backend resolves the release asset directly:

```bash
mise use github:sigilco/pyscriptc
```

That installed `github:sigilco/pyscriptc@0.13.1` as `pyscriptc-linux-x86_64` in
6.6 s on Linux x86_64. The older `ubi:` backend no longer exists in mise; the
error now tells users to use `github:` instead.

The install itself is only half the verification. The v0.13.x Linux release
binary carries the documented ubuntu-24.04 glibc floor, so the smoke execution
on an ubuntu-22.04 host fails with `GLIBC_2.38 not found`. That is expected and
must stay in the install notes; do not mistake it for a mise resolution failure.

## aqua

aqua-registry entry shape (upstream PR to aquaproj/aqua-registry):

```yaml
# yaml-language-server: $schema=https://raw.githubusercontent.com/aquaproj/aqua/main/json-schema/registry.json
packages:
  - type: github_release
    repo_owner: sigilco
    repo_name: pyscriptc
    description: Compile Python programs into single-file executables with embedded CPython
    version_constraint: "false"
    version_overrides:
      - version_constraint: "true"
        asset: pyscriptc-{{.OS}}-{{.Arch}}
        format: raw
        supported_envs:
          - linux
          - darwin
          - windows/amd64
        replacements:
          darwin: macos
          amd64: x86_64
        overrides:
          - goos: linux
            replacements:
              arm64: aarch64
        checksum:
          type: github_release
          asset: sha256sums.txt
          algorithm: sha256
```

the linux-aarch64 vs macos-arm64 naming asymmetry needs the overrides block. The template uses
aqua's dotted `{{.OS}}`/`{{.Arch}}` syntax and relies on aqua's Windows `.exe` completion, matching
the raw-binary entries in the upstream registry. On 2026-12-30 the exact YAML block was extracted
from this file and validated against the live aqua registry JSON schema; it also follows the
registry's required `version_constraint`/`version_overrides` shape. The v0.13.1 release asset
listing contains every expanded binary asset plus `sha256sums.txt`. Expanded cells:

| aqua env | resolved asset |
|---|---|
| linux/amd64 | `pyscriptc-linux-x86_64` |
| linux/arm64 | `pyscriptc-linux-aarch64` |
| darwin/amd64 | `pyscriptc-macos-x86_64` |
| darwin/arm64 | `pyscriptc-macos-arm64` |
| windows/amd64 | `pyscriptc-windows-x86_64.exe` |

Flag for the release engineering pass whether
to unify asset naming at v0.14.0 (cheaper for every registry integration downstream).

## ordering note

both registry PRs should land AFTER the launch content is live (01-06) or at earliest
in the days just before - a registry entry pointing at a project nobody can read about
yet wastes the first-impression surface. owner call on exact timing.
