# December 2026 standalone stdlib additions

These four modules are registered in the [main standard-library
inventory](STDLIB.md#standalone-and-example-only-modules). They currently have
runnable examples, but **no literal reference from maintained `tools/` or
`selfhost/` acceptance sources**. Do not label them with `test-stdlib-next` or a
three-backend pass until they have been wired into frozen acceptance fixtures.

| Module | Source-level scope | Example | Maintained acceptance |
| --- | --- | --- | --- |
| `stdlib/sxlog.sa` | Global-level text logging (`sxlog_*`) and simple `key=value` config (`sxcfg_*`) | [`sxlog_demo.sa`](../examples/sxlog_demo.sa) | Not wired |
| `stdlib/sxretry.sa` | Linear/exponential retry-delay and attempt-clamping calculations; no sleeping scheduler | [`sxretry_demo.sa`](../examples/sxretry_demo.sa) | Not wired |
| `stdlib/sxcli.sa` | Lightweight flag, option, positional and usage helpers over `arg_count`/`arg` | [`sxcli_demo.sa`](../examples/sxcli_demo.sa) | Not wired |
| `stdlib/sxbn.sa` | Bengali greeting and number-to-words helpers for 0–99 | [`sxbn_demo.sa`](../examples/sxbn_demo.sa) | Not wired |

R07 follow-up for each module: add independent expected-output and malformed/
boundary fixtures, compile and execute on the promised backends, document caps
and global-state behavior, and run fresh guarded CI before moving its row to the
maintained table.
