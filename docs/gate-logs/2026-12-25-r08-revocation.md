# R08 key revocation — gate log (2026-12-25)

Closes the revocation half of R08 (package/distribution security review).
Rotation prerequisite: a compromised publisher key must be killable without
editing trust anchors by hand.

## Slice

- `revoked_keys_path(trusted_path)` in `tools/sxpkg.sa`: derives the revocation
  list adjacent to the trust store (`.sayanox/revoked_keys`).
- `check_pubsig` and `verify_index_dir` now consult the revocation list BEFORE
  the trust pin: a revoked key returns `revoked` / `revoked INDEX.sig public
  key` and fails every enforcement path (verify, verify-pub, verify-index,
  sync under SAYANOX_REQUIRE_PUBKEY=1).
- New `sxpkg trust-revoke <pubkey-hex-or-file>` command (parallels trust-add:
  file or hex argument, off-curve/malformed refused). Idempotent: a repeat
  revoke reports `already revoked` and exits 0 without duplicating the line.
- `trust-list` now also prints `sxpkg: revoked <id=key>` lines.

## Evidence

- `tools/sxpkg_pubkey_test.sa` section 5 (revocation) added after the tamper
  suite: trust-revoke records, second call reports already revoked,
  off-curve hex refused, then verify/verify-pub/verify-index/sync all fail
  with the revoked key even though it remains pinned in trusted_keys;
  trust-list shows the revoked line.
- Manual run (seed-min/gen2/native_aot parity stage + full suite):
  `[OK] revocation: ...` and suite exit 0.
- Falsifiability: `tools/sxpkg` rebuilt from pre-slice `sxpkg.sa` (HEAD)
  makes the harness fail at `cons trust-revoke exited non-zero` with the
  prior two [OK] lines intact; new binary restored.
- `./sx target test-sxpkg-pubkey` + `test-doc-claims` via gate runner.
