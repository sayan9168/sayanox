# Sayanox source and bootstrap boundaries

## Current boundary

The maintained compiler, runtime, build/bootstrap, library and gate core is
Sayanox (`.sa`). R07 has one remaining narrowly-scoped Python support file
outside that core: the runtime IPv4 socket relay. Its role and minimum Python
version are explicit below; this is not a claim that every tracked source file
is Sayanox. (The two test-oracle generators that used to sit beside it became
Sayanox programs on 2026-12-29.)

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

# Sayanox source and bootstrap boundaries

## Current boundary

The maintained compiler, runtime, build/bootstrap, library and gate core is
Sayanox (`.sa`). R07 has one remaining narrowly-scoped Python support file
outside that core: the runtime IPv4 socket relay. Its role and minimum Python
version are explicit below; this is not a claim that every tracked source file
is Sayanox. (The two test-oracle generators that used to sit beside it became
Sayanox programs on 2026-12-29.)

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

## Porting the socket relay (plan, 2026-12-29)

`tools/sxnet_socket_relay.py` is the last foreign-language file. It cannot be
ported by rewriting it, because Sayanox has no way to reach a socket: the
`foreign` ABI subset is `num`/`c_int`/`str` only (no pointers, structs, buffers
or callbacks), it is C-output-only, and no backend exposes a socket builtin.
`bind`/`connect`/`accept`/`recv`/`sendto` need a writable byte buffer and a
`sockaddr_in` that contains NUL bytes, which a `str` can never carry.

What already exists, measured on this tree:

* `syscall_inst(st)` in `tools/sxenc_lib.sa` emits the `syscall` instruction, and
  `tools/sxruntime_lib.sa` already drives about forty syscalls (files, clocks,
  processes, pipes).
* There is **no** socket code to reuse: `http_get` shells out to `curl` on every
  C-output lane, and the native runtime's HTTP path builds that command line and
  goes through `run_command`/`execve`; `emit_rt_http` contains no socket,
  connect, bind or accept syscall at all. Sockets have to be written from
  scratch, not copied.
* `read_line()` and `read_n(n)` exist, so the relay's length-framed stdin
  protocol needs no new input builtin, and the runtime already builds Sayanox
  strings from a `(pointer, length)` pair for file reads, which is the shape
  `recv` needs.
* `syscall_inst(st)` plus the existing `(pointer, length)` string builder make
  the new builtins mechanical, but they are still new machine code: about six
  syscalls (41 socket, 42 connect, 43 accept, 49 bind, 50 listen, 51 getsockname
  plus read/write on the fd) and a heap `sockaddr_in` the runtime has to fill
  byte by byte.

So the remaining work is a runtime/builtin change, not a library change:

1. Add a native-only builtin family (working names `net_open`, `net_send`,
   `net_recv`, `net_sendto`, `net_recvfrom`, `net_local_port`, `net_close`) in
   `tools/sxruntime_lib.sa`, reusing the syscall sequences already present.
2. Register the names and arities in `tools/sxinfer_lib.sa` and dispatch them in
   `tools/sxemit_lib.sa`; C-output backends refuse them the way they already
   refuse `run_command`.
3. Rewrite the relay as `tools/sxnet_socket_relay.sa` with the identical wire
   protocol, then point `stdlib/net.sa`'s default helper path at the built
   binary and delete the Python file and the `as_reviewed_external_support`
   exemption.
4. Rebuild the compiler stages, re-pin `bootstrap/native.sha256` and the anchor,
   and re-run `test-stdlib-r07-sockets`, `test-ffi`, `test-native-bootstrap` and
   the acceptance aggregate.

That is a compiler change with a frozen-anchor re-pin, not a one-file edit; it
is tracked here so the next change starts from this analysis instead of
rediscovering the ABI limit. Until it lands, a real-IPv4 deployment of
`stdlib/net.sa` needs Python 3.9+ on Linux x86-64.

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
