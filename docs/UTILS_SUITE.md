# Utils Suite — 16 Pure Sayanox Libraries

All in pure Sayanox, no C, bounded, safety-first.

## List

| Library | File | Prefix | Killer |
|---|---|---|---|
| **logging** | `logging.sa` | `log_` | log level, format, file/console, timestamp |
| **config** | `config.sa` | `cfg_` | TOML/INI/JSON load, get, has, int/bool, validate |
| **error** | `error.sa` | `err_` | Result + context, chain, trace, message (extends result.sa) |
| **test** | `test.sa` | `tst_` | assert_eq/neq/true/false, suite, report |
| **http_client** | `http_client.sa` | `httpc_` | cleaner wrapper over http_get, retry, timeout |
| **env** | `env.sa` | `env_` | getenv, has, default, int, dotenv parse |
| **process** | `process.sa` | `proc_` | spawn/send/recv/close, run, timeout |
| **time** | `time.sa` | `tmr_` | Duration, monotonic, sleep, deadline, expiry |
| **argparse** | `argparse.sa` | `arg_` | flag, option, subcommand, usage |
| **table** | `table.sa` | `tbl_` | pad, header, row, render, markdown |
| **progress** | `progress.sa` | `prog_` | bar, spinner, percent, eta, format |
| **fs** | `fs.sa` | `fss_` | exists, read/write, copy/move, mkdir_p, list, temp |
| **zip** | `zip.sa` | `zip_` | entry, manifest, add/has/get/count, save/load |
| **uuid** | `uuid.sa` | `uuid_` | v4/v7, valid, nil |
| **base64** | `base64.sa` | `b64_` | encode, valid, hex helpers |
| **json_schema** | `json_schema.sa` | `jsc_` | valid_type, has_key, required, validate |

Total 1014 lines, all `bootstrap/sxc_native.bin` green.

## Usage

```sayanox
use "stdlib/logging.sa"
show log_info("Server started") // [INFO] Server started

use "stdlib/config.sa"
hold cfg = cfg_load_ini("config.ini")
show cfg_get(cfg, "port") // 8080

use "stdlib/test.sa"
show tst_assert_eq(1,1) // 1
show tst_run("math",1) // PASS: math

use "stdlib/http_client.sa"
show httpc_get("https://example.com") // body or ""

use "stdlib/env.sa"
show env_default("HOME","/home") // /home/user

use "stdlib/table.sa"
show tbl_header("Name | Age") // | Name | Age |

use "stdlib/zip.sa"
hold m = zip_entry("a.txt","hello")
show zip_get(m, "a.txt") // hello
```

Demo: `examples/utils_demo.sa` → 12 lines output.

## Safety

- All paths bounded (≤500), strings validated
- No panic, return "" or 0 on failure
- Pure Sayanox, one statement per line, typed

---
*Built on 16 libs, 1014L, branch arena/93168d53-sayanox*
