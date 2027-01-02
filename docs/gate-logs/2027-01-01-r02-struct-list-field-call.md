# R02 — list-field rebind from a `-> list` call (2027-01-01)

Scope on `main` after PR #208 (`533ad3e` merge) with PR #205 still
open; gates run locally before this log was committed.

## Findings

* A list field rebound from a `-> list` call refused in native32
  ("a list struct field cannot be reassigned") where the C lanes
  accept it, at the top level and in a frame. The literal and
  variable rebind forms landed with struct literal assignment;
  the call form was missing.
* The callee publishes a (capacity, length, base) triple in the
  shared result area; a named list call-hold binds a three-word
  descriptor holding that triple. The field reseat reuses the
  same binding under the field's entries.

## Probes (observed)

* Matching the C lane after the fix: top-level integer and double
  call rebinds (`len()` and element reads), an in-body rebind
  (frame descriptor), and a variable parameter element.
* Refused by name: a double call onto an integer field (the
  element kind is fixed by the scan). A call whose list widens
  only through an arithmetic element (`[v, v + 1]`) is marked
  double by the scan here and refuses the same way, where the C
  lanes keep the integer kind -- the widening decision is the
  scan's, recorded here as a divergence.
* `push` through a struct list field stays refused in both lanes.

## Changes

* `tools/native32.sa`: new `emit_list_field_call_reseat` verifies
  the element kind against the field's scan mark (the callee's
  scanned return kind via `dbl_ret_list_is_double`), allocates a
  three-word descriptor (frame words in a body), copies the
  published triple into it through `emit_list_call_value`, and
  reseats the field's name and `@`/`#`/`!` entries onto it. The
  list-field dispatch gains the `-> list` call form beside the
  literal and variable forms.
* Fixtures: new `struct_list_field_call` (i386 8540; arm64 22868,
  rv64 25256), C-lane-oracle checked. Refusal matrix 158 -> 159
  (`refuse/list_field_call_kind`); the sxisa pin and the sxaudit
  boundary text follow. Existing struct fixture images are
  byte-identical.

## Gates (local)

* `test-native32` — run with this slice.
* `test-doc-claims`, `verify-entry` — run with the docs/manifest
  refresh in this slice.
* Refusal matrix 159; census 1,320 `.sa` / 9,858,313 B with this slice
  staged (rebased onto PR #210).
