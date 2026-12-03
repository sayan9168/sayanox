# A run-time double, printed exactly (2026-12-01)

Increment: a Sayanox double whose value is not known at compile time can now be
shown, and the printed bytes are identical to what `printf("%g")` produces.

Scope decision, stated up front: **printing** a run-time double landed;
**storing** one did not, and is refused by name (below).

## The problem

`show 1.5` already worked, but only because the compiler folded the literal and
emitted the finished text as a string. A double that exists only at run time has
to be formatted at run time. The blocker was never storage (a double rides as an
adjacent pair of 4-byte words) but the absence of a `%g` implementation in the
emitted image.

## What was built

A 656-byte i386 routine, `%g` for the 32-bit x87, emitted into the image behind a
jump and reached only by `call`. It reads the value from a 64-byte work area and
returns the line and its length. It has 29 data references; all are ordinary
4-byte absolute fixups the emitter already patches, so no address is baked in.

Algorithm: sign from the high word, normalise by dividing/multiplying by ten
until |v| ∈ [1,10), round to six significant digits with `fistp` and then drop the
seventh half-to-even, strip trailing zeros, and choose fixed or scientific form
at the `%g` boundaries (|x| ≥ 1e6 or |x| < 1e-4) with a two-or-more-digit
exponent.

## Evidence

The formatter was proven twice, independently, before it was connected to
anything:

| Harness | Values | Result |
| --- | --- | --- |
| assembler prototype, compared to `printf %g` | 24 | all identical |
| the same routine assembled with `as`, linked with `ld`, run on this kernel | 18 | all identical |
| `fp_show.sa` (folded) against its C-lane oracle, all three targets | 20 | identical |
| `fp_runtime.sa` (run time) against its C-lane oracle, all three targets | 15 | identical |

Coverage is chosen to break a naive implementation, not to flatter one: both
notation switch points from each side (`1e6`/`999999`, `1e-4`/`1e-5`), values
exact in binary (`1.5`, `0.25`, `2.25`, `0.125`), values that are not (`123.456`,
`0.333333`), the sign path, integer-valued doubles printed with no point, and
trailing zeros that must be stripped. Rounding ties (`1.0000005`, `9.999999`,
`2.0000005`, `999999.5`) were covered in the prototype harnesses.

The literal's bits are built exactly rather than accumulated: a literal is the
rational M / 10^k with M the digits as one integer, both exact while M < 2^53, so
the single IEEE division returns the correctly rounded double. Accumulating
`1 + 2/10 + 3/100` rounds three times and can land one ulp away.

## Negative controls

| Control | Rows that caught it |
| --- | --- |
| the 1e6 multiplier written as 1e5 in the work area | 13 of 15 (`0.78643` for `1.5`, `064.726` for `123.456`, `0.52429e+06` for `1000000`) |

Restoring the constant puts `fp_runtime` back to byte-identical.

## Bugs found, all real

1. `0xA7` is `cmpsd`, not `mov [abs], eax`; the store opcode is `0xA3`.
2. The routine's 29 relocation addends were measured from `dblabs` but the block
   is anchored at `dbl_base`, so every reference to the value buffer was 24 bytes
   low. The routine read and wrote the constant block instead of the value, and
   looped forever on the zero test.
3. The work area's constants were packed one dword off, so `10.0` landed at
   `base+8`.
4. The runtime path was keyed on the literal's shape alone, so on arm64 and
   riscv64 `show 1.5` took an i386-only route and emitted nothing. Caught by the
   emulator.
5. `hold x = 1.5` printed `1073217536` -- half a double, silently. Both storing
   forms now refuse.

## Honest limits

- **Storing a double is refused.** `hold x = 1.5` and `hold xs = [1.5]` fail by
  name because a variable slot and a list element are one 32-bit word. So a
  double cannot yet be a variable, an operand, a list element, a parameter or a
  return value. That is the 8-byte memory model, and it is the next step.
- **The formatter is i386-only.** A target without one refuses rather than emit
  an image that would print two raw words.
- **The runtime path accepts a bare decimal literal**, which is what the
  tokenizer produces. `show 1.5 + x` is still not a runtime double expression.
- **Integer arithmetic beyond 32 bits** is unchanged and still open.
- `fp_show` and `fp_runtime` are the only fixtures whose *data* blocks are
  deliberately arch-specific, because only the i386 image carries the work area.
  The cross-ISA data comparison no longer covers them; the output oracle does,
  for all three targets.

## Refusal matrix

105 → 105. Three fixtures were added to the matrix's subject matter but the
count is unchanged because the two storing forms (`fp_double_variable.sa`,
`fp_double_list.sa`) still refuse, now with a diagnostic that names the reason
instead of toppling over the tokenizer, and `fp_double_operand.sa` still refuses.

## Gate exit codes

`test-native32`, `test-native-arm64`, `test-native-riscv64`: all EXIT=0, with
pinned i386 sizes `fp_show` 8424 (was 8334 — bare literals now take the runtime
path) and `fp_runtime` 8425.

## Two hard ceilings, not one

`tools/native32.sa` is bounded twice by `sxdefs`: 64 top-level globals and 256
`make` functions. This work pushed against both, and both made `sxdefs` refuse
to expand the file at all, which is why `test-native-sxdefs` is part of the
acceptance bar for a change that "only" adds a formatter.

* Globals: 64 -> 66 -> 64. The overflow-stub pair became one list (`ov_stub`)
  and the `%g` work-area state became one list (`dbl_st`). The file is exactly
  at the limit again, so **the next global must retire one first**.
* Functions: 187 -> 272. Twenty x87/byte encoders were pure one-line wrappers
  over the same byte-a-day shapes and became one dispatcher, `e_x86(xs, op, a,
  b, c)`, and six literal readers became `fp_literal(txt, part)`. 248 now,
  eight under the ceiling, with the fixture output byte-identical before and
  after each step.

## Two manifests that pin this work

Changing the emitter or a gate implementation is a **review action**, not an
edit, because two manifests bind the files involved:

* `bootstrap/sx.sha256` pins the driver sources and the `sx` entry. Editing
  `tools/sxtargets_lib.sa` invalidates its entry and the entry's digest, so
  `sx` must be rebuilt from source and re-pinned. Rebuild with
  `./bootstrap/sxc_native.bin tools/sxbuild.sa <out>`, confirm the build is
  deterministic across two runs, then update the `sx` line.
* `docs/full-language-v1.sha256` pins the reviewed spec, inventories, the gate
  implementations **and the docs that describe them** — 299 entries. This work
  touched five of them (`tools/native32.sa`, `tools/sxisa_gates_lib.sa`,
  `tools/sxtargets_lib.sa`, `README.md`, `docs/REMAINING_WORK.md`).

`sha256sum -c` on a stale entry is what `true-selfhost-full` reports as
`contract/spec/case integrity check failed`, several minutes into the run and
long after the real cause. Check both manifests before running `./sx ci`.

## One more CI trap: the emulator was never built

`test-native-arm64` and `test-native-riscv64` execute their images under
`tools/sxisaexec`, so it is a genuine dependency of both. It is also
**gitignored**, and the `xc_known` dispatch branch built only `native32`.
On a warm tree the binary happened to exist from `test-sxisaexec`; on a clean
checkout the gate died with `./tools/sxisaexec: not found` (exit 127) and the
message blamed a gate rather than a missing build step. Reproduce with
`rm -f tools/sxisaexec && ./sx target test-native-arm64`.

## The bug this uncovered: `show <double>` breaks as soon as a `make` exists

Not introduced by the stored-double work -- **reproducible on the committed
source**. `show 1.5` compiles and runs alone, but adding any `make`
declaration makes the same program abort with `list index out of range`, and
the abort happens inside the compiler, not the emitted image:

```
make g() -> num {
  give 1
}
show 1.5
```

The shipped fixtures (`fp_show.sa`, `fp_runtime.sa`) contain **no `make`**,
so this never showed up in the gate that pins the double output. It is a
hole in the accepted surface, not a regression.

Traced so far: the abort is after `dbl_reserve()` returns and after the first
store instruction is encoded, so it is not the work-area allocation and not
the byte encoders. Forcing `dbl_reserve()` early does not fix it. Instrumenting
`emit_show_double` changes *which* statement reports the failure, which points
at position-sensitive state rather than a single bad index.

At most 8 `make`s are permitted in a v1 body, so the trigger is the presence
of at least one lifted function body at all.

**Root cause, found:** the `%g` routine's call site was pushed into
`call_patch` with `call_patch = push(call_patch, len(code) + 1)`. That list is
read as strictly `(site, callee-index)` PAIRS:

```
while cs < len(call_patch) {
  patch_call(code, arch, call_patch[cs], fn_off[call_patch[cs + 1]])
  cs = cs + 2
}
```

A single entry therefore makes `call_patch[cs + 1]` read past the end -- but
only when that loop runs, which is exactly when `fnu > 0`, i.e. when a `make`
exists. That is the whole signature of the bug: fine alone, dead with a `make`.
The earlier probe results were consistent with this and I misread them;
instrumenting the routine moved the pair count around, which is why the
reported statement kept changing.

**Fix:** the `%g` call sites moved to their own `dbl_calls` list, and the loop
that patches them reads it. `call_patch` is left holding only real pairs. The
global was paid for by retiring `chr_show_slot` into `concat_show_slot`: both
name the same hidden 8-byte show pair and neither form can nest in the other,
so they became one `show_pair_slot`. `tools/native32.sa` stays at 248
functions and 64 globals.

`selfhost/native32_tests/fp_with_make.sa` now covers this: a stored double, a
literal double and a `make` in one program.
