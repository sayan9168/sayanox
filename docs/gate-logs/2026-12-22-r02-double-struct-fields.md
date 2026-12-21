# R02 double struct fields on all three targets (2026-12-22)

## What changed

`tools/native32.sa` accepts a double in a struct field everywhere the C lanes
do: the initializer (a decimal literal or a double variable), an assignment
(the field upgrades from its one word to the 8-byte pair; a later integer
converts to `(value, 0)`), a field read (`show p.x`, `p.x + p.y` through the
runtime-FP path) and the whole-struct `show p`, which prints `p.x=1.5` beside
the numeric fields.

Mechanics:

- The field's pair lives in its own slot the way a string field's pair does
  (`temp_pair_slot()`), and the name table records the double kind
  (`strnames` entry `=2`), so every read takes the runtime-FP path.
- A first double assignment to a one-word field rebinds the name to a fresh
  pair slot (`name_set_slot`, which replaces the entry in place because
  `slot_of` answers the first match) and records the kind; the store is a new
  `act 36` handler that copies both pair words (`act 34` was already the
  `numstr` bind handler).
- An integer assigned to an already-double field converts to `(value, 0)`
  (`emit_int_to_dbl_pair`), so `p.x = 4` after `p.x = 1.5` prints `4`, not
  `1.5` with a stale high word.
- `materialize_dbl_value`'s guard was the bare-name shape, which rejects the
  dot in `p.x`; the registration itself (`strnames == 2` plus a name-table
  entry) is the test now, so `p.x + p.y` lowers.
- Whole-struct `show p` formats a double field through `emit_show_double_at`
  instead of the integer word print; the label loop is unchanged.

Refusals that stay (parity with the C lanes): `len(<double>)`,
`string_eq(<double>, ...)` (the C lanes' `sx_len`/`sx_eq` are type errors on a
double) and a string struct field assigned a double
(`struct_double_string_field`).

## Fixtures

The three controls moved out of `refuse/` (144 → 141) into
`selfhost/native32_tests/` and join the runtime-FP oracle (`fx_names` in
`sxisa_gates_lib`) with their gen2 C-lane `.want` files:

| fixture | output (all targets + C lanes) | i386 size |
| --- | --- | --- |
| `struct_double_field.sa` | `1.5` | 8476 |
| `struct_double_field_assign.sa` | `1.5` | 8476 |
| `struct_double_field_var.sa` | `1.5` `2` | 8484 |

The seed, gen2 and native C lanes all produce the same bytes as i386,
AArch64 and RV64IM (`sxisaexec`), and every image is repeatable. The refusal
count pins moved with the fixtures: `xc_refusals(..., 141)`, sxaudit's p6
needle and the boundary show line (`141 refusals + 8 all-target double-list
controls + 3 double-struct-field controls`).

## Gates (all green)

| command | result |
| --- | --- |
| `./sx target test-native32` | green — refusal matrix 141, the three new controls via the runtime-FP oracle, i386 sizes pinned |
| `./sx target test-native-arm64` | green |
| `./sx target test-native-riscv64` | green |
| `./sx target test-sxisaexec` | green — `SXISAEXEC-PARITY-OK` |
| `./sx target test-fn-budget` | green — 12 accepted fixtures on three ISAs, 22 refusals |
| sha repin | `docs/full-language-v1.sha256` 3 entries changed, `bootstrap/sx.sha256` 1 changed; `sha256sum -c` all OK |
| `./sx target test-trust-anchor` ×2 | green |
| `./sx target test-doc-claims` | green after the census update (LINGUIST/R07: 1,089 .sa files / 8,356,678 bytes) |
| `./sx target test-boot` | green |

## Defects found on the way

1. **act-number collision.** The first handler number chosen (34) was already
   the `numstr(...)` bind handler, so `p.x = 1.5` ran the numstr path with an
   empty `strcall_text` and failed with `'numstr' answers a string`. Both
   handlers were `when act == 34`, so both ran. The double-field store claims
   `act 36`, which was free.
2. **Stale high word.** An integer assigned to a field that already held a
   double took the plain integer store, leaving the previous high word in
   place, so `p.x = 4` after `p.x = 1.5` printed `1.5`. The assignment now
   converts an integer to `(value, 0)` whenever the field's kind is already
   double — the C lanes' implicit conversion.
3. **`is_bare_name` rejects dots.** `materialize_dbl_value` only resolved
   names that are bare identifiers, so `p.x + p.y` failed with
   `unknown name 'p.x'` even though the field was registered. The guard is the
   double-kind registration itself.
