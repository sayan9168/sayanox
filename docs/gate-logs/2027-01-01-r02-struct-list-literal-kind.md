# R02 — list-field literal rebind element kind (2027-01-01)

Scope on `main` after PR #205 (`d6d022c` merge); gates run locally
before this log was committed.

## Findings

* A list field rebound from a list literal whose elements carry a
  double trigger (a decimal or bigint literal, a double variable,
  guarded run-time arithmetic, a double-returning call, or a double
  struct-field read) refused in native32 ("a list of doubles is not
  supported, because a list element is one 32-bit word") where the
  C lanes accept it. The literal built aside under a temp mirroring
  the destination field's old mark, so any double element refused.
* The mark sync landed for the call/variable forms in the previous
  slice had a round-trip defect: syncing a field back up to double
  appended a mark only when none existed, so a field synced down to
  integer and then reseated onto a double value kept the integer
  mark and read its elements through the one-word path -- a wrong
  answer (`1.07322e+09` for `2.5`), not a refusal. Found by probing
  the round trip before this slice's work.
* `list_has_decimal` treated every `.` as a decimal point, so a
  dotted integer element (`[q.n + 1]`, in a named list, a struct
  constructor field, or a field rebind) refused as a double list.
  A decimal point stands between two digits; a dot after a name is
  a field selector.

## Probes (observed)

* Matching the C lane (gen2 oracle) after the fix: decimal and
  mixed literal elements, a double variable element, a bigint
  element, guarded arithmetic elements in a body (`[v / 2, v * 3]`),
  a double-call element, a double field read element (`[q.x, 4]`),
  integer elements onto a double field, a nested field, and the
  variable round trip in both orders.
* Pre-existing permissive corners, unchanged and not fixtured:
  indexed-read list elements (`[ys[1], 4]`) and `len(...)` elements
  are accepted by native32 where gen2 refuses them, named and
  field alike; gen2 also refuses `show` arithmetic over nested
  field reads native32 accepts.

## Changes

* `tools/native32.sa`: `sync_list_mark` now writes the mark entry
  in place in both directions (`fn_names_set` with 2 or 0), so a
  field can sync down and back up. `list_has_decimal` requires a
  digit on both sides of the dot. The list-field literal rebind
  dispatch kinds the literal from its elements (decimal via the
  precise check, `expr_fp_walk`, `dbl_elem_wide`, and the new
  `lit_elem_dotted_double` for plain double field reads) and syncs
  the field mark before mirroring it onto the temp, so the temp
  builds at the literal's kind and the reseat lands there.
* Fixtures: new `struct_list_field_literal_kind` (i386 8868;
  arm64 22868, rv64 25256), gen2-oracle checked as a whole file.
  `refuse/list_field_rebind_double` became a legal program and is
  replaced by `refuse/list_field_rebind_string` (a string variable
  as a list element, refused in both lanes), so the refusal matrix
  stays 159. Existing struct fixture images are byte-identical
  unless the precise decimal check re-kinds a dotted element (none
  of the pinned fixtures carry one).

## Gates (local)

* `test-native32` — run with this slice.
* `test-doc-claims`, `verify-entry` — run with the docs/manifest
  refresh in this slice.
* Refusal matrix 159; census 1,321 `.sa` / 9,864,225 B with this slice
  staged.
