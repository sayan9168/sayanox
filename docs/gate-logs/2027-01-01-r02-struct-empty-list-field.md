# R02 — empty struct list fields (2027-01-01)

Scope on `main` after PR #208 (`533ad3e` merge) with PR #205 still
open; gates run locally before this log was committed.

## Findings

* An empty list field literal refused in native32 ("an empty list
  literal is not supported in native32") both at construction
  (`P { [] }`) and at a rebind (`a.xs = []`), where the C lanes
  accept it. Named empty lists already worked (the growable path
  registers a real capacity and a dynamic length word).
* The refusal hid behind two mechanisms: the struct list-field
  builder refused count 0 outright, and every list-recognition
  check (`slot_of(listnames, name) > 0`) treated a count-0
  registration as "not a list", so `len(a.xs)` fell through to the
  string path ("len() requires a string variable") even with the
  builder refusal lifted.

## Probes (observed)

* Matching the C lane after the fix: empty construction (direct
  and nested fields), `len()` of an empty field, mixed fields
  (`P { [], 3 }`), empty-to-nonempty and nonempty-to-empty
  rebinds, a copy of an empty-field struct, an assigned nested
  literal replacing an empty field, and in-body empty builds
  (frame slots, dynamic length word zero-stored at runtime).
* Documented divergence, unchanged: reading or writing past the
  end of an empty list prints nothing and exits 0 here where the
  C lanes print their runtime "sx: list index" error -- the same
  on named empty lists, so it is not struct-specific.
* String-element list fields refuse in both lanes (kept pinned).

## Changes

* `tools/native32.sa`: `emit_struct_value`'s list-field branch and
  `emit_temp_list_literal` no longer refuse count 0; an empty
  field reserves one placeholder word plus a dynamic length word
  under its `#name` key (zero-stored at runtime in a frame), and
  registers the `#` entry. List recognition in the `len()` path,
  the expression index-read path, `mirror_list_marks`,
  `emit_struct_literal_copy`, `emit_struct_copy` and
  `emit_struct_assign` now also accepts a `#` entry as list
  evidence; `emit_struct_copy` transfers the `#` entry to the
  destination.
* Fixtures: new `struct_empty_list_field` (i386 8556; arm64
  22868, rv64 25256), C-lane-oracle checked.
  `refuse/struct_list_field_empty` became a legal program and is
  replaced by `refuse/struct_string_list_field`, so the refusal
  matrix stays 158. Existing struct fixture images are
  byte-identical.

## Gates (local)

* `test-native32` — run with this slice.
* `test-doc-claims`, `verify-entry` — run with the docs/manifest
  refresh in this slice.
* Refusal matrix 158; census 1,320 `.sa` / 9,858,313 B with this slice
  staged (rebased onto PR #210).
