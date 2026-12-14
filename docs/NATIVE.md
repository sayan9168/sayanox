# Native AOT status

## Current implementation

Sayanox has a self-hosted Linux x86-64 native AOT backend written entirely in Sayanox (`selfhost/native_aot.sa` + `tools/sx{enc,infer,data,emit,runtime,gc,link,pipeline}_lib.sa` + `tools/sxdefs.sa`). The 4,598-line retired C backend was deleted on 2026-10-24 after Phase D Steps 1–10 proved byte-for-byte parity across every phase.

The path is:

```text
.sa -> Sayanox collection/kind passes -> recursive Sayanox emit walk -> x86-64 Linux ELF
```

The emitted program does not require a generated C file or a second compiler.

The maintained x86-64 compiler is **not a pure-min-only prototype**: it
compiles the Sayanox driver and maintained tools as well as the typed
functions, control flow, lists, strings/interpolation, structs/generics,
textual `use` modules, builtins and conservative mark-and-sweep runtime used
by those programs. `./sx target test-sxc-native`, `./sx target native-test`
and `./sx target test-native-stage2-parity` pin their respective slices, and
[STDLIB](STDLIB.md) names the exact native lane for each library fixture.
Unsupported forms still fail with a diagnostic rather than silently falling
back to C. This is not full cross-backend parity: the remaining x86-64
differences and the separate, narrower `tools/native32.sa` multi-ISA contract
are itemized in [STATUS](STATUS.md), [REMAINING_WORK](REMAINING_WORK.md#r02--preserved-register-cell)
and [NATIVE32](NATIVE32.md). `selfhost/native_src/` (59 historical base64
fragments) was deleted on 2026-10-21, and the retired C backend was deleted on
2026-10-24.

## Cranelift status

Cranelift is **not the active native backend**. The repository's current direction removed the Cranelift dependency to keep the bootstrap path small.

The active native backend emits Linux x86-64 machine code directly. `docs/CRANELIFT.md` is historical/status information, not a build requirement.

## Current IR boundary

There is no IR in the SSA sense, and no intermediate program representation at
all: `selfhost/native_aot.sa` and its Sayanox libraries run collection and
kind-inference passes before a recursive emit walk. The old C implementation
and its obsolete parser descriptions are not current build inputs. The emit tree is
`emit_prim` → `emit_post` → `emit_term` → `emit_rel` → `emit_expr`, driven by
`emit_prog` (statements) and `emit_fn` (function bodies). Kind inference is a
separate earlier pass (`phase 2`, no codegen), so an expression's operand kinds
are known before any byte is written, but nothing is materialised as a tree or
an instruction list.

The two compilation paths are:

- **Native:** `.sa -> phases (use expansion, statement skipping, definition
  collection, kind inference) -> emit tree -> x86-64 machine code -> ELF`
- **C fallback:** `.sa -> generated .c -> cc -> executable`

No generated `.c` is required by the native backend.

## Historical encoder-seam measurements (2026-10-13)

The C-file layout and measurements below are retained as historical design
notes. That implementation was retired; current encoder/emitter ownership is
`tools/sxenc_lib.sa`, `tools/sxemit_lib.sa` and their Sayanox pipeline/runtime
libraries. These notes do not prescribe building the deleted C file.

<!-- historical-commands:start -->
A second target would not be a new file, and none is claimed: `native_aot.c`
parses and emits in the same walk. What exists now is a **seam** — the
machine-specific half of the file is delimited and named, and the language half
provably does not touch it. `./sx target test-native-emit-split` (part of
`native-test`) asserts every row of this table:

| Region | Where | What it is |
|---|---|---|
| `==== x86-64 mini encoder ====` | above `phase 1: collect definitions` | the only code that writes bytes: `e1`/`e32`/`e64`, `here()`, `erel32`/`erel32j`, `patch_imm32`, `jmp5_slot`, `sub_rsp_imm32_slot`, `leave_ret`, the instruction helpers (`mv_m64`, `mv_r64m`, `mv_rr`, `lea_rm`, `mov_imm64`, `mov_imm8m`, `push_r`, `pop_r`, `sse_rr`, `call_p`, `emit_d2i`, `emit_i2d`, `movq_xr`, `movq_rx`, `cvttsd2si`, `cvtsi2sd`, `rexb`, `emit_modrm`) and the `jl_*` label lists |
| phases 1–2 | | `use` expansion, statement skipping, definition collection, kind inference — no codegen |
| `EMIT-SEAM-BEGIN` … `EMIT-SEAM-END` | 1332 lines | the language-level emitter: the emit tree, statement/block/function emission, conditions and loops. No `e1(`/`e32(`/`e64(`, no `memcpy` into `code`, and no direct read of the code cursor `cn`; label positions come from `here()` |
| phase 4, collector, ELF | below `EMIT-SEAM-END` | the runtime stubs (number formatting, list and string builtins, file and http syscalls), the mark & sweep collector and the ELF container — machine code by nature |

A replacement backend would need its own encoder, phase-4 stubs, collector
and container, plus an ABI-aware adaptation of the emit walk; merely replacing
byte encodings is insufficient. It inherits two contracts the emit tree assumes, which are the
honest reason this is a seam and not a portable IR: the System V AMD64 calling
convention (`rax`/`xmm0` returns, the frame that `sub_rsp_imm32_slot` opens and
`leave_ret` closes) and the collector's block layout (`BH_HDR`, the `BK_*`
kinds).

Before the seam, the emit tree wrote six byte sequences itself — the function
prologue and its later immediate patch, `leave; ret` twice, a `jmp rel32` slot,
and a hand-rolled rel32 patch that duplicated `erel32j` — and read `cn` in 28
places. Those are now named primitives. The refactor was verified byte for byte:
`native_strord_test`, `native_cond_test`, `stdlib_growth_test`,
`examples/native_hello`, `gen2_index_expr_test` and `generic_struct_concrete`
all emit executables that `cmp` clean against the binaries produced by the
pre-seam `native_aot`, and the build lost its last warning (a `return <value>`
inside the void `emit_prim`; the identical line inside the int-returning
`pk_prim` was deliberately left alone).

### The instruction list, recorded

The seam says *how* the emitter reaches the machine; `SX_EMIT_LOG` says *what it
asks for*. With `SX_EMIT_LOG=/tmp/x.log` in the environment every encoder
primitive writes one line — the code offset, the mnemonic and the operands in
assembly order — plus a `;` line for each label slot, each fixup, each emitted
`make` and each phase:

```sh
SX_EMIT_LOG=/tmp/hello.log ./selfhost/native_aot examples/native_hello.sa /tmp/hello
```

That file is the instruction list the emit tree produces, and it is the concrete
thing a second backend is written against. The recorder only reads the
primitives' arguments, so the emitted ELF is byte-identical with and without it.
`./sx target test-native-ir-log` (part of `native-test`) pins the list for
`selfhost/native_ir_log_test.sa` and cmp's both binaries;
[NATIVE_IR.md](NATIVE_IR.md) documents the format, the value model it exposes
and what the recorder is *not* — there is still one emitter of machine code here,
not two.

## Build and run

Build the native compiler seed once:

```sh
./sx target native
```

Compile and run a native program:

```sh
./selfhost/native_aot examples/native_hello.sa /tmp/sayanox_native_hello
/tmp/sayanox_native_hello
```

Expected output:

```text
42
```

There is no Makefile. Use `./sx target native` to build this backend.

## Entry points

There is no unified `sx_driver.c` anymore (deleted 2026-10-17: no target built
it). The two backends are reached directly:

```sh
./sx target native
./selfhost/native_aot examples/native_hello.sa out
./out

./selfhost/gen2 examples/native_hello.sa out.c
cc -O2 -o out out.c
./out
```

(`selfhost/sx`, the CLI wrapper that used to sit here, was a stub that could
only exit 1 because there is no Stage-2 host in this tree; it was deleted on
2026-10-21 with the rest of that scaffolding.)

## Limitations

The native backend is a subset compiler; there is no complete Stage-2 host
in this repository to replace. Native support must not be assumed for every `.sa` construct.

When native lowering cannot safely support a program, compile through gen2 and
cc instead:

```sh
./selfhost/gen2 program.sa out.c && cc -O2 -o out out.c
```

The native backend is currently Linux x86-64 specific.

## Bootstrap impact

The native compiler is separate from the pure `gen1` subset path. Native AOT changes must not alter the `.sa -> gen1 -> subset` bootstrap chain.

The driver builds the backend from Sayanox through the reviewed native
bootstrap, not a maintained C source:

```text
pinned anchor -> source-built native compiler -> native_aot.sa -> native_aot
                                                            -> user .sa -> ELF
```

Native user-program compilation does not pass through a C compiler. Host C
tools remain necessary for the separate generated-C compatibility/test path.

## Second-ISA decision and IR audit (2026-10-16)

**Superseded in part on 2026-10-23 and extended 2026-10-25 — see
[NATIVE32.md](NATIVE32.md).** `tools/native32.sa` emits i386, AArch64 and RV64IM ELF for a bounded integer and string subset: static spans, `len`, byte indexing, and variable-to-variable `concat` using a fixed bump heap. The Sayanox `tools/sxisaexec.sa` user-mode emulator executes the AArch64/RV64 images; `./sx target test-sxisaexec` pins six-way parity for integers, string declaration/reassignment, byte indexing, and bounded concatenation as well as fault behavior.
Scalar IEEE-754 S/D arithmetic and basic Linux file syscalls have separate
emulator-only probes.

**Full-language native support is not implemented or claimed** for ARM64 or
RISC-V. `native_aot` and `native-test` remain x86-64 Linux; `native32` only
has bounded bump-heap concatenation, and still lacks general string operations,
lists, structs, user functions, floating-point code generation, general file
I/O, and GC. Emulator instruction execution and syscall probes are not
compiler features by themselves.

The bounded improvement here is analysis tooling: the existing C99 streaming
`emit_to_ir` translator now has strict record/offset auditing and optional
source-byte-offset correlation comments. Its default output stays compatible.
The native gate compares both audit runs, checks their correlation counts and
compares the default listing with the audit listing minus added comments.
This does not modify code emission or define executable IR. In particular,
abstract registers collapse x86 widths and preserve ABI/layout assumptions.
See [NATIVE_IR.md](NATIVE_IR.md#strict-log-audit-and-source-offset-correlation-2026-10-16)
for precise acceptance rules, tests and non-claims. No interpreter or network
dependency was added.

<!-- historical-commands:end -->
