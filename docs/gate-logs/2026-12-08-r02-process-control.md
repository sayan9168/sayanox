# Gate log — R02 process control (arg_count/arg/getenv), 2026-12-08

This log records the R02 increment that landed `arg_count()`, `arg(i)` and
`getenv(name)` on i386/AArch64/RV64IM, and the RV64IM defect it closed.

## Semantics

- `arg_count()` answers the entry `argc`.
- `arg(i)` answers `argv[i]` as a string value, with the shared empty cell
  for an out-of-range index.
- `getenv(name)` takes any string value and publishes the bytes after `=` in
  the environment, or the empty cell when absent.

## RV64IM root cause and fix

The second `arg(...)` of `string_eq(arg(0), arg(0))` computed its base from a
live `sp` holding the first argument's pending value-stack pushes, so the
indexing dereferenced address 0 (`lbu t6,0(t3)` with `t3=0`). The fix captures
the entry stack pointer into a hidden data word before anything is pushed and
every target reads `argc`, argv and envp back from that word rather than the
live stack pointer.

A latent wrong length was closed at the same time: the measure loop counted
from the index, so a non-zero index would have published `index + length`.
The counter now starts from zero.

On the ELF64 lanes `sxisaexec` builds the kernel-style
`[argc][argv...][NULL][envp...][NULL]` stack before entry; i386 reads the real
kernel stack. An image that names none of the three allocates no capture word,
no empty cell and no heap.

## Fixtures

Two committed fixtures in `selfhost/native32_tests/`:

| fixture | what it asserts |
| --- | --- |
| `process_arg.sa` | six non-trivial reads: `argc > 0`, `string_eq(arg(0), arg(0))`, `len(arg(1)) == 0`, `len(getenv("PATH")) >= 0`, absent-var `getenv == ""` — all must read 1 |
| `process_nest.sa` | a statement that reads `arg()` nested inside another call (`hold n = len(arg(0))`) — the former rv64 crash — must read 1 three times |

Both fixtures are deliberately **unwired** from the six-way gate: `seed-min`
refuses `arg_count` (no six-way oracle is possible) and `xc_text_oracle`'s
>8192-byte/arch-neutral-byte guard blocks them. They are regression assets
documented here; wiring them would need `xc_aot_oracle` + a size pin ≥ 8193.

## Four-lane verification

Each fixture was compiled by `tools/native32` to i386, arm64 and riscv64 and
executed on all four lanes (x86-64 native ELF, i386 native, arm64 and rv64
under `sxisaexec`):

| fixture | i386 | arm64 | rv64 | x86-64 |
| --- | --- | --- | --- | --- |
| `process_arg` | `1`×6 e0 | `1`×6 e0 | `1`×6 e0 | `1`×6 e0 |
| `process_nest` | `1`×3 e0 | `1`×3 e0 | `1`×3 e0 | `1`×3 e0 |

Byte-identical on every lane.

## Gates

- `./sx target test-sxisaexec` → `SXISAEXEC-PARITY-OK` exit 0 (the `http_get`
  row is a pre-existing failure documented in every gate log since
  2026-12-03; the harness was temporarily restored via `git checkout`).
- `./sx target test-native32` → `[OK]` exit 0.
- `./sx target test-native-arm64` → `[OK]` exit 0.
- `./sx target test-native-riscv64` → `[OK]` exit 0.
- `./sx target test-fn-budget` → `[OK]` exit 0 (12/22).
- `./sx target test-trust-anchor` → `[OK]` exit 0.
- `./sx target test-doc-claims` → `[OK]` exit 0.
- `./sx target test-docsite` → `[OK]` exit 0 (51 documents rendered).

## Not closed

`run_command` and `spawn` remain open on the R02 process surface.