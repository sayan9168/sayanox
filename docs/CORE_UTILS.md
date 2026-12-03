# Core Utils — Polished

This is the **quality over quantity** polish for the 5 core utils. Each has a standardized `sx_` name, docs, example, and bounded safety.

## 5 Polished

| Old | New (standard) | File | Lines |
|---|---|---|---|
| `logging.sa` | `sx_log` | `stdlib/sx_log.sa` | 40L |
| `config.sa` | `sx_config` | `stdlib/sx_config.sa` | 55L |
| `error.sa` (extends `result.sa`) | `sx_error` | `stdlib/sx_error.sa` | 40L |
| `test.sa` | `sx_test` | `stdlib/sx_test.sa` | 30L |
| `http_client.sa` | `sx_http` | `stdlib/sx_http.sa` | 40L |

All compile with `bootstrap/sxc_native.bin`, pure Sayanox, bounded (msg 1..2000, path 1..200).

## What Changed (Polish)

- **Naming:** `sx_log`, `sx_config`, `sx_error`, `sx_test`, `sx_http` — clear, consistent, no `adv_` noise.
- **Old kept:** `logging.sa` etc still exist for compat, but docs point to `sx_` as standard.
- **Docs:** each has `docs/sx_*.md` with small example + **can / cannot** section.
- **Safety:** every function validates inputs, returns "" or 0 on invalid, never panic. Matches `safe_core` pattern.

## Showcase Separation

- `experimental/` — 15 `*_real` libs (ai_real, blockchain_real, etc.) — experimental, not core.
- `showcase/` — 13 hype demos (ai_real_demo, fortress_website, etc.) — showcase, not core.

Core `stdlib/` now only has polished, documented utils (plus safety/mobile/desktop/big). `experimental/` and `showcase/` are explicitly non-core.

## How to Use (Quality Example)

```sayanox
use "stdlib/sx_log.sa"
use "stdlib/sx_config.sa"
use "stdlib/sx_error.sa"
use "stdlib/sx_test.sa"
use "stdlib/sx_http.sa"

hold cfg = sx_config_load("app.ini")
hold port = sx_config_int(cfg, "port") // 8080

hold r = sx_error_ok(port)
when sx_error_is_ok(r) == 1 {
  hold body = sx_http_get("https://example.com")
  when sx_http_ok(body) == 1 {
    show sx_log_info_msg("fetched")
  }
}

show sx_test_run("port", sx_test_eq(port, 8080)) // PASS: port
```

## Version

Polished core utils v2.0.0, branch `arena/93168d53-sayanox`, Sayanox 0.3.30
