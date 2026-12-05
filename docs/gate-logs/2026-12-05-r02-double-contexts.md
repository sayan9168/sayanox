# 2026-12-05 — a double in an integer position, pinned (R02, native32)

## What landed

* **Five fixtures pin the integer positions a double can reach**, with the gen2
  C lane as the oracle and the image's own output checked on i386. All five are
  in `refuse_no_x87/` (9 -> 14), because AArch64 and RV64IM refuse each by
  name. **The compiler did not change in this step**; the i386 answers were
  already the C lanes' answers, they were only unpinned.
* **An index** (`fp_double_index.sa`, 8524 bytes on i386, 9 output lines): the
  index is truncated toward zero and a negative index is normalised from the
  end afterwards, exactly as an integer index is. `xs[1.5]` reads element 1
  (`20`), `xs[2.0]` element 2 (`30`), `xs[0.5]` element 0 (`10`),
  `xs[0 - 1.5]` the last (`30`), `xs[0 - 2.5]` the middle (`20`); an indexed
  store `xs[1.5] = 99` writes element 1; a string byte `s[1.5]` is `b` (`98`)
  and `s[2.0]` is `c` (`99`).
* **`chr`** (`fp_double_chr.sa`, 8472 bytes, 6 lines): the code is truncated
  toward zero and its low byte is the cell. `chr(65.5)` and `chr(65.0)` are
  `A`, `len(chr(65.9))` is 1, `chr(0 - 65.5 + 130.9)` is `A`, `len(chr(0.9))`
  is 0 and `chr(0.5)` is the empty string.
* **A condition** (`fp_double_cond.sa`, 8468 bytes, 9 lines): a condition is
  true when its value is not zero, so `0.5` and `0 - 0.5` are true, `0.0` is
  false and so is `0 - 0.0` -- a negative zero is still zero. A comparison
  against a double runs on the x87 stack: `while k < 2.5` prints `0`, `1`, `2`
  and leaves `3`.
* **A stored double in a condition** (`fp_double_condvar.sa`, 8452 bytes, 4
  lines): the same rule, read from the variable's 8-byte slot -- `0.5` and
  `0 - 0.5` are true, `0.0` and `0 - 0.0` are false.
* **A numeric variable assigned a double** (`fp_double_intvar.sa`, 8580 bytes,
  5 lines): the slot is an 8-byte double from that point in its scope, so it
  prints `1.5` and its arithmetic runs on the x87 stack (`n + 1` is `2.5`,
  `n * 2` is `3`); a later integer assignment keeps the double slot and prints
  the `%g` spelling of the value (`2`, `3`).

## How it is checked

* `xc_i386_oracle` in `tools/sxisa_gates_lib.sa` states the contract once for
  every program only i386 can answer: the image and its header, the gen2 C
  lane compiled and run as the oracle, and the image's own output. The
  `concat_num_double` block of the previous slice now goes through it too.
* The `refuse_no_x87/` directory pins the other half: every program in it is
  refused by name on AArch64 and RV64IM (14 now), and the same fourteen are
  built on i386.

## What the comparison with the C lane showed

The probe runner's C-lane column was invalid in the previous round (it ran the
gen2 binary without a `./` prefix, so every row read `command not found`). With
that fixed, every context agrees:

| Context | Source | gen2 C lane | i386 | AArch64 / RV64IM |
| --- | --- | --- | --- | --- |
| list index | `xs[1.5]`, `xs[2.0]`, `xs[0.5]` | `20 30 10` | same | refused by name |
| negative index | `xs[0 - 1.5]`, `xs[0 - 2.5]`, `xs[2.9]` | `30 20 30` | same | refused by name |
| index store | `xs[1.5] = 99` | `99 30` | same | refused by name |
| string index | `s[1.5]`, `s[2.0]` | `98 99` | same | refused by name |
| `chr` | `chr(65.5)`, `chr(65.0)`, `len(chr(65.9))` | `A A 1` | same | refused by name |
| `chr`, more | `chr(0 - 65.5 + 130.9)`, `len(chr(0.9))`, `chr(0.5)` | `A 0` (empty) | same | refused by name |
| literal condition | `when 0.5`, `when 2.0`, `when 0.0`, `when 0 - 0.0`, `when 0 - 0.5` | `1 3 2 4 5` | same | refused by name |
| stored condition | `when q` for `0.5`, `0.0`, `0 - 0.0`, `0 - 0.5` | `1 2 4 5` | same | refused (storing a double) |
| `while` | `while k < 2.5` | `0 1 2 3` | same | refused by name |
| numeric assignment | `n = 1.5` then `n`, `n + 1`, `n * 2`, `n = 2`, `n`, `n + 1` | `1.5 2.5 3 2 3` | same | refused (storing a double) |
| `push` of a double | `push(xs, 1.5)` on `[1, 2]` | `1.5 2` | refused | refused |

Two things are *not* covered, deliberately:

* `show 0.5 && 1` and the other value-position chains over doubles. The gen2
  front end rejects the whole statement form (`unexpected '&'`), as it does
  for `show 1 && 1`; the integer form is already pinned by `logic_value.sa`
  with a `native_aot` oracle, and there is no C-lane oracle for the double
  form.
* `push(xs, 1.5)` into a fixed numeric list. i386 refuses it with the
  diagnostic every `push` on a fixed list gets (*"push requires a list
  declared as [] in native32"*), which is the open fixed-list gap, not a
  double-specific one.

## Evidence

* Each fixture was compiled by gen2, linked with
  `cc -std=gnu11 -O2 -Werror=implicit-function-declaration`, run on the host
  for its `.want`, and then built and run on i386: five of five match. The
  AArch64 and RV64IM builds refuse all five by name.
* Sweep: all 861 `(fixture, target)` pairs under `selfhost/native32_tests`
  compiled *and run* with the `6601707` build and with this one, comparing image
  bytes as well as size, output and status. 12 differences, all intended: the
  four `concat` fixtures of the previous slice (12 pairs). The five new fixtures
  are **identical under both tools** -- the same i386 images and the same named
  refusals on AArch64 and RV64IM -- which is exactly what this step claims: the
  answers were already right, they were only unpinned. No pre-existing image
  changed and no golden, size pin or entry pin moved.
* Gates: `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxmod`, `test-fn-budget`, `test-doc-claims` (all exit 0).

## Not closed by this slice

A run-time double on AArch64 or RV64IM is still a named refusal in every one
of these positions. `push` on a fixed list, and a double pushed into one, stay
refused. Integer arithmetic is still 32-bit. R02 is not closed.
