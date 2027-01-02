# R02 — list-field reseat element-kind sync (2027-01-01)

Scope on `main` after PR #208 (`533ad3e` merge) with PR #205 still
open; gates run locally before this log was committed.

## Findings

* A list-field rebind from a `-> list` call (or a variable) whose
  element kind differs from the field's scan mark refused in
  native32 ("a list field and its new value must have the same
  element kind") where the C lanes accept it. The common case is
  a callee whose list widens only through an arithmetic element
  (`[v, v + 1]`): the scan marks the callee's return double, the
  destination field was built integer, and the rebind refused.
* The literal rebind form keeps its refusal on the same shape
  (a double literal onto an integer field builds through a
  mirrored mark and refuses the decimal element) -- a documented
  divergence, pinned by `list_field_rebind_double`.

## Probes (observed)

* Matching the C lane (gen2 oracle) after the fix: an
  arithmetic-element double call onto an integer field, a double
  variable onto an integer field, an integer call onto a double
  field, and the double call rebind inside a body (`show` reads).
* Documented divergence, unchanged: giving a just-synced double
  field's element from an integer-shaped make still refuses (the
  scan fixed the make's give shape before the sync; the named
  double-list form of the same program works because the scan
  saw the double from the start). String elements refuse in
  both lanes.

## Changes

* `tools/native32.sa`: new `fn_names_set` (the list-table entry
  move over `fn_names`) and `sync_list_mark`, which sets a list
  field's scan mark to the reseated value's element kind.
  `emit_list_field_call_reseat` and `emit_list_field_reseat`
  sync instead of refusing on a kind mismatch; the literal
  form's mirrored-mark build is unchanged. Reads after the
  rebind take the new kind's element path; statements emitted
  before it keep the old mark.
* Fixtures: new `struct_list_field_reseat_kind` (i386 8612;
  arm64 22868, rv64 25256), gen2-oracle checked.
  `refuse/list_field_call_kind` became a legal program and is
  replaced by `refuse/list_field_call_str` (a `-> list` call
  returning string elements, refused in both lanes), so the
  refusal matrix stays 159. Existing struct fixture images are
  byte-identical.

## Gates (local)

* `test-native32` — run with this slice.
* `test-doc-claims`, `verify-entry` — run with the docs/manifest
  refresh in this slice.
* Refusal matrix 159; census 1,320 `.sa` / 9,858,313 B with this slice
  staged (rebased onto PR #210).
