# `sxpkg` online transfer and trust boundaries

## Current contract

`tools/sxpkg.sa` is the entire package program. There is no shell wrapper.
Sayanox code owns lock resolution, local registry operations, package-name
validation, `.part` staging and rollback, checksums, signatures, opt-in policy
and exit statuses. For HTTP(S) transport only, it locates `curl` (or `wget` when
curl is unavailable) on `PATH` and starts it with `run_command`.

The network is opt-in and outside bootstrap acceptance:

```sh
./sx tool sxpkg
./tools/sxpkg sync                         # refused before transport
SAYANOX_ONLINE=1 ./tools/sxpkg sync        # explicit permission
./tools/sxpkg --online fetch https://example.invalid/x.sa demo
./tools/sxpkg sync-local /path/to/registry # local: no network opt-in
```

`SAYANOX_REGISTRY` selects the remote index; it is not permission to use the
network. Plain local paths and `file://` sources are local operations and never
require `SAYANOX_ONLINE=1`. Bootstrap and guarded CI gates perform no external
network transfer.

## Command surface

| Command | Implementation and behavior | Network |
| --- | --- | --- |
| `init`, `add`, `list`, `remove`, `deps`, `search`, `info`, `verify`, `sum`, `sha256` | Local locks, index and registry in `tools/sxpkg.sa` | No |
| `seed`, `install-local`, `publish` | Built-in/local registry writes; `publish` never uploads | No |
| `sync` | HTTP(S) downloads `INDEX` and indexed package files; local paths use `sync-local` | HTTP(S) only, opt-in |
| `install` | Uses complete cached packages offline; fetches only genuinely missing locked packages | Only for missing HTTP(S) entries, opt-in |
| `fetch <url> [name]` | Stages one source, records digest/provenance and updates registry/project/lock; local paths use `fetch-local` | HTTP(S) only, opt-in |
| `sign`, `authenticate` | Shared-secret HMAC-SHA256 package authentication | No |
| `keygen`, `pubsign`, `verify-pub` | Curve25519 Schnorr-SHA256 package signatures (`pubsig=`) against trusted keys | No |
| `sign-index`, `verify-index` | Public-key registry-index signatures (`INDEX.sig`) | No |

See [REGISTRY](REGISTRY.md) for exact fields, environment variables, statuses
and examples.

## Index and package layout

- `INDEX` contains one `name=version` entry per line; `#` starts a comment.
  Downloaded entries are name-preflighted before replacing the local index.
- `<registry>/<name>/pkg.meta` records `name=`, `version=`, optional `desc=`,
  exact `deps=name@version,...` pins, legacy `sum=`, `sha256=`, provenance and
  optional signature fields.
- `<registry>/<name>/main.sa` is textually spliced by `use`. This is not a
  versioned language-level module resolver.
- Dependency pins are exact. Version ranges and a general constraint solver are
  not implemented.

## Transfer rules

1. **Permission precedes transport.** Without `SAYANOX_ONLINE=1` or `--online`,
   HTTP(S) operations print the opt-in and offline alternatives, exit nonzero
   and leave no `.part` or fetch staging directory.
2. **Timeouts and staging are fixed.** Curl uses
   `-fsSL --connect-timeout 10 --max-time 60`; wget uses
   `-q --timeout=10 --tries=1`. A download writes `<dest>.part` and is renamed
   only after success.
3. **Names are preflighted.** Nonempty ASCII letters, digits, `-` and `_` are
   accepted except reserved `name` and `version`; dots, slashes, whitespace and
   traversal are refused before path construction.
4. **Cached install remains offline.** A complete local registry satisfies
   `install` without `INDEX` or network permission, even if
   `SAYANOX_REGISTRY` names an HTTP(S) mirror.
5. **Verification gates installation.** Version, legacy sum and SHA-256 must
   agree; enabled signature requirements must also pass. Failed fetched
   packages are removed and the command exits nonzero.
6. **Rollback is bounded, not transactional.** Existing package/lock replacement
   is refused and normal commit errors attempt cleanup. There is no multi-file
   crash/power-loss transaction, `fsync` protocol or concurrent-writer lock.

## Integrity and authenticity are different

- `sum=` is the legacy polynomial change detector. Deliberate collisions are
  easy; it is not a security hash.
- `sha256=` is a real content digest computed by `stdlib/crypto.sa`. On a first
  download from an untrusted host it records what arrived; without an expected
  authenticated digest it does not prove publisher intent.
- `sign`/`authenticate` use HMAC-SHA256 and require the verifier to hold the same
  secret. This suits a pre-shared-key tree, not anonymous public verification.
- `pubsign`/`verify-pub` and `sign-index`/`verify-index` implement Curve25519
  Schnorr-SHA256 signatures. `SAYANOX_REQUIRE_PUBKEY=1` enforces trusted-key
  verification on the documented package/index paths.
- Online trust-root distribution, certificate/identity mapping, key rotation,
  revocation, downgrade policy and independent cryptographic/security review
  remain open under R08. `origin=`/`source=` are provenance notes, not proof.
- The transport inherits curl/wget environment and configuration behavior. This
  is not an isolated credential store, filesystem sandbox or hostile-package
  execution boundary.

## Offline acceptance

```sh
./sx target test-sxpkg-online-local
./sx target test-sxpkg-online-optin
./sx target test-sxpkg-transfer-hardening
./sx target test-sxpkg-crypto test-sxpkg-pubkey
```

These gates use local directories, controlled transports, `.invalid` names and
frozen or recording fixtures. They test refusal before transport, partial-file
cleanup, curl/wget success and fallback, unsafe names/indices/locks, cached
offline install, digest tampering, signature enforcement and absence of staging
leftovers. Passing them is not a real-internet interoperability or security
audit.

## Historical record — 2026-10-16 transfer-hardening checkpoint

The dated notes below describe that checkpoint, before the shell wrapper was
retired on 2026-10-22 and before public-key signing landed on 2026-10-24. Keep
its commands and then-current limitations attached to this date; use the
current contract above for new work.

<!-- historical-commands:start -->
The previous documentation said `fetch` wrote `sum=`; the audited code did
**not**. This increment implemented that behavior rather than repeating the
claim. A fetch downloaded into a private staging directory, obtained the
checksum from the `.sa` binary's `sum` command, wrote metadata and prepared the
project copy/lock before committing. Download failure removed staging and left
no package or lock entry. Existing cache directories, installed copies or lock
pins were refused rather than overwritten.

At that checkpoint, `make test-sxpkg-transfer-hardening`, required by
`test-sxpkg-online-optin`, added deterministic successful curl and wget-only
stubs, not just failure fallbacks. Neither stub had socket/DNS code. Coverage
included refusal without opt-in, partial-write failure cleanup, successful
curl/wget-only paths, digest/tamper checks, existing-package refusal, rooted
relative local fetch, unsafe index/lock refusals, cached install without INDEX,
and no leftover `.part` or staging directories.

The full package suite and four bootstrap gates were recorded in
[2026-10-16 package logs](gate-logs/2026-10-16-packages/). At that date the
stronger digest, signature and provenance increments were still future work;
their later implementations are documented above rather than retroactively
attributed to this checkpoint.
<!-- historical-commands:end -->
