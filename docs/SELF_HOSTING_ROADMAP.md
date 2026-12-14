# Sayanox self-hosting roadmap

## Goal and current milestone

Keep the maintained compiler, runtimes, backends, bootstrap and developer
tooling in Sayanox while preserving reproducible builds, explicit trust inputs
and executable acceptance. That source-migration goal is implemented: the
maintained C seed, C native backend, shell scripts and Makefile are retired.

Published-language v1 **C-output self-hosting is accepted** under its normative
[profile](FULL_LANGUAGE_PROFILE_V1.md) and [contract](FULL_LANGUAGE_CONTRACT_V1.md).
This is not a claim that every proposed language feature, native backend target,
or independent bootstrap-trust requirement is complete. See
[COMPLETE](COMPLETE.md), [STATUS](STATUS.md) and
[REMAINING_WORK](REMAINING_WORK.md) for the separate boundaries.

## Current verified architecture

```text
bootstrap/sxc_native.bin (pinned, explicit trust input)
  -> source-built tools/sxc_native (three-generation anchor equality)
  -> Sayanox C-output frontend + Sayanox seed CLI
  -> generated C gen1_min -> gen2 -> gen3 -> gen4
                                      gen3.c == gen4.c
```

The maintained sources are `selfhost/compiler_min.sa` and its Sayanox modules
for C-output compilation, and `selfhost/native_aot.sa` plus the Sayanox native
pipeline libraries for Linux x86-64 ELF output. `tools/native32.sa` separately
emits its documented i386/AArch64/RV64IM subset. Root `sx` is built from
`tools/sxbuild.sa`; both it and `bootstrap/sxc_native.bin` are explicit binary
trust inputs.

```sh
./sx verify-entry
./sx target test-native-bootstrap
./sx target true-selfhost gen3 true-selfhost-full
./sx target native native-test
./sx ci
```

Stage-zero reconstruction needs no C compiler. The portable **user-program**
compatibility path still emits C and uses a host C compiler. Generated C is a
build output, not a maintained compiler implementation.

## Engineering principles

1. **Keep Sayanox source authoritative.** Document the grammar and semantics,
   implement them in maintained `.sa` sources, and test valid and invalid
   programs rather than promoting isolated demos.
2. **Keep backend claims separate.** C-output self-hosting, x86-64 native AOT,
   the multi-ISA subset and the portable IR VM have different contracts. Add
   independent output oracles and parity checks, or retain a named refusal.
3. **Preserve bootstrap and driver integrity.** Keep compiler fixed points,
   offline recovery, entry byte equality and pin manifests intact after every
   compiler or driver change.
4. **Keep trust claims precise.** Reproducibility and hashes detect changes;
   they do not replace the independent reference compiler and diverse
   double-compilation required by R03.
5. **Use bounded slices with fresh guarded CI.** Do not close a roadmap row
   from a local fixture alone.

## Remaining roadmap

### Language, runtimes and native backends

- **R02 — native parity:** close the remaining documented native32 and x86-64
  differences in bounded stages. Runtime integer-width parity, the remaining
  AArch64/RV64IM double-call/list/index forms, fixed input/list heap limits and
  native32 GC remain explicit work; the pinned scalar run-time-FP slice on those
  targets is landed, not blanket-open. Consult [STATUS](STATUS.md) and
  [NATIVE32](NATIVE32.md) for the
  exact current matrix rather than treating every gap as equally open.
- **R04 — precise memory contracts:** existing C-output and x86-64 native lanes
  have conservative mark-and-sweep collection. Precise root/type maps, stronger
  alias and interior-pointer contracts, and native32 reclamation remain open.
- **R06 — language-level modules:** textual `use` and the `sxmod` preprocessing
  pass exist, but canonical module identity, visibility, qualified binding,
  caching and cycle semantics still need a language design and implementation.
- **R07 — standard-library depth:** retain the frozen independent oracles while
  deepening data, text, decimal and systems modules. Modules without maintained
  acceptance references are identified in [STDLIB](STDLIB.md), not counted as
  gated coverage.

### Tools and packages

- **R05 — IDE-complete LSP:** build on the existing Sayanox server and
  incremental/multi-buffer work; complete compiler-semantic reuse, invalidation
  and project-scale behavior with framed protocol tests and budgets.
- **R10 — formatter:** `--syntax` token formatting and the linear render fix are
  implemented. Parser-backed layout decisions and Unicode display-column
  awareness remain open; malformed-source and idempotence contracts stay hard.
- **R08 — package trust:** checksums, SHA-256, HMAC and Curve25519 package/index
  signature mechanisms exist. Trust-root distribution, rotation/revocation,
  hostile-input review and transport assurance still require security work.
- **R19/R20 — debugger, profiler and ISA evidence:** extend source-level
  debugging and per-instruction independent oracle/negative-control coverage
  without turning emulator probes into hardware or compiler-lowering claims.

### Bootstrap, platforms, adoption and release

- **R03:** supply and review a genuinely independent compiler/verifier and run
  diverse double-compilation. The request and recheck harness are ready; no
  independent reference has been accepted.
- **R09:** validate promised operating systems and CPUs in real environments;
  emulator coverage is not hardware certification.
- **R11:** gather qualified independent `.sa` adoption before requesting
  upstream Linguist recognition.
- **R12:** publish a new gated release only from a freshly accepted commit,
  with tested-commit identity and verified tag/assets.

## Definition of success

An increment is complete only for its stated scope when its normative rules,
implementation, positive and negative controls, independent expectations where
applicable, supported-backend behavior and fresh guarded CI all agree. Update
[STATUS](STATUS.md) and [REMAINING_WORK](REMAINING_WORK.md) with exact evidence
and leave every unrelated open item open.
