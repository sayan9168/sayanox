# sx_config — Config

**File:** `stdlib/sx_config.sa` — TOML/INI/JSON unified, cleaner than `ini.sa`.

## What it can do

- Load: `sx_config_load("config.ini") → "port=8080\nhost=..."` — via `read_file`, 1..200 chars path
- Get: `sx_config_get(text, "port") → "8080"` — scans `key=` lines, bounded 50K
- Has/Require/Default: `sx_config_has`, `sx_config_require` ("" if missing), `sx_config_default(text, key, def)`
- Typed: `sx_config_int(text, "port") → 8080`, `sx_config_bool(text, "debug") → 1` for `true`/`1`
- Validate: `sx_config_validate(text) → 1`

## What it cannot do

- No nested sections (`[section]`), no TOML tables/arrays, no JSON nested parse (use `json_deep.sa`)
- No env var interpolation, no `includes`
- No write-back (use `sx_log_write` + manual format)

## Example

```sayanox
use "stdlib/sx_config.sa"

hold text = sx_config_load("app.ini")
show sx_config_get(text, "port") // 8080
show sx_config_int(text, "port") // 8080
show sx_config_bool(text, "debug") // 0/1
show sx_config_default(text, "host", "localhost") // localhost if missing
```

## Safety

- Bounded text 50K, key 1..200, path 1..200 — invalid returns "" or 0.

## Version: 2.0.0-sx-config
