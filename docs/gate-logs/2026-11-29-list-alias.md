# R02 increment 3 — list-variable aliasing on the strict native32 lanes

Date: 2026-11-29
Branch: `arena/9a8509bd-sayanox`
Base: `5c35397` (merge of PR #117)
Predecessor: `docs/gate-logs/2026-11-28-struct-show-c-lanes.md`

## The gap this closes

`refuse/list_grow_alias.sa` was two lines:

```sayanox
hold xs = []
hold ys = xs
```

The strict native32 lanes refused it with *"a whole list is not a value in
native32 (index it, or take `len(...)`)"*. Every C lane accepted it and
**aliased**: the same runtime object, so a push through either name is visible
through the other. That is R02's `dynamic/growing lists` item, minus the growth
limit (see limits).

## What the C lanes actually do

Measured first, because the fix must match rather than invent:

```sayanox
hold xs = []
push(xs, 1)
hold ys = xs
push(ys, 2)
show len(xs)   -> 2
show len(ys)   -> 2
```

`2 / 2` is aliasing. A deep copy would print `1 / 2`. This is now the oracle the
native32 lanes are pinned against.

## Implementation

`tools/native32.sa`: a `hold <newname> = <listname>` whose right-hand side is an
already-declared growable list registers `<newname>` in **both** tables that
describe a list — the capacity entry and the `#`-prefixed length word — and
points `names` at the *same* element base slot. Nothing is emitted and no storage
is allocated.

Two ordering facts mattered and each cost a build cycle:

1. The block must run **before** the generic `hold` slot allocation, because that
   path gives the new name a fresh slot and appends it to `names` first;
   `slot_of` returns the first match, so a later entry was ignored and the alias
   read uninitialised memory (`xs[2]` printed `0`).
2. Registering the name made the *existing* "rebinding a fixed list" check fire
   on the very next statement, because that check asks "is this name already a
   list?". The alias path already finished the statement, so `act == 0` now
   guards the allocation and rebind branches.

A fixed (literal) list has a compile-time length and no length word, so an alias
to one could never share a push; it is refused **by name**:

```
native32: line 2: a fixed list cannot be aliased; declare 'xs' with [] to grow it
```

## Gate wiring

- `refuse/list_grow_alias.sa` became a legal program and was **deleted**. The
  refusal matrix is **106 -> 105**, pinned in `tools/sxisa_gates_lib.sa`.
- `selfhost/native32_tests/list_grow.sa` grew by the alias form and then by a
  loop that fills the shared allocation to the 16-element cap *through both
  names*. That second part is deliberate: a wrong capacity or a wrong length word
  is invisible unless the allocation is bounded and driven to its edge.
- `.want` was produced by the **C lane**, not by native32, then compared.
- `list_grow.arm64.elf` and `list_grow.riscv64.elf` were regenerated (both
  remain 8296 -> 8300 bytes with the extended fixture).
- i386 image size moved **8296 -> 8300** for the added print site.

## Expectation counts per fixture

| Fixture | Lanes | Lines |
| --- | --- | --- |
| `list_grow` | 6 | 12 (`0 2 3 5 3 3 7 3 16 16 999 105`) |
| `list_grow_capacity` | 3 | exit 1, empty output (unchanged, still the 17th push) |

## Negative controls

| ID | Mutation | Result |
| --- | --- | --- |
| NC-1 | alias registered at `alias_slot + 64` (a fresh slot: no real aliasing) | **caught** — `list write independent oracle` mismatch |
| NC-2 | alias reports `alias_cap + 1` (wrong capacity) | **not caught** — the cap word is only read as the bound for the same length word, so ±1 is not observable by output. Recorded as a limit. |
| NC-3 | alias shares element slots but gets a **separate length word** (`alias_dlen + 4`) | **caught** — the image runs and exits 1 (`got 1, want 0`) |

NC-3 is the control that justifies driving the fixture to the cap: before the
cap-filling loop, a separate length word still printed the right numbers for the
first 8 lines.

## Gate results (exit codes)

| Gate | Exit |
| --- | --- |
| `./sx target test-native32` | 0 |
| `./sx target test-native-arm64` | 0 |
| `./sx target test-native-riscv64` | 0 |
| `./sx target test-sxisaexec` | 0 (`6-way ... on list_grow` green) |
| `./sx target test-doc-claims` | 0 |
| `sha256sum -c docs/full-language-v1.sha256` | 0 (299 entries) |
| `sha256sum -c bootstrap/sx.sha256` | 0 (67 entries) |
| `sha256sum -c bootstrap/native.sha256` | 0 (11 entries) |

The full acceptance chain for this increment is recorded on the PR.

## Honest limits

- **native32 still cannot grow past 16 elements.** The 17th push exits 1
  (`list_grow_capacity.sa`, pinned before this change). The C lanes reallocate
  and keep going — measured: 18 pushes print `18 17` on the C lane and exit 1 on
  native32. Aliasing shares the *bounded* allocation; it does not add growth.
  That is the remaining `dynamic/growing lists` gap in R02.
- Aliasing is name-level only. Passing a list to a `make` parameter, returning
  one, or putting one in a struct field is still refused.
- A fixed (literal) list cannot be aliased at all.
- NC-2: the capacity word's value is not observable by output, so a wrong value
  there is not caught by any current fixture.
- **R02 is not closed.** FP lowering, `concat` outside the accepted positions,
  `http_get`/process control and GC remain open, and **R04 (precise GC) stays
  open.**
