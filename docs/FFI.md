# Foreign Function Interface (C-output)

The Sayanox C-output compiler accepts declarations for external C functions
using `foreign make`. Declaration recognition, signature/type checking,
prototype generation and call lowering are implemented in Sayanox in
`selfhost/compiler_min.sa`; the host C compiler performs the platform ABI call
and final link.

This is a deliberately small, explicit ABI surface. The regression gate
`./sx target test-ffi` exercises the `sxc_seed_min`, `gen1_min` and `gen2`
C-output paths. This extension is not part of the backend-independent language
contract or the direct native AOT backend; see [NATIVE.md](NATIVE.md) for
backend boundaries.

## Declaration syntax

A declaration is top-level, has no Sayanox body, and uses the C symbol's name
as its Sayanox name:

```sayanox
foreign make cos(angle: num) -> num
foreign make strcmp(left: str, right: str) -> c_int
foreign make strerror(code: c_int) -> str
foreign make rand() -> c_int
```

The `foreign` prefix marks an external function; it is not emitted as a local
function body. Each declaration must have a parameter list, unique names for
its parameters, a type on every parameter, and an explicit return type.
Variadic declarations, generic functions, aliases for a different C symbol,
duplicate declarations, and Sayanox bodies on foreign declarations are not
supported. Names that collide with Sayanox builtins, internal `sx_` runtime
symbols, C/Sayanox keywords, or the generated C `main` entry point are reserved.

Calls use the declared name directly and receive the same checked arity and
argument-kind validation as other known calls. The external symbol must be
available to the host linker. Sayanox does not search for or load a library at
runtime.

## ABI types and ownership

| Sayanox declaration type | C ABI type | Sayanox expression kind |
|---|---|---|
| `num` (`number`, `double`) | `double` | numeric |
| `c_int` | `int` | numeric |
| `str` (`string`) parameter | `const char *` | string |
| `str` (`string`) result | `char *` | string |

`c_int` arguments are Sayanox numeric expressions; the generated C call lets
the C compiler convert them to `int`. Supply values that are integral and
representable as C `int`. A C `int` result is a numeric Sayanox value. This is
not a general pointer type: lists, structs, arbitrary pointers, callbacks,
`void` results, and C globals are outside this ABI subset.

String arguments are NUL-terminated Sayanox strings. The external function
must treat them as read-only and must not retain a pointer beyond the Sayanox
string's lifetime. A `str` result must be a non-null, valid NUL-terminated
`char *` that remains valid for as long as Sayanox uses it (for example, static
or borrowed storage). The current interface has no ownership/free operation for
C-allocated results; do not return an allocation that requires the caller to
free it.

The declaration emits an `extern` prototype in generated C. C headers already
included by the runtime may also declare that symbol; declarations must be
compatible. Any additional libraries are selected by the user's C link command.
For example:

```sh
./selfhost/gen2 program.sa program.c
cc -std=gnu11 -O2 -o program program.c -lm
./program
```

where `program.sa` contains `foreign make cos(angle: num) -> num` and calls
`cos(0)`. Replace `-lm` with the linker options required by the external
library in use.

## Regression gate

Run `./sx target test-ffi`. The Sayanox-owned gate builds and runs calls to
`cos`, `rand`, `strcmp`, `strerror` and `ldexp` through all three C-output
stages. It checks emitted prototypes (including mixed `double`/`int` parameters
and the `number`, `double` and `string` type aliases) instead of local
definitions, and rejects bad arity and argument kinds in
assignment, output and condition expressions; unsupported parameter and return
ABI types; missing parameter lists, untyped or variadic signatures; duplicate
parameter names or function declarations; local bodies; builtin,
reserved-keyword and generated `main` conflicts.
