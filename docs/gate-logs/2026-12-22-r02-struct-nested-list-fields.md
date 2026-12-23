# R02 nested/list struct fields on all three targets (2026-12-22)

## What changed

`tools/native32.sa` now accepts two new struct field kinds:

| kind | initializer | reads |
| --- | --- | --- |
| nested struct | `B { A { 2 } }`, `inner: A { n: 3 }` (positional/named, top level and in a body) | `b.inner.n` chained, in arithmetic, in a `give`, string field inside a nested value |
| list | `P { 1, [4, 5, 6] }`, `xs: [9, 10]` (positional/named, top level and in a body) | `p.xs[i]`, `len(p.xs)` |

- The nested initializer calls `emit_struct_value` recursively under the full
  `name.field` key, so the sub-struct registers `name.field.sub` names
  itself; `name.field` stays unbound, which keeps the whole-struct-value
  refusal for free. Field kinds gained codes 3 (nested) and 4 (list) in the
  packed ordinal.
- A list field allocates its fixed element block in fresh storage (data
  segment at top level, frame words in a body -- the struct's own word for
  the field stays unused, like a string field's) and registers
  `listnames |name.field=count|`, so the existing `len` and index paths work
  unchanged. `push` still requires a bare list name, exactly as the C lanes
  require, and a field list is never growable.
- `list_element_end` now tracks `{}` alongside `()` and `[]`, so a nested
  value's inner commas never split the outer field list. No existing caller
  had braces in its input, so the change is inert for them.

## Lanes

All three C lanes (seed-min, gen2, native_aot) accept both shapes and print
the same bytes; whole-struct `show` of a nested or list field is refused by
all three with the same wording (`cannot show struct 'b': field 'inner' is a
nested struct field` / `... is a list field`), and those two refusals are
pinned on the C lanes by `verify_c_lane_refusal`. Divergences kept as
documented native32 refusals: struct/list field assignment and
`b.inner.n = 5` (gen2 and seed-min accept, native_aot refuses -- not the
common denominator), a whole nested value in an expression, a struct variable
as a field value (`B { a }`), an empty list field (the C lanes accept it,
native32's empty-list rule keeps it refused) and `push(p.xs, ...)` (all
lanes refuse).

## Fixtures

| fixture | oracle | notes |
| --- | --- | --- |
| `struct_nested.sa` / `.want` (8 lines) | six-way, frozen `.want` from the seed-min lane | i386 pin **8555**, reviewed AArch64/RV64IM goldens |
| `struct_list_field.sa` / `.want` (10 lines) | six-way | i386 pin **8268** |
| nine new `refuse/` controls | native32 refusal matrix **141 -> 149** | `struct_nested_value.sa` became a legal program and was deleted; its form lives in `struct_nested.sa` |

## Gates (all green)

| command | result |
| --- | --- |
| `./sx target test-native32` | green -- matrix 149, pins 8555/8268, wants matched |
| `./sx target test-native-arm64` | green -- goldens + cross-ISA data compare |
| `./sx target test-native-riscv64` | green |
| `./sx target test-sxisaexec` | green -- two six-way rows + two C-lane refusal pins |
| `./sx target test-doc-claims` | green (census updated for the new fixtures) |
| `./sx target test-trust-anchor` | green |
| `./sx target test-boot` | green |
| sha repin | outside-in: `docs/full-language-v1.sha256` first, then `bootstrap/sx.sha256`; `sha256sum -c` all OK |

## Defects found on the way

1. **`list_element_end` split a nested value at its inner comma**, so
   `B { v, A { v, v + 1 } }` reached the initializer as `A { v` and failed
   with "struct value needs a closing '}'". Fixed by tracking brace depth in
   the shared splitter.
2. **Whole-struct-value reads had to stay unbound**: registering `b.inner`
   as a name would have made `hold inner = b.inner` silently read the first
   word of a multi-field nested value. The recursive initializer registers
   only `b.inner.<sub>`, so the partial path fails as an unknown numeric
   struct field -- the documented whole-struct-value boundary.
