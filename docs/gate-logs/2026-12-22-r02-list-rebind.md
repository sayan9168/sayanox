# R02 whole-list rebinding on all three targets (2026-12-22)

## What changed

`tools/native32.sa` accepts an assignment to an existing list name, matching
the C lanes' pointer copy:

- **`b = a`** points b at a's storage. A growable source shares the
  descriptor (capacity, pointer, length), so a later push through either name
  grows the same list; a fixed source shares its element slots and constant
  length. The name table and the four list-table entries are replaced in
  place (`listnames_set` / `listnames_del` / `name_set_slot`), because
  `slot_of` answers the first match.
- **`b = [..]` / `b = []`** point b at a fresh growable literal -- the list
  `hold b = [..]` would have declared -- with a new first word reserved
  (data at top level, one frame word in a body) before `emit_list_grow_init`
  and the per-element `emit_list_append` path run. The old descriptor entries
  are dropped first, or a stale length slot would be read back.
- A read compiled **before** the rebinding keeps the old storage: the walk
  re-points the tables in source order, and already-emitted loads keep their
  slots, exactly like the C lanes' runtime pointer store.
- **Double lists** carry their kind through the assignment both ways, so
  `db = da` shares da's eight-byte descriptor and reads take the runtime-FP
  path.

Both whole-program pre-scans follow the new edges (fixed point, so chains
converge):

1. `list_literal_needs_growth` treats `b = a` as an alias of a, so a literal
   born behind a grows when pushed through b -- otherwise an in-body
   `push(h, 9)` through a rebound fixed list failed with "push requires a
   descriptor-backed list".
2. `dbl_scan_scope` retypes both names from `b = a`, the way `hold b = a`
   already did -- otherwise `db = da` refused a kind match that the C lanes
   accept.

Refusals that stay: a list given a non-list value (`xs = 3`), a redeclaration
(`hold xs = ...` twice), a `hold` that changes a scalar to a list, and a
`hold`-walk rebinding of an existing name.

## Fixtures

| fixture | oracle | i386 size | output |
| --- | --- | --- | --- |
| `list_rebind.sa` | gen2 C lane + cross-ISA data compare | 8784 | `0 4 4 9 2 8 4 3 5 4 3 30 4 40 20 4 0 1 5 4 9 2 8 0` |
| `list_rebind_double.sa` | runtime-FP oracle (target-specific helper data) | 8824 | `3 3.5 4 4.5` |

`list_rebind` covers the top level, a `make` body, fixed and growable
sources, a literal rebind that grows afterwards, an empty rebind and the
before/after read order; `list_rebind_double` covers `db = da` and a push
through the rebound name. Every form answers byte-for-byte the same on i386,
AArch64 and RV64IM (`sxisaexec`), and the seed-min C lane agrees with the
gen2 oracle. Both images are repeatable.

## Gates (all green)

| command | result |
| --- | --- |
| `./sx target test-native32` | green — both fixtures wired (`xc_text_oracle` + `fx_names`), i386 pins 8784 / 8824 |
| `./sx target test-native-arm64` | green — cross-ISA data compare passes for `list_rebind` |
| `./sx target test-native-riscv64` | green |
| `./sx target test-sxisaexec` | green |
| `./sx target test-fn-budget` | green |
| sha repin | outside-in: `docs/full-language-v1.sha256` first, then `bootstrap/sx.sha256` (it pins the first file); `sha256sum -c` all OK |
| `./sx target test-trust-anchor` ×2 | green |
| `./sx target test-doc-claims` | green after the census update (LINGUIST/R07: 1,089 .sa files / 8,364,847 bytes — the two new fixtures moved the total) |
| `./sx target test-boot` | green |

## Defects found on the way

1. **Bare helper calls.** `listnames_set(word, rcap)` without holding the
   result made the bootstrap compiler fail with a scope error
   (`assignment: 'dbl_st' does not exist yet`) — the seed-min rule is "hold
   call results first". Every helper call in the new dispatch now binds its
   result.
2. **Both pre-scans missed assignment edges.** The growth scan only followed
   `hold b = a`, so an in-body push through a rebound list hit
   "push requires a descriptor-backed list"; the double-kind fixed point only
   followed holds, so `db = da` refused a kind match the C lanes accept.
   Both now propagate across `b = a` lines inside the same fixed-point loop.
3. **Double fixtures cannot share a cross-ISA data comparison.** The
   no-x87 images carry extra helper data, so the double form joined the
   runtime-FP oracle family (like `list_literal_grow`) and the int-only
   fixture keeps the stronger data-byte comparison.
