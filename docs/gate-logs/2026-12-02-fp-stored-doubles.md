# A double stored in a variable (2026-12-02)

Increment: `hold x = 1.5` now stores a real 8-byte double on i386 and `show x`
prints it with the same `%g` routine the run-time literal path uses.

Scope decision, stated up front: **i386 only**. AArch64 and RV64IM have no x87
unit and no formatter of their own, so they refuse a stored double by name
rather than emit an image that would print two raw words. Doubles as a list
element, a call argument or a return value remain refusals.

## The slot

A variable slot was one 32-bit word. It is now the same 8-byte shape a string
variable already had -- a `(low, high)` pair where a string keeps
`(pointer, length)` -- so the *storage* did not need a new memory model, only a
kind marker and a reader:

| Kind | Meaning | Written by |
| --- | --- | --- |
| `1` | string pair `(pointer, length)` | string literal, `concat`, `chr`, `-> str` call, alias of a string |
| `2` | double pair `(low word, high word)` | `hold x = 1.5`, alias of a double |

The kind lives in the **value** of the existing `strnames` table (it used to be
a plain membership list, `1` for "is a two-word variable"). `tools/native32.sa`
is bounded at 64 top-level globals and 256 `make` functions; a separate
`dblnames` table would have been a 65th global, so the encoding went into the
value instead. Both ceilings are unchanged: 250 functions, 64 globals.

Addressing is uniform. A static slot is a data-segment index; a frame slot is
`fn_frame_mark - 4 * words`, i.e. already a **byte displacement** -- so the high
word is `slot + 4` in both cases, and one rule covers frame locals and statics.

## Write path

`hold x = <decimal literal>`:

1. `is_decimal_literal` on the magnitude. A leading `-` is stripped into
   `dblmag` first, because the legacy predicate rejects a sign -- missing this
   was a real bug during development, where `hold d = -2.5` fell through to the
   integer path and printed `-1074003968`.
2. On i386, `act = 26`. The emit block pushes `fp_literal(text, 4)` and stores
   it at `slot`, then `fp_literal(text, 5)` at `slot + 4`. Nothing is folded and
   nothing is recomputed later.
3. `fp_literal` handles the sign: part 3 negates, part 5 adds `2147483648`
   (the sign bit of the high word), every other part recurses on the magnitude.

`hold b = a` where `a` is a double copies both words and, importantly, the
**kind** -- otherwise `show b` takes the string path and prints nothing. The
frame and static branches each compute their kind from the source variable.

## Read path

`show x` finds `slot_of(strnames, x) == 2` and calls the new
`emit_show_double_at(slot)`: load `slot + 4`, then `slot`, into the shared x87
work area at `dbl_base + 28` / `dbl_base + 24`, then call the same formatter.
The formatter tail that `emit_show_double` (the run-time literal path) already
had was extracted into `make emit_dbl_format()`, so there is **one** `%g`
routine and **one** call site builder, with two feeders.

## Two wrong answers found while testing this

Both were pre-existing and both are now line-numbered refusals.

1. **`v = 1.5` on a variable declared `hold v = 3`** compiled and printed
   `1073217536`. The assignment path had no decimal check, so the digits were
   parsed as an integer and written into the low word of a 4-byte slot. This is
   the same class of silent half-value bug the `hold` refusal existed to
   prevent, and the assignment path had simply been missed. Now:
   *"a double can be stored with `hold` but not reassigned, because a variable
   cannot change between numeric and string values"*.
2. **`show f + 1` on a stored double** reported *"string variable 'f' used as a
   number"*. The 8-byte pair made the variable look like a string to the
   operand reader. Now: *"double variable 'f' cannot be used in an arithmetic
   expression yet; a double can be shown but not operated on"*.

## Evidence

- Fixture `selfhost/native32_tests/fp_stored.sa`, 9 lines: static positive,
  small, long fraction, negative, copy alias, a frame local (positive and
  negative), a static double re-shown **after** a `make` call (the frame must not
  disturb the static slot), and the long fraction again.
- Output is **byte-identical to the C lane**: generated with
  `./bootstrap/sxc_native.bin`, run, and compared with `cmp` against the native
  image's output. `fp_stored.want` holds those 9 lines.
- i386 image size pinned at **8456** bytes. Existing pins are unchanged:
  `fp_show` 8424, `fp_runtime` 8425, `fp_with_make` 8336.
- `test-native-arm64` and `test-native-riscv64` assert the *refusal* rather than
  assume it: they compile `fp_stored.sa` and require a non-zero exit
  (*"storing a double is not supported on this target yet; only i386 has a
  floating-point unit"*).

## Refusal matrix

105 → **106**. `refuse/fp_double_variable.sa` (`hold x = 1.5`) became a legal
program and was deleted -- it is now the positive fixture above. Two refusals
replace it, both for the wrong answers found here:
`refuse/fp_double_rebind.sa` and `refuse/fp_double_arith.sa`.

Still refused, unchanged: a list of doubles
(*"a list of doubles is not supported, because a list element is one 32-bit
word"*), a double in argument position
(*"unknown numeric struct field 'd1.5'"*), and storing a double on the two
non-x87 targets.

## Honest limits

- **i386 only.** No formatter exists for AArch64 or RV64IM.
- **A stored double cannot be reassigned**, used as an arithmetic operand, put
  in a list, passed as an argument or returned. `show x` and `hold b = x` are
  the two things you can do with one.
- **A double is not `num` for typing purposes** yet; it is its own slot kind.

## Gate exit codes

`test-native32`, `test-native-arm64`, `test-native-riscv64`,
`test-native-sxdefs`, `test-doc-claims`, `test-sxisaexec` and `./sx
verify-entry` all exit 0 on this tree. `docs/full-language-v1.sha256`,
`bootstrap/sx.sha256` and `bootstrap/native.sha256` were re-pinned; the three
new fixture files were added to the full-language manifest.
