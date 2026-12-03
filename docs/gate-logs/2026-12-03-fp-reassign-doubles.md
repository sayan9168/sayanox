# Reassigning a stored double (2026-12-03)

Increment: `hold a = 1.5` then `a = 0.125` or `a = b` where both hold doubles now works on i386. The slot layout is the same 8-byte pair a stored double already used: low word at `slot`, high word at `slot+4`, with a kind marker beside the name (`1` = string, `2` = double).

Scope decision: **i386 only**. AArch64 and RV64IM have no x87 unit and no formatter, so they still refuse any stored double by name, and therefore also refuse a reassignment that would need that slot.

## Assignment path

Before this, the rebinding path had no decimal check: `f = 0.125` fell through to the integer path, parsed the digits as a number and wrote only the low word, printing `1073217536`. The hold path had been fixed earlier to refuse a decimal literal on a non-double, but the assignment path had been left as a hard refusal (`a double can be stored with hold but not reassigned`). 

Now the assignment path does the same `is_decimal_literal` check the hold path does, but only when the target is a double slot (`kind 2`). A string slot (`kind 1`) still only accepts string forms, and a numeric slot only numeric expressions. Any cross-kind is refused with the existing `a variable cannot change between numeric and string values` diagnostic.

- `a = 0.125` where `a` is a double: `assign_dbl = 1`, `act = 26`, emit `fp_literal(text,4)` at `slot` and `fp_literal(text,5)` at `slot+4`, exactly like `hold` does.
- `a = b` where both are doubles: `assign_alias = 1` with source kind `2`, `act = 12`, copy 8 bytes through the accumulator.
- `f = 0.125` on `arch != 0` is refused with `storing a double is not supported on this target yet; only i386 has a floating-point unit`, same as `hold`.

The 8-byte memory model is unchanged; only the writer is new. AArch64 and RV64IM still refuse the store, and a reassign on those targets is refused for the same reason.

## Evidence

- Fixture `selfhost/native32_tests/fp_reassign.sa`, 11 lines: literal reassignment (`1.5` -> `0.125`), alias copy (`2.5` -> `3.75`), frame-local literal and alias (`3.75` -> `-1.5`), and a static re-show after a `make` call.
- Output is byte-identical to the i386 oracle: `fp_reassign.want` holds those 11 lines.
- i386 image size pinned at **8464** bytes. Existing pins unchanged: `fp_stored` 8456, `fp_runtime` 8425, etc.
- `test-native-arm64` and `test-native-riscv64` assert the refusal rather than assume it: compiling `fp_reassign.sa` fails with the same `storing a double is not supported` diagnostic.
- Refusal matrix 106 -> **105**: `refuse/fp_double_rebind.sa` became a legal program and was deleted; its form is now the first two lines of the new fixture.

Still refused: a list of doubles, a double as a parameter or return, a double in an arithmetic expression, and string/numeric cross-kind assignments.
