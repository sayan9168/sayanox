# sx_log — Logging

**File:** `stdlib/sx_log.sa` (polished from `logging.sa`) — 5 levels, bounded, pure Sayanox.

## What it can do

- 4 levels: DEBUG(0), INFO(1), WARN(2), ERROR(3) — `sx_log_valid`, `sx_log_name`
- Format: `sx_log_fmt(level, msg) → "[INFO] msg"` — msg 1..2000 chars
- Write to file: `sx_log_write("/tmp/app.log", 1, "started") → 1` — appends `\n`
- Filter: `sx_log_should(level, min_level) → 1` — for level gate
- Timestamp: `sx_log_with_time(level, msg, "2026-12-03") → "2026-12-03 [INFO] msg"`

## What it cannot do

- No async rotation, no JSON structured log, no syslog
- File is append via `write_file` (not atomic), no log rotation
- No env-based level auto-load (use `sx_config` + `sx_log_should` manually)

## Example

```sayanox
use "stdlib/sx_log.sa"

hold line = sx_log_info_msg("Server started on 8080")
show line // [INFO] Server started on 8080

hold ok = sx_log_write("/tmp/app.log", 1, "started")
show ok // 1

when sx_log_should(0, 1) == 0 {
  show "debug hidden"
}
```

## Safety

- Bounded: msg 1..2000, path 1..200, level 0..3 — returns "" or 0 on invalid, never panic.

## Version: 2.0.0-sx-log
