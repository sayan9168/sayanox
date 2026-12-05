# New Standard Library Modules (December 2026)

These modules were added and should be registered in the main `docs/STDLIB.md` table.

## Registered modules

| Module | Helpers | Backends | Gate |
|---|---|---|---|
| `stdlib/sxlog.sa` | Lightweight structured logging + simple key=value config (`sxlog_set_level`, `sxlog_debug/info/warn/error`, `sxcfg_parse`, `sxcfg_get`, `sxcfg_has`) | seed-min, gen2, native | `test-stdlib-next` |
| `stdlib/sxretry.sa` | Retry helpers with linear / exponential backoff (`sxretry_linear`, `sxretry_backoff_ms`, `sxretry_ok`, `sxretry_clamp_attempts`) | seed-min, gen2, native | `test-stdlib-next` |
| `stdlib/sxcli.sa` | Lightweight CLI argument helpers (`sxcli_count`, `sxcli_get`, `sxcli_has_flag`, `sxcli_get_opt`, `sxcli_has_args`, `sxcli_print_usage`) | seed-min, gen2, native | `test-stdlib-next` |
| `stdlib/sxbn.sa` | Bengali helpers: number-to-words (0-99) + greeting (`sxbn_num_to_words`, `sxbn_digit_word`, `sxbn_hello`, `sxbn_supported`) | seed-min, gen2, native | `test-stdlib-next` |

## Examples

- `examples/sxlog_demo.sa`
- `examples/sxretry_demo.sa`
- `examples/sxcli_demo.sa`
- `examples/sxbn_demo.sa`

## Note

The main `docs/STDLIB.md` was temporarily overwritten during registration.
Please restore it from commit `6ca202eef4cf90ab759c68adde1aa5eb5de85a30` (or earlier good version) and insert the four rows above after the `data_analysis.sa` entry.
