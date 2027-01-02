# Sayanox source and bootstrap boundaries

## Current boundary

The maintained compiler, runtime, build/bootstrap, library and gate core is
Sayanox (`.sa`). R07 deliberately has three narrowly-scoped Python support
files outside that core: two independent test-oracle generators and one runtime
IPv4 socket relay. Their roles and minimum Python versions are explicit below;
this is not a claim that every tracked source file is Sayanox.

The following are **retired sources**, not current build inputs:

- the frozen C seed and its audit;
- the C x86-64 native backend;
- tracked shell scripts and inline Makefile recipes;
- the Python crawler, Node documentation renderer and host-side library-pack
  generator;
- deleted Stage-2 placeholders and restore scripts.

`./sx target all-sayanox` walks the tracked tree, checks this inventory and the
explicit native-anchor boundary, and **succeeds** only when no unreviewed
foreign-language source exists and the exact three R07 support paths below are
present. Source ownership alone does not prove language conformance, memory
safety, security or independent compiler trust.

## What is Sayanox-owned now

- `selfhost/compiler_min.sa` and its modules — C-output compilation for the
  maintained and published-language v1 contracts.
- `selfhost/seed/sxc_seed_min.sa` and `selfhost/seed/seed_runtime_lib.sa` — the
  compatibility seed CLI and runtime, reconstructed from Sayanox.
- `selfhost/native_aot.sa` and `tools/sx{defs,enc,infer,data,emit,runtime,gc,link,pipeline}_lib.sa`
  — the Linux x86-64 native compiler and runtime.
- `tools/native32.sa` — the documented i386/AArch64/RV64IM subset compiler.
- `tools/sxbuild.sa` and its libraries — dispatch, bootstrap, offline source
  recovery, cleanup, pins, audits, test gates and release orchestration.
- `tools/sxpkg.sa` — package locks, local registry operations, checksums,
  HMAC and public-key package/index verification, opt-in policy and transfer
  staging. It starts `curl` or `wget` only for opted-in HTTP(S) transport.
- `tools/sayanox_lsp.sa`, `tools/sxfmt.sa`, `tools/sxrepl.sa`, `tools/sxcli.sa`,
  `tools/sxirexec.sa`, `tools/sxisaexec.sa`, `tools/docsite.sa` and the other
  maintained tools — implemented and tested in Sayanox, each with its documented
  feature and resource limits.
- `stdlib/*.sa`, `registry/*/main.sa`, `sayascrape/*.sa` and `examples/*.sa` —
  Sayanox libraries and programs. Presence in `stdlib/` is not by itself proof
  of maintained acceptance coverage; [STDLIB](STDLIB.md) distinguishes wired
  modules from standalone/example-only modules.

## Explicit non-Sayanox and generated boundaries

1. **Binary trust inputs.** `bootstrap/sxc_native.bin` starts a clean Linux
   x86-64 reconstruction; root `sx` is the checked-in driver executable.
   `bootstrap/sxc_native.audit`, source pins and three-generation equality make
   changes visible and reproducible. They do not prove that the original anchor
   was independently derived from the Sayanox source; R03 remains open.
2. **Host leaf tools.** A host C compiler builds generated C compatibility
   output. Git, GitHub CLI, archive/checksum utilities, a POSIX process launcher
   and optional `curl`/`wget` remain external programs. Sayanox owns the policy
   and orchestration around them, not those programs' implementations.
3. **R07 Python support.** Only `tools/sxnet_socket_relay.py` remains: it is the
   runtime helper for the public IPv4 socket API, supported on Linux x86-64 with
   Python 3.9+ and permitted AF_INET operations. The two test-oracle generators
   that used to sit beside it were ported to Sayanox on 2026-12-29 -
   `selfhost/stdlib_toml_oracle.sa` re-derives `stdlib_toml.want` and the
   canonical rendering, and `selfhost/stdlib_store_sql_oracle.sa` reproduces
   `stdlib_store_sql.want` from a table model of the documented SQL subset - so
   Stage 5/Stage 7 no longer needs Python or `tomllib` for the oracles. Their
   frozen `.want` pins are unchanged; the port cross-checks the frozen files
   instead of re-deriving them from a second engine. The all-sayanox audit
   allowlists exactly one path and rejects every other foreign source. The relay
   cannot follow yet: the `foreign` ABI subset is scalar-only (no pointers, no
   structs, no buffers) and there is no socket builtin on any backend.
4. **Generated artifacts.** Generated `.c` files, native executables, rendered
   HTML, recovery bundles and release archives are outputs, not maintained
   implementation sources.
5. **Emulators and fixtures.** The Sayanox ISA emulators and loopback HTTP
   fixtures are test infrastructure. They are not real ARM/RV hardware, a
   production TLS stack or evidence that every CPU instruction is implemented.

## Supported verification

```sh
./sx verify-entry
./sx target test-native-bootstrap
./sx target all-sayanox
./sx target test-doc-claims
./sx target true-selfhost-full
./sx ci
```

Published-language v1 C-output self-hosting and the Sayanox-core source
migration are accepted at the exact checkpoints recorded in
[COMPLETE](COMPLETE.md) and [STATUS](STATUS.md); the current worktree retains only
the three explicit R07 Python support files described above. Full native parity, precise GC,
IDE-complete LSP, language-level module identity, deeper standard-library and
package assurance, broader hardware/OS coverage and independent bootstrap trust
remain separate items in [REMAINING_WORK](REMAINING_WORK.md).

## Historical record

The previous version of this page described the October 2026 transition, when
a C seed, a C native backend and a Makefile were still maintained and
`all-sayanox` intentionally failed. Those statements are superseded. For
checkpoint-exact history, read the dated migration and bootstrap logs in Git;
do not use them as current build instructions.
