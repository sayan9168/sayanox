# sx_test — Test Framework

**File:** `stdlib/sx_test.sa` — simple, bounded.

## What it can do

- Assert: `sx_test_eq(a,b) → 1`, `sx_test_neq`, `sx_test_true(v)`, `sx_test_false(v)`, `sx_test_str_eq("a","a") → 1`
- Suite: `sx_test_suite("math") → "[Suite: math]"`
- Run: `sx_test_run("add", 1) → "PASS: add"` or `"FAIL: add"`
- Report: `sx_test_report(5,0) → "Tests passed: ..."`
- Pct: `sx_test_pct(8,10) → 80`

## What it cannot do

- No auto test discovery, no fixtures, no mock
- No async test, no timeout
- No pretty diff (just PASS/FAIL string)

## Example

```sayanox
use "stdlib/sx_test.sa"

show sx_test_suite("calc")
show sx_test_run("add", sx_test_eq(2+2, 4)) // PASS: add
show sx_test_run("str", sx_test_str_eq("hi","hi")) // PASS: str
show sx_test_pct(2,2) // 100
```

## Safety

- No I/O, pure functions, bounded strings.

## Version: 2.0.0-sx-test
