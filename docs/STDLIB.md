# Standard library (stdlib/)

**Temporary note (2026-12-05):** This file was overwritten during an automated push. 
Please restore the full content from commit `6ca202eef4cf90ab759c68adde1aa5eb5de85a30`.

New modules to register (also documented in `docs/STDLIB_NEW_MODULES.md`):

| Module | Helpers | Backends | Gate |
|---|---|---|---|
| `stdlib/sxlog.sa` | Lightweight structured logging + simple key=value config (`sxlog_set_level`, `sxlog_debug/info/warn/error`, `sxcfg_parse`, `sxcfg_get`, `sxcfg_has`) | seed-min, gen2, native | `test-stdlib-next` |
| `stdlib/sxretry.sa` | Retry helpers with linear / exponential backoff (`sxretry_linear`, `sxretry_backoff_ms`, `sxretry_ok`, `sxretry_clamp_attempts`) | seed-min, gen2, native | `test-stdlib-next` |
| `stdlib/sxcli.sa` | Lightweight CLI argument helpers (`sxcli_count`, `sxcli_get`, `sxcli_has_flag`, `sxcli_get_opt`, `sxcli_has_args`, `sxcli_print_usage`) | seed-min, gen2, native | `test-stdlib-next` |
| `stdlib/sxbn.sa` | Bengali helpers: number-to-words (0-99) + greeting (`sxbn_num_to_words`, `sxbn_digit_word`, `sxbn_hello`, `sxbn_supported`) | seed-min, gen2, native | `test-stdlib-next` |

See `docs/STDLIB_NEW_MODULES.md` for details.

The original full STDLIB.md (1929+ lines) should be restored from the previous good commit.

## Sayanox Data Toolkit

[`stdlib/data_toolkit.sa`](DATA_TOOLKIT.md) composes the existing CSV, exact
Decimal, JSON writer and UTF-8 modules for named-column analysis. See the
[API and limits](DATA_TOOLKIT.md) and `examples/data_toolkit.sa`.
