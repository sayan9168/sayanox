# sx_error — Error / Result

**File:** `stdlib/sx_error.sa` — extends `result.sa` (Result = [tag, value, code]) with context.

## What it can do

- Ok/Fail: `sx_error_ok(42) → [1,42,0]`, `sx_error_fail(1) → [0,0,1]`
- Code: `sx_error_code(r) → 1`, `sx_error_msg(1) → "invalid argument"` (5 codes)
- Check: `sx_error_is_ok(r)`, `sx_error_is_err(r)`
- Unwrap: `sx_error_unwrap(r) → 42`, `sx_error_unwrap_or(r, 0) → fallback`
- Chain: `sx_error_chain(a, b) → first err or b`
- Trace: `sx_error_trace(r, "main.sa:10") → "main.sa:10: invalid argument"`

## What it cannot do

- No stack trace (Sayanox has no stack capture) — `trace` is manual `file:line` you pass
- No error payload string inside Result (Result is [tag,val,code] only, use separate map for messages)
- No exception throw/catch — explicit Result only

## Example

```sayanox
use "stdlib/sx_error.sa"

hold r = sx_error_fail(4)
show sx_error_is_err(r) // 1
show sx_error_msg(sx_error_code(r)) // out of bounds
show sx_error_trace(r, "app.sa:42") // app.sa:42: out of bounds

hold ok = sx_error_ok(10)
show sx_error_unwrap(ok) // 10
show sx_error_chain(r, ok) // r (first err)
```

## Safety

- Codes 1..1e15 validated via `res_code_valid`, invalid → `res_invalid()` [0,0,0], never panic.

## Version: 2.0.0-sx-error
