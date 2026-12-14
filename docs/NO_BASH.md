# Sayanox-owned tooling: interpreter and host boundaries

## Current invariant

No tracked shell scripts, Makefile or maintained foreign-language
implementation sources remain. Build and test orchestration is Sayanox source
reached through `./sx`; `git ls-files '*.sh' '*.c' '*.h'` is empty. The offline
compiler recovery bundle is decoded by Sayanox code embedded in the driver, not
by a base64/gzip shell recipe.

The CI guard installs failing shims for `make`, `python`, `python3`, `node`,
`ruby`, `perl`, `curl` and `wget`. Maintained acceptance runs with those shims
armed and audits their invocation evidence. Private loopback HTTP tests prepend
a Sayanox transport fixture without disabling the outer guard.

```sh
./sx target test-language-deps
./sx target test-doc-claims
./sx target test-driver
./sx ci-guard-check
```

Run `./sx ci-guard` first when reproducing an armed CI environment locally; see
[CI](CI.md) for the exact `PATH` setup.

## Sayanox tools built and tested

The native tool builder compiles maintained `.sa` tools with the Sayanox native
compiler and installs a new executable only after compilation succeeds:

```sh
./sx tool sxfmt
./sx tool sxpkg
./sx tool sayanox_lsp
./sx tool docsite
./sx target test-sxfmt test-sxfmt-syntax
./sx target test-sxpkg test-sxpkg-wrapper test-sxpkg-polish
./sx target test-lsp test-lsp-robust test-lsp-workspace test-lsp-ide
./sx target test-docsite
```

Other Sayanox-owned components include the LSP framed-session clients,
diagnostic suites, REPL and project CLI, formatter, package transfer/security
fixtures, network client/server fixtures, portable IR and ISA emulators,
benchmark/profiler/debugger surfaces, and documentation renderer. Feature
coverage and limits are documented per tool; being written in Sayanox does not
make every tool feature-complete.

## Deliberate external boundaries

“No bash/Python critical path” is not “no operating system or host process.”
The maintained toolchain has these explicit boundaries:

- `/bin/sh` or the platform process launcher starts child commands through
  `run_command`; Sayanox code owns argv construction, policy and assertions.
- A host C compiler and linker build generated C on the portable compatibility
  lane. Native reconstruction and native tool compilation do not compile a
  maintained C compiler.
- `sxpkg` starts `curl`, or `wget` when curl is unavailable, only for an opted-in
  HTTP(S) package transfer. Local registries, `file://` sources, lock resolution,
  staging, checksums and signature policy are implemented in `tools/sxpkg.sa`.
  Guarded tests use controlled transports and make no external network calls.
- `git`, `gh`, `sha256sum`, archive utilities and ordinary filesystem/binutils
  programs remain leaf dependencies where their command contracts say so.
- The pinned native anchor and checked-in `sx` executable remain explicit binary
  trust inputs. Independent reconstruction (R03) is not claimed.

The earlier base64/gzip Makefile recovery fallback, sed-based LSP wrapper,
Python HTTP fixture server and Node docsite renderer have all been retired.
Dated migration logs may describe them for historical evidence; they are not
remaining porting tasks.

## End-state criterion

The practical boundary is a small, auditable set of binary and host-tool trust
inputs around a Sayanox-owned compiler and toolchain—not source text executing
without a machine, operating system or initial executable. Continue closing
trust, native-parity, memory, module, tooling and platform gaps through the
acceptance criteria in [REMAINING_WORK](REMAINING_WORK.md).
