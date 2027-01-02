# R02 — numeric kind-changing struct assignment (2027-01-01)

Scope on `main` after PR #208 (`533ad3e` merge) with PR #205 still
open; gates run locally before this log was committed.

## Findings

* A whole-value struct assignment whose numeric field kinds differ
  (integer destination, double source, or back) refused in native32
  ("struct assignment field kinds differ ... (hold a fresh copy
  instead)") where the C lanes accept it. The refusal was correct
  when it landed: copying by the source kind only published half a
  pair into a one-word destination. The scalar field-assignment
  path already upgraded a one-word field to a pair slot in place;
  the whole-value paths did not.
* A string-kind change refuses in both lanes (the type table
  refuses at literal build time; the C lanes refuse the field used
  with two value kinds), and keeps its refusal.

## Probes (observed)

* Matching the C lane after the fix: integer-to-double and
  double-to-integer in the variable, call and literal forms;
  nested and deep fields; in-body (frame) reseats; a round trip
  (integer -> double -> integer, the other variable untouched);
  reads before and after the change (`show a.x` on both sides)
  and arithmetic over the changed field.
* Refused by name, as the C lanes refuse: a string field assigned
  a number (variable and call forms).

## Changes

* `tools/native32.sa`: new `strnames_set`/`strnames_del` (the
  list-table entry moves over the string table) and
  `fresh_word_slot`. `emit_struct_assign`,
  `emit_struct_call_assign` and `emit_struct_literal_copy` reseat
  a numeric kind change instead of refusing: integer receiving
  double moves the field binding onto a fresh pair slot
  (`temp_pair_slot`) with its kind entry set to 2; double
  receiving integer moves it onto a fresh word slot with the kind
  entry removed. The pre-change code keeps reading the old slot,
  the post-change reads take the new binding.
* Fixtures: new `struct_assign_kind_change` (i386 8905; arm64
  22868, rv64 25256), gen2-oracle checked.
  `refuse/struct_assign_kind_mismatch` and
  `refuse/struct_assign_call_kind_mismatch` became legal programs
  and now pin the string-kind change both lanes refuse, so the
  refusal matrix stays 159. Existing struct fixture images are
  byte-identical.

## Gates (local)

* `test-native32` — run with this slice.
* `test-doc-claims`, `verify-entry` — run with the docs/manifest
  refresh in this slice.
* Refusal matrix 159; census 1,320 `.sa` / 9,858,313 B with this slice
  staged (rebased onto PR #210).
