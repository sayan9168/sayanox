# Feature matrix

This page describes the **maintained, tested bootstrap path**, not every
prototype in `examples/` or `selfhost/`. The detailed behavior and backend
limits are maintained in [`STATUS.md`](STATUS.md); reproduce them with
`./sx target true-selfhost`, `./sx target gen3`, and `./sx target native-test`.

| Feature | Example | seed-min | gen2 | native AOT |
|---------|---------|----------|------|------------|
| Bindings and output | `hold x = 42`; `show x` | yes | yes | yes |
| Branches and loops | `when x > 0 {}`; `while x < 3 {}`; `else` / `otherwise` | yes | yes | yes |
| Numeric expressions | `+ - * / %`, precedence, parentheses, integer/fractional literals | yes | yes | yes |
| `%` by zero | `show 7 % zero` | diagnostic | diagnostic | diagnostic |
| Functions | `make f(x) { give x + 1 }`, recursion | yes | yes | yes (numeric functions; see limits) |
| C-output FFI | `foreign make f(x: num) -> num` ([details](FFI.md)) | yes | yes | no |
| Lists | `[10, 20]`, `xs[0]`, `len(xs)`, `push(xs, v)` | yes | yes | yes |
| Structs | named fields, strings, nested values and field access | yes | yes | yes |
| Strings | literals, `concat`, `len`, `chr`, `string_eq`, indexing | yes | yes | yes |
| File and argument builtins | `read_file`, `write_file`, `arg`, `arg_count` | yes | yes | yes |
| Modules | `use "file.sa"` textual splice | yes | yes | yes (bounded nesting) |
| Value pipelines | `x \|> f(a) \|> g(1, _, 2)` | yes (`--seed-profile`) | yes | yes (x86-64, i386, arm64, riscv64, IR VM) |
| Lexical state transactions | `trial { ... rewind } otherwise { ... }` | yes (`--seed-profile`) | yes | yes (x86-64, i386, arm64, riscv64, IR VM) |
| Bounded fixed-point loops | `converge x within N { ... } otherwise { ... }` | yes (`--seed-profile`) | yes | yes (x86-64, i386, arm64, riscv64, IR VM) |
| Self-healing invariants | `invariant cond otherwise { ... }` | yes (`--seed-profile`) | yes | yes (x86-64, i386, arm64, riscv64, IR VM) |

All rows mean the tested language subset; backend-specific errors and
extensions are listed in [`STATUS.md`](STATUS.md). `native_aot` is Linux x86-64
only and does not support every construct accepted by the C-generating
compilers. `tools/native32.sa` has a separate, narrower multi-ISA contract.

## Not yet part of the maintained shared subset

These are roadmap items or older experimental syntax, not promises of the
current seed-min/gen2/native toolchain:

- namespaced exports/import aliases: **not planned for the bootstrap dialect**
  (textual use only; see [MODULES.md](MODULES.md));
- versioned module identity/resolution beyond package exact pins;
- unprefixed builtin string conveniences such as `contains`, `starts_with`,
  `ends_with`, `repeat` and `substr` (prefixed stdlib equivalents already exist);
- a complete standard library and richer static types;
- one uniform ownership/precise-GC contract across every backend (the current
  seed-min, gen2 and x86-64 native collectors have different bounded policies;
  the compatibility full seed does not collect; native32 GC remains open);
- full multi-ISA language parity and remote package publishing/hosting.

Some of these appear in old examples or compiler-stage experiments. Their
presence in the repository does not mean they are wired into the maintained
bootstrap path. Contributions should add a regression test to each affected
backend and update `STATUS.md` before they are described as supported.
