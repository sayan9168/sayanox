# Supported current guide

```sh
./sx target doctor true-selfhost gen3 native-test
./sx ci
```

Sayanox declaration syntax is valid: `make doctor(n: num) -> num` and
`make square(n)`. Spaced declarations such as `make doctor (n: num) -> num`,
spaced generic declarations such as `make pair <A, B> (a: A, b: B) -> A`, and
`make native<T>(v: T)` remain language syntax. The grammar metavariables `make NAME` and the completion prefix `make w` are
not host commands.

Ordinary words such as remake doctor and remake native are not build commands.
A program can make native code more portable without invoking a retired build
tool. A type description such as `-> str` make giving a double is prose,
and an IR listing may contain `call make twice` or `| make / call |`.
The Makefile and maintained C seed are retired; necessary host tools remain.
No unhackable system, universal performance win, or executed cloud-hardware job
is claimed.

## Historical record

The following dated block is intentionally preserved rather than rewritten:

<!-- historical-commands:start -->
```sh
make doctor
make native-test
```
<!-- historical-commands:end -->

The old wrapper target was deleted on 2026-10-21; its former spelling was
`make test-old` <!-- historical-command --> and is not a current instruction.
