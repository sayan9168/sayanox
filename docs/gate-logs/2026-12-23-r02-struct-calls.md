# R02 struct calls: field reads and call results (2026-12-23)

## What changed

No lowering change was needed for the flows themselves -- `tools/native32.sa`
already resolves a field or list-element read inside call arguments and a
call, expression or name on the right of a numeric field assignment. The
slice pins those flows end to end and fixes one wrong diagnostic:

- **Fixture `struct_call.sa`** (i386 8284, reviewed AArch64/RV64IM
  goldens): `add(b.n, 1)`, `add(p.a, 2)`, `add(b.m, p.a)`,
  `add(p.xs[1], 5)`, `add(bb.inner.n, 3)` (nested field), then
  `b.n = add(40, 2)`, `b.m = 6 + 1`, `b.m = c` and
  `hold r = add(b.n, 1)` read back. The frozen `.want` is the seed oracle
  and all six execution paths print the same nine lines.
- **Diagnostic fix**: a struct variable in an arithmetic or argument
  expression used to report `unknown name 'b'` -- wrong, `b` does exist.
  The expression load now detects the `$name` struct binding and says
  `struct variable 'b' cannot be used in an arithmetic expression; read a
  field instead`, mirroring the existing double-variable message.
- **Refusal matrix 149 -> 152** (three fixtures, each matching the C
  lanes' behavior):
  | fixture | seed-min | gen2 | native_aot | native32 |
  | --- | --- | --- | --- | --- |
  | `refuse/struct_arg_whole.sa` (whole struct as an argument) | `call argument type mismatch` | C fails to compile (struct passed as `double`) | `takes numbers (arg 1 is not a number)` | `struct variable ... read a field instead` |
  | `refuse/struct_return_field.sa` (`v.n` where `v = mk()`) | `field selector requires a struct` | C fails to compile | `cannot access a field of a a number` | `unknown numeric struct field 'v.n'` |
  | `refuse/struct_slot_assign.sa` (`p.xs[0] = 9`) | **accepts** | **accepts** | `field assignment requires a resolved numeric field` | `expected a numeric struct field assignment` |

  The first two are refusals on every compiler (none gives a function
  result a struct type: `-> num` is the only result class, and a whole
  struct is never a number). The third is a documented divergence: gen2
  and seed-min perform the element write, native_aot refuses it and
  native32 follows native_aot's stricter rule. Only the shared refusals of
  this shape could ever be C-lane pinned, and gen2 emits ill-typed C
  rather than an `#error` stub for the first two, so no
  `verify_c_lane_refusal` row was added; the diagnostics above are the
  pinned evidence in this log.

## Lane notes

- `native_aot` accepts a complex argument in `show` context (field+field,
  field+index) but refuses a list-element argument in a `hold` right-hand
  side; the fixture keeps element reads inside `show`, which every lane
  accepts. `hold r = add(b.n, 1)` (field argument) is accepted by all.
- A function returning a struct value (`give A { ... }`) stays
  unimplemented on every compiler -- this slice does not add it.

## Gates

| gate | result |
| --- | --- |
| `./sx target test-native32` | green (matrix 152, `struct_call` row, i386 pin 8284) |
| `./sx target test-native-arm64` | green |
| `./sx target test-native-riscv64` | green |
| `./sx target test-sxisaexec` | green (six-way `struct_call` + `.want` oracle) |
| `./sx target test-fn-budget` | green |
| `./sx target test-driver` | green (23 sub-targets) |
| `./sx target verify` (sxfull) | green |
| `./sx target test-doc-claims` | green (census 1,106 `.sa` / 8,384,375 bytes; Linguist `.elf` 104, Total 569) |
| `./sx target test-trust-anchor` | green |
| `./sx target test-boot` | green |
| sha repin | outside-in: `docs/full-language-v1.sha256` first, then `bootstrap/sx.sha256`; `sha256sum -c` all OK |
