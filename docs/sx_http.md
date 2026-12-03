# sx_http — HTTP Client

**File:** `stdlib/sx_http.sa` — cleaner wrapper over raw `http_get`.

## What it can do

- Valid: `sx_http_valid("https://...") → 1` (8..3000 chars)
- GET: `sx_http_get("https://example.com") → body` (1M cap, "" on fail)
- JSON: `sx_http_get_json(url) → body` if starts with `{` or `[`
- POST: `sx_http_post(url, body) → body` (100K cap, currently via http_get)
- Ok: `sx_http_ok(body) → 1`
- Retry: `sx_http_retry(url, 3) → body` (1..5 tries)

## What it cannot do

- No custom headers (except via `httpc_header` in older), no cookie jar, no redirect control
- No POST body real (wraps `http_get` until native `http_post` lands)
- No streaming, no WebSocket (see `mobile_network.sa` for WS/SSE)
- 1s rate limit still from runtime (`http_get`)

## Example

```sayanox
use "stdlib/sx_http.sa"

hold body = sx_http_get("https://example.com/api")
when sx_http_ok(body) == 1 {
  show body
}
hold json = sx_http_get_json("https://api.example.com/data")
show json

hold retry = sx_http_retry("https://example.com", 3)
```

## Safety

- URL 8..3000, body 1M cap, "" on any failure, never panic.

## Version: 2.0.0-sx-http
