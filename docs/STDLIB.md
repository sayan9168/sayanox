# Standard library (`stdlib/`)

## Coverage contract

There are **189** Sayanox files directly under `stdlib/`:
**189 imported by maintained Sayanox `tools/` or `selfhost/` acceptance sources**, and **0 standalone/example-only modules without
such a reference**. `./sx target test-doc-claims` recomputes both sets with Git
and requires every file to appear in exactly one table below.

A maintained source reference proves that an acceptance program or tool loads
the module; it does **not** assert that every exported helper, backend or security
property is exhaustively tested. Consult the named fixture/tool and the detailed
notes for the actual oracle and backend matrix. A standalone file or a successful
one-off demo is not counted as maintained standard-library acceptance (R07).

Known toolchain limitation: `use` is not idempotent. Loading the same module
twice — directly, or through a diamond where two modules both `use
"stdlib/utf8.sa"` — makes the frontend declare the shared helpers twice and
refuse the program. Keep one `use` per module path in a program, and load at most
one UTF-8-dependent module (`punycode`, `utf16`, `uca`, `ucase`, ...) at a time
until the loader grows include guards.

## Modules referenced by maintained acceptance sources

| Module | Contract | One exact maintained reference |
| --- | --- | --- |
| `stdlib/aes.sa` | the AES block cipher and its three platform-free modes (`aes_*`, FIPS-197): byte/hex helpers, arithmetic `aes_band`/`aes_bor`/`aes_bxor` because seed-min and native refuse the bit builtins, GF(2^8) `aes_xtime`/`aes_mul`, derived S-box and inverse S-box tables, `aes_rounds`/`aes_key_ok`/`aes_expand` for 128/192/256-bit keys, `aes_enc_block`/`aes_dec_block`, PKCS#7 `aes_pad`/`aes_unpad` (refusing bad padding), ECB `aes_ecb_encrypt`/`aes_ecb_decrypt`, CBC `aes_cbc_encrypt_raw`/`aes_cbc_decrypt_raw` plus the padded `aes_cbc_encrypt`/`aes_cbc_decrypt`, and `aes_ctr_xor`/`aes_ctr_decrypt`/`aes_ctr_next` with a 128-bit big-endian counter block; FIPS-197 appendix C and SP 800-38A ECB/CBC/CTR vectors pinned, and the fixture's dumped CBC/ECB/CTR/key-schedule bytes re-derived by an independent Python AES; no GCM/CCM, no randomness, no key storage, no constant-time claim, no hardware acceleration | `selfhost/stdlib_aes_test.sa` |
| `stdlib/ai.sa` | flat matrices, regression and one-hidden-layer training, dense inference, activations, metrics, normalization and nearest-neighbour primitives | `selfhost/stdlib_hash_test.sa` |
| `stdlib/android.sa` | Android packaging and debug helpers (`ax_*`): package/version/SDK/permission validators (`ax_package_ok`, `ax_version_code_ok` 1..2100000000, `ax_version_name_ok` 1..64 printable bytes, `ax_sdk_ok` 21..35, `ax_perm_ok` with an upper-case capability segment, `ax_version_cmp`) and NDK naming for arm64-v8a/armeabi-v7a/x86_64/x86 (`ax_abi_ok`, `ax_abi_triple`, `ax_abi_min_sdk`, `ax_abi_lib`); JNI symbols with the `_1`/`_00024`/`_2`/`_3` escapes (`ax_mangle`, `ax_jni_symbol`), type codes 1-11 into descriptors (`ax_type_desc`, `ax_jni_sig`, `ax_jni_sig_ok`); base-128 varints and length-delimited fields (`ax_varint`, `ax_pb_bytes`, `ax_pb_varint`, `ax_bundle_version`, `ax_bundle_config` = `Bundletool{version 1.15.6}`); JDWP framing (`ax_jdwp_handshake`, `ax_jdwp_packet`, `ax_jdwp_reply`, `ax_jdwp_ok`); a binary AXML writer with the UTF-8 string pool and the seven `android:name`/`label`/`hasCode`/`package`/`minSdkVersion`/`targetSdkVersion`/`versionCode`-`versionName` resource IDs (`ax_pool`, `ax_resmap`, `ax_start_tag`, `ax_end_tag`, `ax_ns_chunk`, `ax_axml_ok`, `ax_manifest`: manifest + uses-sdk + application with `hasCode=false` + up to three uses-permission); and stored-DEFLATE ZIP writing (`ax_local`, `ax_central`, `ax_eocd`, `ax_zip1`, `ax_zip2`, `ax_zip_ok`, `ax_apk`, `ax_aab`, DOS date 1980-01-01); output byte-verified against an independent XML/ZIP reader, no signing, no DEX, no bundletool | `selfhost/stdlib_android_test.sa` |
| `stdlib/ascii.sa` | ASCII classification, byte-wise case conversion and identifier validation | `selfhost/stdlib_text_test.sa` |
| `stdlib/ascii85.sa` | Ascii85 / btoa over byte lists (`a85_*`), the PostScript and PDF flavour rather than RFC 1924: the `!`..`u` alphabet via `a85_alphabet`/`a85_value`/`a85_radix`, `a85_encode`/`a85_decode` with the single-character `z` shortcut for four zero bytes and a short final group written as n+1 characters from the zero-padded value, the Adobe wrapper `a85_encode_adobe`/`a85_decode_adobe` (`<~` ... `~>`), `a85_space` so wrapped PDF streams decode, `a85_valid` and the NUL-free `a85_encode_str`/`a85_decode_str`; the decoder refuses characters outside the alphabet, a stray `z` inside a group, a one-character tail, a group value above 2^32-1 and a missing wrapper; pinned in both directions against Python's `base64.a85encode`/`a85decode` for twelve payloads plus the refusal cases; no btoa `y` fold-spaces variant, no encode-side line wrapping, no streaming | `selfhost/stdlib_ascii85_test.sa` |
| `stdlib/audio.sa` | RIFF/WAVE PCM codec and integer DSP (`au_*`): strict `fmt `/`data` walk for format tag 1, 8/16/24/32-bit, 1-2 channels, 8000-192000 Hz, `au_wav_info`/`au_wav_samples`/`au_wav_build`/`au_duration_ms`; sample ops `au_peak`, `au_rms`, `au_scale`, `au_clip`, `au_gain`, `au_normalize`, `au_mix`, `au_fade_in`/`au_fade_out`, `au_mono`/`au_to_stereo`, `au_reverse`, `au_concat`, `au_silence`, linear `au_resample`; byte-exact builder pinned against an independent RIFF writer, 1 MiB / 262144-frame caps | `selfhost/stdlib_audio_test.sa` |
| `stdlib/base32.sa` | RFC 4648 base32 codec (`b32_*`) for byte lists and NUL-free strings; canonical padding/pad-bit validation, case-insensitive decode, `b32_valid` separates failure from empty text | `selfhost/stdlib_library_pack_base32_test.sa` |
| `stdlib/base45.sa` | RFC 9285 base45 over byte lists (`b45_*`): the 45-character alphabet via `b45_alphabet`/`b45_value`/`b45_char`, `b45_encode`/`b45_decode` (two bytes -> three characters, a trailing byte -> two characters, little-endian in base 45), the NUL-free wrappers `b45_encode_str`/`b45_decode_str` and `b45_valid` (canonical round-trip check); the decoder refuses characters outside the alphabet, a one-character tail, a three-character group above 65535 and a two-character group above 255, and it never trims even though the alphabet contains a space; pinned against the RFC 9285 section 4 examples (`AB` -> `BB8`, `Hello!!` -> `%69 VD92EX0`, `base-45` -> `UJCLQE7W581`, `ietf!` -> `QED8WEX0`) reproduced with an independent Python model; no QR framing, no compression, no CRC, no streaming | `selfhost/stdlib_base45_test.sa` |
| `stdlib/camera.sa` | capture pipeline over `stdlib/canvas.sa` (`cm_*`): RAW Bayer planes with the four colour-filter arrangements (`cm_plane_ok`, `cm_at`, `cm_cell_colours`, `cm_cell_avg`) and honest 2x2 binning demosaic (`cm_demosaic`, one output pixel per cell), 8.8 fixed-point `cm_log2_q8`, exposure `cm_ev100_tenths`/`cm_ev100_whole` (f-number in tenths, shutter in microseconds, ISO), pinned Kelvin white-balance table `cm_kelvin_r`/`cm_kelvin_b` with `cm_white_balance`/`cm_balance_kelvin`, metering and one-step auto exposure (`cm_luma_mean`, `cm_ae_gain`, `cm_ae_step`) with a 0.25x-4.00x gain window, and letterbox framing (`cm_aspect_ok`, `cm_fit`); 256x256 plane cap, odd planes refused; no device I/O, no V4L2/DirectShow/AVFoundation, no JPEG/HEIF/RAW demux, no autofocus or rolling-shutter model | `selfhost/stdlib_camera_test.sa` |
| `stdlib/canvas.sa` | RGBA raster canvas, drawing and image output (`cv_*`): `cv_new`/`cv_ok`/`cv_get`/`cv_set`, `cv_fill`, `cv_hline`/`cv_vline`, `cv_rect`/`cv_rect_outline`, Bresenham `cv_line`, `cv_circle`/`cv_circle_outline`, `cv_blend`, `cv_blit`, `cv_gradient_v`, `cv_invert`/`cv_gray`, `cv_flip_h`, `cv_scale`, `cv_crc32`/`cv_adler32`, and `cv_png` (8-bit RGBA, stored-DEFLATE zlib) plus `cv_ppm` (P6); 256x256 cap, integer-only pixels, PNG bytes pinned against an independent encoder that decodes back to the same pixels | `selfhost/stdlib_canvas_test.sa` |
| `stdlib/base58.sa` | Base58 / Base58Check (Bitcoin alphabet) and unpadded base64url (`b58_*`, `b64u_*`): `b58_encode`/`b58_decode` by schoolbook long division of the byte string by 58 (exact integers only, leading zero bytes become leading `1`s, an out-of-alphabet character returns `[]`), `b58check_encode`/`b58check_decode` with the four-byte double-SHA-256 checksum, and the RFC 4648 section 5 `b64u_encode`/`b64u_decode`; pinned against an independent Python base58 implementation and `base64.urlsafe_b64encode` including leading zeros, empty input, checksum failure and invalid characters; no address semantics or network validation, no RIPEMD-160, no XRP alphabet, no BIP-39, no key handling, no I/O | `selfhost/stdlib_base58_test.sa` |
| `stdlib/base85.sa` | RFC 1924 base85 over byte lists (`b85_*`): the 85-character alphabet via `b85_alphabet`/`b85_value`, `b85_encode`/`b85_decode` (4 bytes -> 5 characters, a final short group of n bytes emitting n+1 characters with its zero padding discarded), the string wrappers `b85_encode_str`/`b85_decode_str` and `b85_valid` (decode-then-re-encode canonicality); the decoder refuses characters outside the alphabet, a group value above 2^32-1 and a `len % 5 == 1` tail; byte-level output is a list because the encoding can carry 0x00; pinned against an independent Python model of RFC 1924 covering the zero group, the all-ones group, empty input and short tails; no Z85/Ascii85/Adobe variant, no streaming, no checksum | `selfhost/stdlib_base85_test.sa` |
| `stdlib/base91.sa` | basE91, Joachim Henke's 91-character codec (`b91_*`): the `A-Z a-z 0-9 !#$%&()*+,./:;<=>?@[]^_`{|}~"` alphabet via `b91_alphabet`/`b91_value`/`b91_radix`, `b91_encode`/`b91_decode` with the 13-or-14-bit window rule (`(v & 8191) > 88` chooses 13), the trailing one-or-two-character tail, `b91_space` so wrapped text decodes, `b91_valid` and the NUL-free `b91_encode_str`/`b91_decode_str`; a denser and padding-free alternative to `base85`/`ascii85`, but a different codec, so the three do not decode each other's output; the decoder refuses characters outside the alphabet (a one-character tail is legal and decodes to one byte); pinned in both directions against an independent implementation for twelve payloads; no streaming, no checksum and no canonical-form check | `selfhost/stdlib_base91_test.sa` |
| `stdlib/blake2.sa` | BLAKE2b and BLAKE2s (RFC 7693, `blake2_*`): `blake2b`/`blake2b_hex`/`blake2b_out(data, len)`/`blake2b_keyed(key, data)` and the `blake2s` family, with 64-bit words carried as `[hi, lo]` 32-bit halves (reusing `sha512_add64`/`sha512_xor64`/`sha512_rotr64`) and the 32-bit helpers written locally; the IVs and the sigma permutation are the RFC tables, the parameter block mixes the digest length, the key length and the final-block flag, and the counter is 64-bit for BLAKE2b and 32-bit for BLAKE2s; pinned against Python `hashlib.blake2b`/`blake2s` for empty, `abc`, 128/129/256-byte messages, 1..64/1..32 byte output lengths and the keyed forms; no BLAKE3, no tree/parallel mode, no streaming, no salt/personalisation, no I/O | `selfhost/stdlib_blake2_test.sa` |
| `stdlib/bignum.sa` | arbitrary-precision non-negative integers (`bn_*`) built from limbs of 10^7, because a Sayanox `num` is a double and exact only to 2^53: `bn_from_num`/`bn_from_str`/`bn_to_str`/`bn_to_num`, `bn_norm`/`bn_ok`/`bn_is_zero`/`bn_cmp`/`bn_shape`, `bn_add`/`bn_sub`/`bn_add_small`/`bn_mul`/`bn_mul_small`, `bn_div`/`bn_mod`/`bn_div_small`/`bn_mod_small` (long division with a binary search per quotient limb), `bn_pow`/`bn_powmod` by squaring, `bn_gcd`, `bn_fact`, `bn_fib` and `bn_isqrt` by Newton; a list holds numbers only, so quotients and remainders come back as two calls, not one pair; no negative numbers, no fractions, no Karatsuba (schoolbook multiply), division by zero and every out-of-range argument give `[]`; pinned against Python's own `int` for 85 checks including 2^1000, 100!, F(200), a 65537-exponent modular power and floor-sqrt of 2^200, so it is exact where the host language would round | `selfhost/stdlib_bignum_test.sa` |
| `stdlib/aes_gcm.sa` | AES-GCM authenticated encryption (NIST SP 800-38D, `gcm_*`) on `stdlib/aes.sa`: 96-bit nonces give `J0 = nonce \|\| 0^31 \|\| 1`, the ciphertext is AES-CTR (inc32) from J0, and the 128-bit tag is `AES_K(J0) XOR GHASH_H(A, C)` with `H = AES_K(0^128)` and the x^128+x^7+x^2+x+1 reduction; `gcm_encrypt`/`gcm_decrypt` seal and open `ciphertext \|\| tag`, `gcm_tag`/`gcm_ghash`/`gcm_mul` expose the pieces, and `gcm_sealed_ok` tells an empty plaintext from a rejection; pinned against Python `cryptography` `AESGCM` (empty, one block, 100-byte plaintext, 16/20-byte AAD, 128/192/256-bit keys) plus tamper, AAD-mismatch and short-input refusals; no general-length nonces, no truncated tags, no nonce generation or misuse resistance, no key wrapping, no GCM-SIV, no constant-time claim (bit-by-bit GHASH multiply, not a table), no I/O | `selfhost/stdlib_aes_gcm_test.sa` |
| `stdlib/bech32.sa` | Bech32 (BIP-173) and Bech32m (BIP-350) encodings (`bech32_*`): the 32-character alphabet, `bech32_polymod` over the five BCH generators, `bech32_hrp_expand`, `bech32_checksum`, `bech32_encode`/`bech32m_encode`, `bech32_decode`/`bech32m_decode`, `bech32_variant` (1 = Bech32, 2 = Bech32m, 0 = invalid), `bech32_hrp` and 5-bit regrouping `bech32_convert_bits`; all-upper and all-lower input accepted with mixed case refused, the 83-character HRP and 90-character total limits enforced; pinned against the BIP-173/BIP-350 vectors (valid, invalid and the Bech32/Bech32m cross-checks) and a reference Python polymod; no SegWit address policy, no witness-version rules, no Lightning invoices, no signature verification, no I/O | `selfhost/stdlib_bech32_test.sa` |
| `stdlib/hmac_sha256.sa` | HMAC (RFC 2104) over SHA-256 (`hmac_*`, `hmac256_*`) on `stdlib/crypto.sa`'s `cx_sha256_raw`: the 64-byte block, a key longer than the block replaced by its SHA-256 digest, the 0x36/0x5c pads XORed byte by byte without bit builtins, `hmac_sha256_hex`, `hmac256_ct_eq` accumulating every byte difference, `hmac256_block` and `hmac256_istr`; pinned against Python `hmac`/`hashlib.sha256` for empty, exact-block, over-block and 300-byte keys; no HMAC-SHA-1, no CMAC/GMAC, no PBKDF2/HKDF/TOTP here, no key storage, no randomness, no streaming, no I/O | `selfhost/stdlib_hmac_sha256_test.sa` |
| `stdlib/jwt.sa` | JWS compact serialisation and JWT claims (RFC 7515 section 7.1, RFC 7519, `jwt_*`): `jwt_hs256`/`jwt_hs384`/`jwt_hs512` build `BASE64URL(header) "." BASE64URL(payload) "." BASE64URL(sig)` over HMAC-SHA-256/384/512 with the header written by `jwt_header`, and `jwt_verify` re-derives the signature and compares it accumulating every difference; `jwt_payload`, `jwt_header_text`, `jwt_alg`, `jwt_typ`, `jwt_sig` and `jwt_signing_input` read a token back with a local unpadded base64url codec (`jwt_b64u_*`); pinned against Python `hmac`/`base64` for all three algorithms and against tampered keys, `alg: none`, malformed and cross-algorithm tokens; no RS256/ES256, no `none` (refused), no JWE, no JSON parser (the payload text is left to `stdlib/json.sa`), no `exp`/`nbf`/`iss`/`aud` validation, no key storage, no I/O | `selfhost/stdlib_jwt_test.sa` |
| `stdlib/pbkdf2.sa` | PBKDF2 (RFC 8018 section 5.2, `pbkdf2_*`) over HMAC-SHA-256 and HMAC-SHA-512: `T(i) = U(1) xor ... xor U(c)` with `U(1) = PRF(P, S \|\| INT(i))`, four-byte big-endian `pbkdf2_index`, `pbkdf2_block_sha256`/`pbkdf2_block_sha512`, the combined `pbkdf2_sha256`/`pbkdf2_sha512` and hex forms; iterations capped at 200,000 and the derived key at 1,024 bytes, with zero/negative and bad-byte inputs refused; pinned against Python `hashlib.pbkdf2_hmac` across one to ten iterations, one to 128-byte outputs, 80-byte passwords and 300-byte salts; no SHA-1 PRF, no scrypt/Argon2/balloon (PBKDF2 is compute-hard only, not memory-hard), no salt generation, no password policy, no constant-time claim, no key storage, no I/O | `selfhost/stdlib_pbkdf2_test.sa` |
| `stdlib/ripemd160.sa` | RIPEMD-160 (Dobbertin/Bosselaers/Preneel 1996, `rmd_*`): the two parallel five-word lines over 80 rounds with the f1..f5 Boolean functions, the left/right word orders and shift tables and the 0x5a827999/0x6ed9eba1/0x8f1bbcdc/0xa953fd4e and reversed constant sets, little-endian message words, MD-style padding and a little-endian 20-byte digest; 32-bit arithmetic goes through `stdlib/crypto.sa`'s `cx_add32`/`cx_xor32`/`cx_and32`/`cx_or32`/`cx_not32`/`cx_rotr32` because the dialect has no bit operators; pinned against OpenSSL's `ripemd160` through Python `hashlib` (empty, one byte, `abc`, the standard sentences, and 56/64/65/1000-byte padding boundaries) plus bad-byte and oversized refusals; no RIPEMD-128/256/320, no HMAC-RIPEMD-160, no RIPEMD-based address derivation, no password hashing, no streaming, no I/O | `selfhost/stdlib_ripemd160_test.sa` |
| `stdlib/bluetooth.sa` | BLE wire helpers (`ble_*`): six-octet device addresses (`ble_addr_ok`, `ble_addr_str`/`ble_addr_of` in either case), canonical 128-bit text for 16-bit SIG UUIDs, the link-layer CRC-24 (init 0x555555, poly 0x00065B, pinned vectors), legacy advertising payloads as AD structures (`ble_ad_flags`/`ble_ad_name`/`ble_ad_service`/`ble_ad_tx`, `ble_adv_build`, strict `ble_adv_ok` with padding only at the end, `ble_ad_find`/`ble_ad_count`), ATT MTU fragmentation (`ble_mtu_ok`, `ble_chunk_size`, `ble_chunk_count`, `ble_chunk`), connection-parameter validation including the 2x(1+latency) supervision rule (`ble_params_ok`), an integer RSSI path-loss distance in centimetres with a pinned Q8 fractional table, a six-digit passkey derivation and flat GATT handle tables (`ble_gatt_lookup`, `ble_gatt_table_ok`); no HCI transport, no GAP/GATT state machine, no pairing protocol, no L2CAP or extended advertising | `selfhost/stdlib_bluetooth_test.sa` |
| `stdlib/bytes.sa` | byte buffers, hex/Base64 codecs, endian integer packing and CRC-16/CCITT-FALSE (`sbytes_*`) | `selfhost/stdlib_extended_test.sa` |
| `stdlib/chacha.sa` | RFC 8439 ChaCha20 + Poly1305 + the AEAD built from them (`chacha_*`) over `stdlib/bytes.sa`: the 32-bit word helpers (`chacha_add32`/`chacha_xor32`/`chacha_rotl32`, all arithmetic, no `bit_*`), `chacha_state`/`chacha_rounds`/`chacha_block`/`chacha_xor`, Poly1305 with 13-bit limbs (`chacha_clamp`, `chacha_poly1305`, `chacha_poly_tag`), and `chacha_aead_seal`/`chacha_aead_open`/`chacha_aead_tag` with the RFC mac data; RFC 8439 sections 2.3.2, 2.4.2, 2.5.2 and 2.8.2 pinned and re-derived by Python `cryptography`; no nonce generation or reuse protection, no XChaCha20, no key derivation or storage, no side-channel timing claim, no I/O | `selfhost/stdlib_chacha_test.sa` |
| `stdlib/channel.sa` | spawn-framed byte channels (`chan_*`): `chan_create`/`chan_send`/`chan_recv`/`chan_close` over `/bin/cat` with `<n>\n` framing, size clamp and handle/zero-size refusals; no poll, timeout or partial reads | `selfhost/stdlib_channel_test.sa` |
| `stdlib/cli.sa` | packed command-line flag, option and positional-argument parsing (`scli_*`) | `selfhost/stdlib_extended_test.sa` |
| `stdlib/crypto.sa` | SHA-256 and HMAC-SHA256 (`cx_sha256`, `cx_sha256_list`, `cx_sha256_raw`, `cx_hmac`, `cx_hmac_list`, `cx_hmac_raw`, `cx_hex`, `cx_hex_byte`, `cx_unhex`, `cx_bytes`, `cx_eq_hex`); FIPS 180-4 and RFC 4231 vectors, cross-checked against `sha256sum` when it is installed | `selfhost/stdlib_crypto_test.sa` |
| `stdlib/csv.sa` | RFC 4180-style CSV **row** codec (`csv_parse_row`, `csv_is_valid_row`, `csv_write_row`, `csv_ok`, `csv_count`, `csv_at`, `csv_push`, `csv_empty`, `csv_needs_quote`, `csv_quote`); quoted fields, embedded separators/CR/LF, doubled quotes, three malformed-row refusals; delimiter-parameterized `_d` variants and `csv_delim_ok` for TSV/semicolon/pipe; `csv_sniff`/`csv_parse_row_sniff` pick the separator from an unlabelled sample | `selfhost/stdlib_csv_test.sa` |
| `stdlib/csv_query.sa` | stable CSV joins, distinct, sorting and exact decimal aggregates | `selfhost/stdlib_data_toolkit_test.sa` |
| `stdlib/csv_stream.sa` | incremental RFC 4180 reading (`cs_*`) over `stdlib/csv.sa`: `cs_feed`/`cs_feed_d` take a chunk and return the status, the leftover state and the completed rows, so memory is bounded by the longest record instead of the document; quoted CRLF and doubled quotes may be split across any chunk boundary, CRLF and bare LF terminate identically, `cs_flush` refuses an unterminated quoted field instead of inventing a record, and a record past `cs_max_bytes()` (64 KiB) is refused rather than buffered without bound | `selfhost/stdlib_csv_stream_test.sa` |
| `stdlib/csv_table.sa` | whole CSV documents, validated packed tables, updates, filtering and projection; `ct_parse_d`/`ct_write_d` read and write any supported delimiter | `selfhost/stdlib_csv_dialect_test.sa` |
| `stdlib/data_toolkit.sa` | bounded header-based CSV analysis composed from CSV tables/queries, exact decimals, JSON writer and UTF-8 ([guide](DATA_TOOLKIT.md)) | `selfhost/stdlib_data_toolkit_test.sa` |
| `stdlib/database.sa` | storage-engine internals (`db_*`): slotted pages as `[capacity, key, value, ...]` with sorted keys, binary-searched `db_page_find`/`db_page_get`, status-first `db_page_put`/`db_page_del` (insert, replace, remove, absent, refused), `db_page_split` at the median with `db_split_mid`/`db_split_left`/`db_split_right`, and a printed byte model (`db_page_used`, `db_page_free`, `db_page_fits`, `db_page_fill` against a 4096-byte page); a checksummed four-number write-ahead log with `db_wal_append`, `db_wal_ok`, `db_wal_broken` and `db_wal_replay`; and conflict serializability (`db_serializable`, `db_conflict_count`) delegating cycle detection to `stdlib/parallel.sa`; no file I/O, mmap, fsync, B+tree, buffer pool, MVCC or recovery protocol | `selfhost/stdlib_database_test.sa` |
| `stdlib/datetime.sa` | proleptic Gregorian calendar: `dt_is_leap`, `dt_days_in_month`, `dt_valid`, `dt_jdn`, `dt_from_jdn`, `dt_weekday`, `dt_weekday_name`, `dt_month_name`, `dt_day_of_year`, `dt_days_between`, `dt_add_days`, `dt_format`, `dt_parse`, `dt_istr` | `selfhost/stdlib_datetime_test.sa` |
| `stdlib/decimal.sa` | exact, bounded decimal-string arithmetic: validation, normalization, comparison predicates, add/sub/mul/div, rounding, `abs`/`sign`/`min`/`max`, `trunc`/`floor`/`ceil`, `mod`, integer `pow`, and fixed-point formatting (`dec_to_fixed`) | `selfhost/stdlib_decimal_mature_test.sa` |
| `stdlib/deque.sa` | persistent fixed-capacity numeric ring deque (`Deque`, `DequePop`) | `selfhost/stdlib_vnext_test.sa` |
| `stdlib/duration.sa` | elapsed whole seconds as hours, minutes, seconds or H:MM:SS | `selfhost/stdlib_text_test.sa` |
| `stdlib/ed25519.sa` | Ed25519 signatures (RFC 8032, `ed25519_*`) on the twisted-Edwards point layer of `stdlib/pubkey.sa` plus `stdlib/sha512.sa`: `ed25519_public`/`ed25519_public_hex` (seed to 32-byte key, scalar = SHA-512(seed)[0..32] clamped with `b[31] % 64 + 64`), `ed25519_sign`/`ed25519_sign_hex` (deterministic nonce from SHA-512(prefix \|\| M) mod L, S = r + k*a mod L through `pk_scalar_muladd_L`), `ed25519_verify`/`ed25519_verify_hex` (strict: canonical point decoding, S < L, cofactorless [S]B - [k]A == R by encoding) and the `ed25519_scalar`/`ed25519_prefix`/`ed25519_reduce64`/`ed25519_negate` pieces; pinned against the RFC 8032 section 7.1 vectors and Python `cryptography` `Ed25519PrivateKey` for sign/verify, tamper and malformed-key refusals; no key generation, no key storage, no Ed25519ph/ctx prehash, no X25519 conversion, no RSA/ECDSA, no JOSE framing, no constant-time claim (double-and-add, not a ladder) | `selfhost/stdlib_ed25519_test.sa` |
| `stdlib/fields.sa` | unquoted byte-delimited field count and indexed access | `selfhost/stdlib_text_test.sa` |
| `stdlib/file_util.sa` | 5 `make` definitions: file helpers (`f_read`, `f_write`, `f_size`, `f_exists`, `f_lines`) | `tools/sxstdlib_remaining_fixtures_lib.sa` |
| `stdlib/fs_safe.sa` | checked read/write/copy/ensure-dir and relative child join over the published filesystem builtins; no atomic replace | `selfhost/stdlib_vnext_io_test.sa` |
| `stdlib/geometry.sa` | 2D squared distance, cross product, rectangle area/containment and interval overlap | `selfhost/stdlib_text_test.sa` |
| `stdlib/gzip.sa` | gzip (RFC 1952) member reader (`gz_*`) over `stdlib/zlib.sa`: `gz_is_gzip`, `gz_flag`, `gz_header_len` (FEXTRA/FNAME/FCOMMENT/FHCRC walk with the header CRC16 checked), `gz_name`, `gz_inflate` (CRC-32 and ISIZE trailer verified, output capped by `zlib_max_out()`), `gz_member_len`, `gz_header_ok`, `gz_summary`/`gz_crc_text`; Python `gzip`/`zlib`/`tarfile` fixtures pin valid members, six refusal classes and a `.tar.gz` -> `stdlib/tar.sa` chain; decompression only, first member only, no streaming, no I/O | `selfhost/stdlib_gzip_test.sa` |
| `stdlib/graph.sa` | bounded weighted graph algorithms (`gr_*`): BFS, Dijkstra distances/path, undirected components, DAG toposort; flat numeric graph, ≤64 nodes / ≤4096 edges, nonnegative integer weights | `selfhost/stdlib_library_pack_graph_test.sa` |
| `stdlib/hash.sa` | non-cryptographic checksums: `sh_sum_bytes`, `sh_is_digits`, `sh_poly`, `sh_djb2`, `sh_poly131`, `sh_sdbm`, `sh_adler32`, `sh_luhn_sum`, `sh_luhn_check_digit`, `sh_luhn_valid`, `sh_istr` | `selfhost/stdlib_hash_test.sa` |
| `stdlib/heap.sa` | persistent binary min-heap (`heap_*`, `HeapPop`): push/peek/pop, heapify, heap sort, k-smallest/k-largest; cap 4096, pop refusal keeps the input heap | `selfhost/stdlib_library_pack_heap_test.sa` |
| `stdlib/hex_text.sa` | hexadecimal codec for NUL-free byte strings, with explicit validation | `selfhost/stdlib_text_test.sa` |
| `stdlib/hkdf.sa` | HKDF (RFC 5869, `hkdf_*`) over SHA-256 and SHA-512: `hkdf_extract_sha256`/`hkdf_extract_sha512` (HMAC(salt, ikm), an empty salt meaning the HashLen zero bytes), `hkdf_expand_sha256`/`hkdf_expand_sha512` (T(i) = HMAC(prk, T(i-1) \|\| info \|\| i), output capped at 255*HashLen with 0 or beyond the cap refused), the combined `hkdf_sha256`/`hkdf_sha512` and hex forms; pinned against the RFC 5869 appendix A vectors and Python `cryptography` `HKDF` across multi-block lengths, empty salt/info and the cap refusals; no scrypt or Argon2 here, no key storage or rotation, no randomness, no streaming, no I/O | `selfhost/stdlib_hkdf_test.sa` |
| `stdlib/hmac_sha3.sa` | HMAC (RFC 2104) over SHA-3 (`hmac_*`) built on `stdlib/sha3.sa`: `hmac_sha3_256`/`hmac_sha3_512` with the SHA-3 block sizes (`hmac_block` = sponge rate, 136/72), hex forms, the padded-key/ipad/opad helpers and an accumulating `hmac_ct_eq`; the key is hashed first when it exceeds the block, and a non-byte key returns `[]`; pinned against Python `hmac` over `hashlib.sha3_256`/`sha3_512` including empty and over-block keys; no KMAC, no cSHAKE, no HKDF-over-SHA-3, no key storage, no streaming, no I/O | `selfhost/stdlib_hmac_sha3_test.sa` |
| `stdlib/hmac_sha512.sa` | HMAC (RFC 2104) over SHA-512 and SHA-384 (`hmac_sha512`, `hmac_sha384`, hex forms) built on `stdlib/sha512.sa`: the 128-byte block size, a key longer than the block replaced by its hash then zero padded, the 0x36/0x5c pads derived arithmetically (no bit builtins), `hmac512_ct_eq` for an accumulating tag comparison; pinned against Python `hmac` over `hashlib.sha512`/`sha384` including empty, one-block, over-block and 300-byte keys; no HKDF, no key storage, no randomness, no streaming, no I/O | `selfhost/stdlib_hmac_sha512_test.sa` |
| `stdlib/http_client.sa` | HTTP/1.0 client over `stdlib/net` sockets (`http_get_response`, `http_post_response`, `http_request`): URL parse (scheme/host/port/path), default port 80, `https` refused, header/body caps and status-line parse; no TLS | `selfhost/stdlib_http_test.sa` |
| `stdlib/image_png.sa` | PNG reader (`png_read_header`, `png_read_pixels`, `png_free_pixels`): signature/IHDR parse, 8-bit RGB/RGBA non-interlaced IDAT decode with `stdlib/zlib` inflate and scanline unfilter (None/Sub/Up/Average/Paeth) | `selfhost/stdlib_image_png_test.sa` |
| `stdlib/ini.sa` | INI and TOML-lite configuration text, read into a packed `csv_table.sa` table of (section, key, value) and written back canonical: `ini_parse`/`ini_valid`/`ini_get_text`, `ini_count`/`ini_has`/`ini_value`/`ini_find`/`ini_find_section`, `ini_section_count`/`ini_section_at`/`ini_key_count`/`ini_key_at`, `ini_new`/`ini_header_row`/`ini_default_section`/`ini_max_bytes`, functional `ini_set`/`ini_unset`/`ini_drop_section`/`ini_empty`, and `ini_write`/`ini_round_trips`; LF and CRLF alike, whole-line `;`/`#` comments and no inline comment, quoted values with the five escape pairs of rule 5, a repeated key or section refused instead of resolved, a 65536-byte input cap and the `csv_table.sa` caps on top, malformed text answered with chr(33) rather than a partly-parsed table; 53 `make` definitions (22 documented entry points and 31 additional helpers) | `selfhost/stdlib_ini_test.sa` |
| `stdlib/interval.sa` | closed intervals: containment, clamping, overlap and interpolation | `selfhost/stdlib_text_test.sa` |
| `stdlib/intmath.sa` | checked exact integer math (`im_*`) over `stdlib/result.sa`: add/sub/mul/div/mod, gcd/lcm, pow, isqrt, factorial, combination/permutation, prime factors/divisors, base 2–36 conversion; ±9007199254740991 window and explicit error codes | `selfhost/stdlib_library_pack_intmath_test.sa` |
| `stdlib/json_decimal.sa` | exact decimal reads and updates of existing JSON numbers | `selfhost/stdlib_json_boundary_test.sa` |
| `stdlib/json_deep.sa` | nested JSON reader and bounded mutations (`jd_set_raw`, `jd_delete_raw`, `jd_object_put_raw`, `jd_array_insert_raw`, `jd_object_ensure_raw`, `jd_put_raw`, `jd_valid`, `jd_type`, `jd_has`, `jd_raw`, `jd_text`, `jd_num`, `jd_flag`, `jd_len`, `jd_key`); dotted paths with dot-separated numeric indexes, 15 pinned refusals, agrees with `json_util.sa` on flat objects | `selfhost/stdlib_json_deep_test.sa` |
| `stdlib/json_util.sa` | flat-object JSON build/read (`j_escape`, `j_kv_text`, `j_kv_number`, `j_kv_flag`, `j_pair`, `j_obj`, `j_arr_numbers`, `j_has`, `j_get_text`, `j_get_number`, `j_get_flag`) | `selfhost/stdlib_json_test.sa` |
| `stdlib/json_write.sa` | nested JSON writer, functional object mutator (`jw_obj_set`, `jw_obj_del`), minifier (`jw_minify`) and multi-level pretty-printer (`jw_pretty`), round-tripping through `json_deep.sa`; boundary/precision oracle in `selfhost/stdlib_json_boundary.want` | `selfhost/stdlib_json_write_test.sa` |
| `stdlib/list_algo.sa` | 21 `make` definitions for typed list algorithms (`la_insert_sorted`, `la_sort`, `la_sorted`, `la_index_of`, `la_append`, `la_slice`, `la_take`, `la_drop`, `la_cumsum`, `la_repeat`, `la_scale`, `la_offset`, `la_zip_add`, `la_count_gt`, `la_remove_at`, `la_insert_at`, `la_distinct`, `la_lower_bound`, `la_upper_bound`, `la_merge_sorted`, `la_rotate`) | `selfhost/stdlib_list_search_test.sa` |
| `stdlib/list_util.sa` | 9 `make` definitions: list helpers (`l_len`, `l_get`, `l_sum`, `l_max`, `l_min`, `l_count`, `l_contains`, `l_reverse`, `l_range`) | `tools/sxstdlib_remaining_fixtures_lib.sa` |
| `stdlib/llm.sa` | byte tokens, bounded embedding lookup, multi-head attention, transformer-block inference and toy autoregressive generation | `selfhost/stdlib_datetime_test.sa` |
| `stdlib/llm_model_io.sa` | bounded versioned JSON model interchange for the one-block CPU model | `selfhost/stdlib_json_boundary_test.sa` |
| `stdlib/llm_safetensors.sa` | bounded SafeTensors F32 reader for the custom one-block model | `selfhost/stdlib_json_boundary_test.sa` |
| `stdlib/kdf.sa` | HMAC-SHA256 key derivation (`kdf_*`) built on `stdlib/crypto.sa`: `kdf_hash_len` 32 and `kdf_hkdf_max` 8160 (255 blocks), the arithmetic `kdf_bxor8`/`kdf_cat`/`kdf_take`/`kdf_xor` helpers and `kdf_be32`, an accumulating (non-early-exit) `kdf_ct_eq`, HKDF-Extract (`kdf_hkdf_extract`, all-zero salt when absent), HKDF-Expand (`kdf_hkdf_expand`, one-byte counter, refuses 0 and >8160) and the one-shot `kdf_hkdf`, plus PBKDF2-HMAC-SHA256 (`kdf_pbkdf2`, refuses iterations < 1, derived length 0 or >1024); RFC 5869 appendix A cases 1-3 and `hashlib.pbkdf2_hmac` vectors pinned, fixture dumps re-derived by Python `hmac`; no randomness, no salt policy, no iteration policy, no scrypt/argon2, no I/O | `selfhost/stdlib_kdf_test.sa` |
| `stdlib/lru.sa` | persistent bounded numeric LRU cache (`lc_*`): exact one-entry LRU eviction, promotion on `lc_fetch`, hit/miss counters, non-mutating `peek`, removal, reset/clear and malformed-cache refusal; capacity 1–256 | `selfhost/stdlib_lru_test.sa` |
| `stdlib/map.sa` | open-addressed numeric hash maps (`nmap_*`) and length-prefixed string maps (`smap_*`) with explicit layouts and caps | `selfhost/stdlib_extended_test.sa` |
| `stdlib/md2.sa` | RFC 1319 MD2 digest (`md2_*`): the 256-entry pi-derived S-box stored as a 512-hex-digit string (three entries are 0x00, which a Sayanox string cannot carry) and decoded by `md2_s`, `md2_xor`/`md2_nibble`/`md2_hex`, `md2_digest` (pad to 16 with the pad length, append the 16-byte checksum, 18 passes over the 48-byte state) and `md2_hex_digest`/`md2_hex_str`; digest output is a byte list because a digest routinely contains 0x00; pinned against all seven RFC 1319 appendix A.5 vectors plus a 16-zero-byte case, each reproduced with an independent Python model; obsolete cipher-grade digest kept for legacy interoperability, with no HMAC and no streaming API | `selfhost/stdlib_md2_test.sa` |
| `stdlib/math_adv.sa` | complex (`ma_cadd`/`ma_cmul`), matrix (`ma_mmul`, `ma_transpose`, `ma_mdet2`, `ma_mat_inv2`) and statistics (`ma_mean`, `ma_median`, `ma_stddev`); integers in, division truncates toward zero, stddev integer-scaled | `selfhost/stdlib_math_adv_test.sa` |
| `stdlib/money.sa` | exact decimal money helpers (`mo_*`) over `stdlib/decimal.sa`: packed amount lists, sum, largest-remainder allocation/split, tax/discount/rate rounding; never converts amounts through IEEE doubles | `selfhost/stdlib_library_pack_money_test.sa` |
| `stdlib/md4.sa` | RFC 1320 MD4 digest (`md4_*`): mod-2^32 `md4_add32`/`md4_sub32`, bit-by-bit `md4_and32`/`md4_or32`/`md4_xor32`/`md4_not32`, `md4_shl32`/`md4_shr32`/`md4_rotl32`, the round functions `md4_f`/`md4_g`/`md4_h` with the round-2 and bit-reversed round-3 word orders `md4_perm2`/`md4_perm3`, `md4_word` for little-endian block parsing and `md4_digest`/`md4_hex_digest`/`md4_hex_str`; the 32-bit primitives exist because no backend exposes bit builtins, and they are duplicated here on purpose so `md4.sa` can be loaded next to `tea.sa`; pinned against the eight RFC 1320 appendix A.5 vectors including the 1,000-byte case and a 16-zero-byte case; MD4 is broken by design for security purposes, no HMAC, no streaming | `selfhost/stdlib_md4_test.sa` |
| `stdlib/md5.sa` | RFC 1321 MD5 digest (`md5_*`): local mod-2^32 `md5_add32`, bit-by-bit `md5_and32`/`md5_or32`/`md5_xor32`/`md5_not32`, `md5_shl32`/`md5_shr32`/`md5_rotl32`, the 64 per-step constants `md5_k` (spelled out because no backend computes sin), the per-step rotation and message-word schedules `md5_shift`/`md5_word_index` and the four round functions `md5_f`, plus `md5_digest`/`md5_hex_digest`/`md5_hex_str`; digest output is a byte list; pinned against Python's `hashlib.md5` for the eight RFC 1321 appendix A.5 messages (including the 80-digit and 1,000-byte cases) and a 16-zero-byte block; MD5 is broken (chosen-prefix collisions are cheap) so it is kept for legacy checksums and vectors only, with no HMAC, no streaming and no length-extension defence | `selfhost/stdlib_md5_test.sa` |
| `stdlib/net.sa` | strict IPv4/CIDR/hostname helpers plus bounded literal-IPv4 TCP/UDP sockets (`net_tcp_*`, `net_udp_*`, `net_socket_*`); process-backed API and Linux/Python capability boundary documented below | `selfhost/stdlib_net_socket_test.sa` |
| `stdlib/notify.sa` | notification payload decisions (`nt_*`): title/body/tag validation and space collapsing (`nt_text_ok`, `nt_trim`, `nt_collapse`), the five levels and their names (`nt_priority_ok`, `nt_priority_name`/`nt_priority_of`, `nt_interrupts`), a one-line `1|priority|tag|title|body` record with escape-aware `nt_escape`/`nt_unescape`, `nt_record`/`nt_field`/`nt_parse_ok`/`nt_record_priority`, `{key}` template rendering, quiet hours (`nt_quiet_hour`, `nt_may_show`), a fixed-window limiter (`nt_window_hit`, `nt_rate_ok`), a djb2-style 32-bit dedup key and `nt_group_label`; no APNs/FCM/WebPush envelope, no channels, badges or receipts, no clock and no persistence | `selfhost/stdlib_notify_test.sa` |
| `stdlib/num_util.sa` | 17 untyped numeric helpers (`nu_trunc`, `nu_floor`, `nu_ceil`, `nu_round`, `nu_frac`, `nu_min`, `nu_max`, `nu_mod_pos`, `nu_int_div`, `nu_wrap`, `nu_map_range`, `nu_avg`, `nu_median3`, `nu_pi`, `nu_deg2rad`, `nu_rad2deg`, `nu_turn`) | `selfhost/stdlib_modules_test.sa` |
| `stdlib/parallel.sa` | deterministic concurrency control (`par_*`): a recursive mutex (`par_mutex_lock`/`unlock`/`free`), a writer-preferred read/write lock (`par_rw_read_try`/`write_try`/`unread`/`unwrite`), a counting semaphore with waiter hand-off, a reusable barrier and a countdown latch, all as pure `[status, ...state]` transitions on flat number lists; wait-for deadlock analysis (`par_waits`, `par_reach` Warshall closure, `par_deadlock`, `par_deadlock_size`); work-stealing policy (`par_steal_ok`/`par_steal_count`), earliest-deadline-first selection with tie-breaking (`par_edf_next`, `par_edf_late`), capped exponential backoff, pool sizing and the Amdahl ceiling in Q8 (`par_amdahl_q8`); no OS mutex, futex, fence or atomic, and no progress guarantee | `selfhost/stdlib_parallel_test.sa` |
| `stdlib/path.sa` | lexical POSIX path normalization, joining and component extraction (`spath_*`); no filesystem access | `selfhost/stdlib_extended_test.sa` |
| `stdlib/process.sa` | shell-backed processes (`process_spawn`, `process_wait`, `process_kill`): pidfile spawn over `/bin/sh`, bounded liveness polling, signal range 1..64; exit status not captured for non-child jobs | `selfhost/stdlib_process_test.sa` |
| `stdlib/pubkey.sa` | Curve25519 Schnorr-SHA256 key generation, signing and verification (`pk_*`) with domain separation and bounded 16-bit limbs; mathematical construction is documented, not an independent security audit | `selfhost/stdlib_pubkey_test.sa` |
| `stdlib/punycode.sa` | RFC 3492 Bootstring for one IDNA label over UTF-8 text (`pc_*`): `pc_base`/`pc_initial_bias`/`pc_initial_n`, `pc_digit_char`/`pc_digit_value` (case-insensitive input), `pc_threshold`/`pc_adapt`, `pc_encode`/`pc_decode` and `pc_valid` (decode-then-re-encode canonicality); all-basic labels keep the trailing delimiter, malformed, non-basic or out-of-range input is refused with the empty string; pinned against Python's `punycode` codec for `münchen`, `bücher`, `ü` and `日本語` plus the inverse decodes and the upper-case refusal; no `xn--` prefix handling, no IDNA UTS-46 mapping or normalisation, no domain-name validation, no case folding | `selfhost/stdlib_punycode_test.sa` |
| `stdlib/quoted_printable.sa` | RFC 2045 quoted-printable over byte lists (`qp_*`): `qp_escape`/`qp_triple`/`qp_nibble` and `qp_width`, `qp_encode` with an `=` soft line break before a line would pass 76 columns and never inside an `=XX` triple, `qp_decode` accepting lower-case hex and both `=\n` and `=\r\n`, the NUL-free wrappers `qp_encode_str`/`qp_decode_str`; `=` is always escaped and a trailing space or tab is escaped, while CR/LF pass through and reset the column counter; a malformed `=` is kept literally and a trailing `=` is dropped, exactly as Python's `quopri.decodestring`; every pin is `quopri.encodestring`/`quopri.decodestring` output for the same bytes; no charset labelling, no RFC 2047 header encoding, no dot-stuffing | `selfhost/stdlib_quoted_printable_test.sa` |
| `stdlib/rate_limit.sa` | caller-clocked persistent token bucket (`rl_*`): bounded capacity, deterministic integer-tick refill, exact retry-after accounting, zero-rate denial, non-mutating snapshots and reset; no wall-clock or distributed coordination claim | `selfhost/stdlib_rate_limit_test.sa` |
| `stdlib/rc4.sa` | the RC4 stream cipher (`rc4_*`): `rc4_identity`, `rc4_key_bytes`, `rc4_ksa`, `rc4_prga`, `rc4_keystream`/`rc4_keystream_hex`, `rc4_xor` and the symmetric `rc4_apply`/`rc4_apply_hex`; byte arithmetic only, so every backend runs it; the empty key, a key longer than 256 bytes and a state that is not a 256-byte permutation are refused with `[]`; pinned against the RFC 6229 keystream blocks for the key 01 02 03 04 05 and the three textbook vectors (`Key`/`Plaintext`, `Wiki`/`pedia`, `Secret`/`Attack at dawn`); RC4 is broken for new work and RFC 7465 forbids it, there is no constant-time claim, no RC4-drop-n, no RC4A/Spritz and no streaming state between calls | `selfhost/stdlib_rc4_test.sa` |
| `stdlib/regex.sa` | bounded byte-oriented regular expressions (`rx_*`): literals, `.`, ASCII classes and ranges with the `\d`/`\w`/`\s` complements, `\xHH` and control escapes, capturing and `(?:` non-capturing groups, alternation, greedy and lazy `*` `+` `?` `{m}` `{m,}` `{m,n}`, and the `^` `$` `\A` `\Z` `\b` `\B` anchors; `rx_find`/`rx_span`/`rx_groups`/`rx_group`/`rx_text`/`rx_match`/`rx_full`/`rx_search`/`rx_find_all`/`rx_count`/`rx_replace`/`rx_replace_first`/`rx_escape`; Python `re` preference order in `re.ASCII` mode over bytes, with stated limits (200-byte pattern, 1024-byte subject, 16 groups, 256 matches, per-attempt step budget). Backreferences, lookaround, inline flags, possessive quantifiers, POSIX classes and an unbounded repetition of an empty-matching body are refused, not guessed at | `selfhost/stdlib_regex_test.sa` |
| `stdlib/result.sa` | explicit numeric success/error results with validation, fallback and replacement helpers | `selfhost/stdlib_library_pack_intmath_test.sa` |
| `stdlib/running.sa` | prefix minima/maxima and consecutive differences of numeric lists | `selfhost/stdlib_text_test.sa` |
| `stdlib/security.sa` | secret-handling decisions (`sec_*`) over `stdlib/crypto.sa`: `sec_ct_eq_list`/`sec_ct_eq_hex` (no early exit), PBKDF2-HMAC-SHA256 `sec_pbkdf2_raw`/`sec_pbkdf2_hex` (1-100000 iterations, 1-64 byte output, RFC 7914 vector), `sec_token_raw`/`sec_token_hex` (HMAC-SHA256 label chain over caller entropy, >=16 bytes), `sec_redact_line`/`sec_redact_hex`, and the structural guards `sec_path_safe`/`sec_path_join`, `sec_header_safe`, `sec_url_host`/`sec_host_allowed`, `sec_password_score`/`sec_password_ok`; no TLS, no signature scheme, no randomness source | `selfhost/stdlib_security_test.sa` |
| `stdlib/semver.sa` | Semantic Versioning 2.0.0 (`sv_valid`, `sv_major`, `sv_minor`, `sv_patch`, `sv_prerelease`, `sv_build`, `sv_cmp`, `sv_eq`, `sv_lt`, `sv_gt`, `sv_lte`, `sv_gte`, `sv_to_str`; prerelease precedence, numeric identifiers without leading zeros, build metadata ignored, 128-byte cap, 2147483647 field cap) | `selfhost/stdlib_semver_test.sa` |
| `stdlib/set.sa` | persistent strictly-ascending numeric set (`set_*`): membership by binary search, add/remove, union/intersect/difference/symmetric difference, subset/equality, min/max; cap 4096, invalid input returns `[]` | `selfhost/stdlib_library_pack_set_test.sa` |
| `stdlib/sha3.sa` | Keccak-f[1600] sponge (`sha3_*`), FIPS 202: `sha3_256`/`sha3_512`, `shake128`/`shake256`, hex forms (`sha3_256_hex`, `sha3_512_hex`, `shake128_hex`), the 200-byte flat state with 8-byte lanes, `sha3_permute` (theta/rho/pi/chi/iota) and `sha3_sponge`; round constants generated from the FIPS 202 LFSR, rho/pi tables from the spec walk, all byte/bit arithmetic with no `bit_*` builtins, SHAKE output capped by `sha3_max_out()` (1024); pinned against `hashlib.sha3_256`/`sha3_512`/`shake_128`/`shake_256` across rate boundaries; no HMAC-SHA3, no pre-standard Keccak-256 padding, no cSHAKE/KMAC, no incremental API, no I/O | `selfhost/stdlib_sha3_test.sa` |
| `stdlib/sha1.sa` | FIPS 180-4 SHA-1 digest (`sha1_*`): the same local 32-bit primitives, `sha1_word` for big-endian block parsing, `sha1_k` (four round constants in blocks of twenty) and `sha1_f` (choose, parity, majority, parity), the 80-step schedule with `sha1_digest`/`sha1_hex_digest`/`sha1_hex_str`; digest output is a byte list; pinned against Python's `hashlib.sha1` for the FIPS 180 sample messages including the two-block 56-byte case and a 1,000-byte payload, plus a 16-zero-byte block; SHA-1 collisions are practical and it is deprecated for signatures, so it is kept for legacy formats (git, older TLS, archives) and vectors, with no HMAC and no streaming | `selfhost/stdlib_sha1_test.sa` |
| `stdlib/sha512.sa` | SHA-512 and SHA-384 (FIPS 180-4, `sha512_*`): `sha512`/`sha512_hex`/`sha512_text` and `sha512_384`/`sha512_384_hex`/`sha512_384_text`, with every 64-bit word carried as a two-element `[hi, lo]` list of 32-bit halves so all arithmetic stays below 2^53 and is exact on every backend (seed-min included); the 64-bit building blocks are published too (`sha512_add64`, `sha512_xor64`, `sha512_rotr64`, `sha512_shr64`, `sha512_and32`/`sha512_xor32`/`sha512_not32`, `sha512_mk64`/`sha512_get64`), xor/and/not are arithmetic bit loops and rotations are power-of-two multiplications because seed-min refuses the bit builtins; the round constants are the first 64 bits of the cube roots of the first 80 primes and the IVs the square roots of the first 8/16 primes (both re-derived in the fixture generator); padding writes the full 128-bit big-endian length field with the top 64 bits zero; digests are pinned against Python `hashlib` for the empty string, `abc`, the 896-bit FIPS vector, the lengths 1/55/56/111/112/127/128/129/239/240/255/256 that straddle both padding and block boundaries, and 10,000 `a` bytes, for SHA-512 and SHA-384 alike, and the dumped digests are re-derived independently; one-shot only, no streaming/incremental API, no HMAC, no HKDF, no SHA-512/224, no SHA-512/256, no hardware acceleration, no I/O and no constant-time claim | `selfhost/stdlib_sha512_test.sa` |
| `stdlib/signal.sa` | trap-backed signal registration (`signal_set`, `signal_ignore`) for signals 1..64 (SIGKILL/SIGSTOP refused): shell trap markers with fractional-signal refusal; handlers run via the shell, not in-process C | `selfhost/stdlib_signal_test.sa` |
| `stdlib/sm3.sa` | the SM3 hash of GB/T 32905-2016 (`sm3_*`): the same local 32-bit primitives, `sm3_word`, the permutations `sm3_p0`/`sm3_p1`, the per-step constants `sm3_t` (0x79CC4519 then 0x7A879D8A) and functions `sm3_ff`/`sm3_gg`, message expansion to 68 words plus the 64-word XOR schedule, and `sm3_digest`/`sm3_hex_digest`/`sm3_hex_str` for a 32-byte digest; digest output is a byte list; pinned against an independent Python model of the standard that reproduces the published GB/T vectors (empty message, `abcd` x16, `abc`, 1,000 bytes, a 16-zero-byte block); SM3 has no published practical break but far less third-party analysis than SHA-256, so prefer SHA-256 unless a standard requires SM3; no HMAC, no streaming | `selfhost/stdlib_sm3_test.sa` |
| `stdlib/sqlite.sa` | SQLite CLI bridge (`sqlite_open`, `sqlite_exec`, `sqlite_query`, `sqlite_close`): `command -v sqlite3` capability gate, single-quoted SQL shell escaping, `-csv` query output; requires the sqlite3 CLI, absent-branch stubbed | `selfhost/stdlib_sqlite_test.sa` |
| `stdlib/sort.sa` | stable bottom-up mergesort, binary search, lower/upper bounds, deduplication and order statistics (`sort_*`) | `selfhost/stdlib_extended_test.sa` |
| `stdlib/statistics.sa` | numeric list sum, mean, minimum, maximum, population variance and dot product, median, mode, stddev, range, quartiles, IQR, covariance, correlation, z-score, min-max scaling, percentiles, describe and histogram | `selfhost/stdlib_text_test.sa` |
| `stdlib/store.sa` | in-memory relational store (`db_*`): typed table shape, `db_insert`, filtered `db_update`/`db_delete`, `db_project`, stable `db_sort`, comparison and text predicates, per-row arithmetic filters, and packed-row/frame round trips; 58 `make` definitions (21 public helpers plus the encoding and predicate helpers they are built on), every operation bounded and every refusal returning `""` | `selfhost/stdlib_store_test.sa` |
| `stdlib/store_index.sa` | derived indexes over `stdlib/store.sa` tables (`ix_*`): `ix_hash_build`/`ix_ordered_build`, exact-key `ix_lookup`/`ix_rows_for`/`ix_count_key`, binary-searched `ix_range`/`ix_between`, `ix_min_key`/`ix_max_key`/`ix_rows`, and staleness detection (`ix_stale`/`ix_valid`) that refuses to answer from a snapshot the table has outgrown; 43 `make` definitions | `selfhost/stdlib_store_index_test.sa` |
| `stdlib/store_persist.sa` | bounded two-slot generation snapshots with read-back validation, atomic same-directory replacement, stale-transaction refusal, rollback and advisory writer lock; Linux helper/durability boundary and post-rename failure semantics are documented below | `selfhost/stdlib_store_persist_test.sa` |
| `stdlib/store_rel.sa` | relational algebra over `stdlib/store.sa` tables (`sr_*`): `sr_join`/`sr_left_join` on exact keys, `sr_group_count`/`sr_group_sum`/`sr_group_min`/`sr_group_max`/`sr_group_avg` (integer average with visible remainder), `sr_distinct`/`sr_distinct_rows`, and `sr_union`/`sr_intersect`/`sr_except`/`sr_same_rows`; accepts table frames and store states alike; 36 `make` definitions | `selfhost/stdlib_store_rel_test.sa` |
| `stdlib/store_sql.sa` | bounded SQL subset over one `rows` table: `SELECT`/`INSERT`/`UPDATE`/`DELETE`, one predicate and quoted literals; not a general SQL engine | `selfhost/stdlib_store_sql_test.sa` |
| `stdlib/str_text.sa` | 22 typed byte-string helpers (`t_is_space_byte`, `t_is_digit_byte`, `t_index_of`, `t_last_index_of`, `t_slice`, `t_trim_left`, `t_trim_right`, `t_trim`, `t_cmp`, `t_is_digits`, `t_pad_left`, `t_pad_right`, `t_word_count`, `t_replace`, `t_remove`, `t_hash`, `t_parse_uint`, `t_uint_str`, `t_count_char`, `t_starts_with`, `t_ends_with`, `t_normalize_ws`) | `selfhost/stdlib_modules_test.sa` |
| `stdlib/str_util.sa` | 14 string helpers (`s_len`, `s_at`, `s_join`, `s_prefix`, `s_suffix`, `s_reverse`, `s_repeat`, `s_count`, `s_contains`, `s_eq`, `s_upper`, `s_lower`, `s_starts`, `s_ends`) | `tools/sxstdlib_remaining_fixtures_lib.sa` |
| `stdlib/sxbn.sa` | Bengali greeting and exact-integer cardinal words 0–99 from pinned Unicode CLDR `%spellout-cardinal`; direct reviewed table rather than mechanical tens+digit compounds | `selfhost/stdlib_sxbn_test.sa` |
| `stdlib/sxcfg.sa` | strict flat `key=value` configuration (`sxcfg_*`) over CSV tables + INI: present-empty vs absent, persistent ordered updates, O(N log N) validation, malformed/duplicate/section refusal; 16,384 source bytes, 256 entries, 128-byte keys, 4,096-byte values, 65,536 packed bytes | `selfhost/stdlib_sxcfg_test.sa` |
| `stdlib/sxcli.sa` | bounded real-argv helpers (`sxcli_*`) excluding argv0: exact flags, separate/`=value` options, missing/empty status, option-aware positionals, `--`, whole-command diagnostics and usage; ≤4,096 args / ≤16,384 bytes each | `selfhost/stdlib_sxcli_test.sa` |
| `stdlib/sxlog.sa` | explicit persistent single-line logger (`SxLogger`, `SxLogEvent`) with no mutable global; levels 0–4, reversible control/backslash escaping, saturating counters; ≤16,384 message bytes / ≤65,544 record bytes | `selfhost/stdlib_sxlog_test.sa` |
| `stdlib/sxretry.sa` | caller-driven exact-integer retry arithmetic (`sxretry_*`): linear/exponential delays, complete plans/totals, 1–50 attempts and ordinals 0–49, saturation and malformed refusal; no sleeping scheduler | `selfhost/stdlib_sxretry_test.sa` |
| `stdlib/tar.sa` | POSIX ustar archives (`tar_*`) as plain byte lists, both directions: 512-byte headers (`tar_header`, `tar_header_ok`, `tar_checksum`), octal fields (`tar_octal`/`tar_unoctal`), the ustar `prefix` + `name` split (`tar_split_name`, 256 bytes), padded members and the two zero blocks (`tar_finish`), writing (`tar_add`, `tar_add_dir`) and reading (`tar_ok`, `tar_entry_count`, `tar_entry_name`/`_size`/`_data`/`_is_dir`, `tar_offset`, `tar_extract`, `tar_list`); archives written here are read by GNU `tar` and Python `tarfile` and vice versa, fixture pins both directions; no compression, no GNU long names, no file system access, no I/O | `selfhost/stdlib_tar_test.sa` |
| `stdlib/task_pool.sa` | bounded child-process fan-out over `spawn`/`child_*`; process concurrency, not threads | `selfhost/stdlib_vnext_io_test.sa` |
| `stdlib/tea.sa` | the TEA and XTEA block ciphers by Needham and Wheeler (`tea_*`): `tea_delta`/`tea_rounds`/`tea_mod`, mod-2^32 `tea_add32`, `tea_shl32`/`tea_shr32`/`tea_xor32`, key and block packing `tea_key_words`/`tea_block_words`/`tea_words_block`, word-level `tea_enc`/`tea_dec`/`tea_xtea_enc`/`tea_xtea_dec` and the 8-byte block wrappers `tea_enc_block`/`tea_dec_block`/`tea_xtea_enc_block`/`tea_xtea_dec_block`; keys must be 16 bytes and blocks 8 bytes, otherwise `[]`; pinned against the published all-zero vectors (TEA 41EA3A0A94BAA940, XTEA DEE9D4D8F7131ED9), two keyed vectors from an independent Python model, the delta*32 decrypt sum and round-trip identities; single-block ECB only, no CBC/CTR/GCM, no padding, no XXTEA, no constant-time claim, and both ciphers are legacy (TEA has equivalent keys), so AES or ChaCha20 is the right choice for real work | `selfhost/stdlib_tea_test.sa` |
| `stdlib/xxtea.sa` | Corrected Block TEA / XXTEA over 32-bit word lists (`xxtea_*`), the variable-length companion to the single-block TEA/XTEA in `tea.sa`: `xxtea_delta` (0x9E3779B9), `xxtea_rounds` (6 + 52/n), the mod-2^32 `xxtea_add32`/`xxtea_sub32`, `xxtea_shl32`/`xxtea_shr32`/`xxtea_xor32`/`xxtea_pow2`, the mixing function `xxtea_mx` with the `(p&3)^e` key slot, `xxtea_encrypt`/`xxtea_decrypt` for n >= 2 words, little-endian `xxtea_words`/`xxtea_bytes`, `xxtea_hex`/`xxtea_from_hex` and `xxtea_ok`; the ciphertext does NOT carry the length, so callers must pad and remember it, and the conventions shipped by several libraries (a length word, "replace the last word", big-endian packing) are deliberately absent; pinned against an independent transcription of the reference `btea.c` for n = 2..9 words plus refusal cases, because no third-party base91-style vector set is authoritative here, and the pip `xxtea` package is not used (it does not implement the paper's padding); XXTEA is malleable and not a modern AEAD, and there is no padding, authentication or streaming | `selfhost/stdlib_xxtea_test.sa` |
| `stdlib/template.sa` | safe `{name}` templates (`tpl_*`) over `stdlib/map.sa`: one-pass substitution, doubled-brace escapes, strict render, fallback render, syntax validation and escaping | `selfhost/stdlib_library_pack_template_test.sa` |
| `stdlib/text_metric.sa` | byte-string similarity (`tm_*`): Hamming, Levenshtein, LCS length, common prefix/suffix, subsequence, integer similarity percent; edit/LCS inputs bounded at 256 bytes | `selfhost/stdlib_library_pack_text_test.sa` |
| `stdlib/text_search.sa` | byte substring search, non-overlapping count and replacement | `selfhost/stdlib_text_test.sa` |
| `stdlib/text_wrap.sa` | deterministic byte-oriented wrapping (`tw_*`): whitespace normalization, greedy wrap with hard word splitting, indented wrap, suffix truncation; width 1–4096, not Unicode grapheme-aware | `selfhost/stdlib_library_pack_text_test.sa` |
| `stdlib/thread.sa` | spawn-handle threads (`thread_spawn`, `thread_join`): concurrent `spawn` handles, join returns the exit status, invalid/empty/over-cap refusals (max 8); no in-process threads or function values | `selfhost/stdlib_thread_test.sa` |
| `stdlib/tiny.sa` | 36 `make` definitions: 31 public numeric helpers and 5 internal recursion helpers (`no_factor_from`, `rev_num`, `has_sq_from`, `div_floor`, `isqrt_from`) | `selfhost/stdlib_growth_test.sa` |
| `stdlib/toml.sa` | bounded TOML-lite parser/writer: bare ASCII keys and single-component tables, scalar values and flat arrays; documented omissions and caps are in the R07 ledger | `selfhost/stdlib_toml_test.sa` |
| `stdlib/ubidi.sa` | Unicode 17.0.0 bidirectional algorithm (`ubd_*`) after `stdlib/utf8.sa`: UAX #9 rev 51 BD1–BD16/P1–P3/X1–X10/W1–W7/N0–N2/I1–I2/L1–L2, 1,611 explicit + 23 `@missing` class ranges, 128 bracket pairs, 114 mirrored ranges / 428 mappings, rich resolution/paragraph/line/document records, visual order and UTF-8 reordering; 4,096-scalar cap, NUL in scalar APIs, automatic base direction and X9 inverse positions; no HL2–HL6 overrides, locale tailoring or L3 font shaping | `selfhost/stdlib_ubidi_test.sa` |
| `stdlib/uca.sa` | Unicode 17.0.0 Default Unicode Collation Element Table (`uca_*`) after `stdlib/utf8.sa`: UTS #10 rev 53 DUCET commit `ecd26be2e82be37609090942c14e518e57e905d8`, 39,749 raw mappings, 964 contractions, recursive NFD, full numeric domain including surrogates and implicit ideograph/siniform/Tangut/Nushu/Khitan weights, strengths 1–5, Non-ignorable/Shifted flat numeric keys and comparison; 4,096 input scalars, 16,384 NFD scalars, 73,728 CEs; no locale/CLDR tailoring, NFKC, backwards weighting, case-first or Blanked/Shift-Trimmed modes | `selfhost/stdlib_uca_test.sa` |
| `stdlib/ucase.sa` | full Unicode case conversion and case folding (`uc_*`) over `stdlib/utf8.sa`: UAX #44 default `uc_upper`/`uc_lower`/`uc_title` built from the Unicode 17.0.0 UCD files themselves (1,368 simple-casing groups over 2,989 code points, 103 `SpecialCasing` entries with multi-code-point mappings, 1,585 case-folding entries), `uc_fold` for caseless comparison, `uc_cased`/`uc_case_ignorable`, `uc_fold_equal`, code-point and string APIs; default mapping only -- no Turkish/Azeri, Final_Sigma, Lithuanian or Dutch tailoring, no NFKC_Casefold, no locale collation | `selfhost/stdlib_ucase_test.sa` |
| `stdlib/ugraph.sa` | extended grapheme clusters (`ug_*`) over `stdlib/utf8.sa` + `stdlib/uwidth.sa`: UAX #29 GB1–GB999 including GB9c Indic conjuncts, GB11 emoji ZWJ and GB12/13 regional-indicator pairing; boundary offsets, count, at/slice/take/drop, reverse, per-cluster truncation and cluster width | `selfhost/stdlib_ugraph_test.sa` |
| `stdlib/uident.sa` | UAX #31 identifier syntax (`uid_*`) over `stdlib/utf8.sa`: `uid_xid_start`/`uid_xid_continue` for one code point from the Unicode 17.0.0 `DerivedCoreProperties.txt` tables (779 XID_Start ranges, 1422 XID_Continue ranges), `uid_valid` for a whole string with the explicit leading-underscore rule, `uid_valid_nfkc` for the stricter NFKC reading UAX #31 asks for, `uid_valid_list`, and `uid_same` for same-after-NFKC; `uid_valid` is the property-only answer that agrees with CPython's `str.isidentifier` | `selfhost/stdlib_uident_test.sa` |
| `stdlib/uline.sa` | Unicode 17.0.0 line breaking (`ulb_*`) after `stdlib/utf8.sa`: UAX #14 rev 55 default LB1–LB31, LB1 AI/SG/XX/CJ/SA resolution from LB/GC/EAW/emoji tables, 49 classes, scalar/UTF-8 boundary lists, count, ordinal start/end, at/slice/take/drop; up to 4,096 scalars, NUL only in scalar lists; no locale/dictionary tailoring, hyphenation, rich-text runs or glyph shaping | `selfhost/stdlib_uline_test.sa` |
| `stdlib/unorm.sa` | Unicode normalization (`un_*`) over `stdlib/utf8.sa`: NFC, NFD, NFKC and NFKD built from the Unicode 17.0.0 UCD files themselves (968 combining classes in 403 ranges, 2081 canonical decompositions, 961 primary composites, 73 Full_Composition_Exclusion ranges, 3833 tagged compatibility mappings), recursive decomposition, stable canonical ordering, blocked composition, Hangul arithmetic in both directions, code-point and string APIs, `un_is_nfc`/`un_is_nfd`/`un_is_nfkc`/`un_is_nfkd`, `un_equal` and `un_compat_equal`; no case folding, no collation, no bidi | `selfhost/stdlib_unorm_test.sa` |
| `stdlib/url.sa` | percent-encoding/decoding (`surl_encode`, `surl_decode`, `surl_decode_ok`) and packed query strings (`surl_query_parse`, `surl_query_write`, `surl_query_push`, `surl_query_count`, `surl_query_key`, `surl_query_value`, `surl_query_get`, `surl_query_has`, `surl_query_empty`) | `selfhost/stdlib_url_test.sa` |
| `stdlib/usentence.sa` | Unicode 17.0.0 sentence segmentation (`usb_*`) after `stdlib/utf8.sa`: UAX #29 rev 47 default SB1–SB11/SB998 state machine, 15 classes and 2,495 merged property ranges, scalar/UTF-8 boundary lists, count, ordinal start/end, at/slice/take/drop; up to 4,096 scalars, NUL only in scalar lists; no CLDR abbreviations or locale tailoring | `selfhost/stdlib_usentence_test.sa` |
| `stdlib/utext.sa` | code-point-aware text (`ut_*`) over `stdlib/utf8.sa`: length, at/slice/take/drop, reverse, ASCII-only case mapping, exact Unicode `White_Space` trimming, non-splitting truncation, search/count/prefix/suffix; code points not graphemes, no normalization or display width | `selfhost/stdlib_utext_test.sa` |
| `stdlib/uuencode.sa` | classic uuencode text for byte lists (`uu_*`), the `binascii.b2a_uu` flavour: `uu_line_len` (45), `uu_len_char`, `uu_char_value`/`uu_line_bytes`, `uu_encode` emitting one length-prefixed line per 45 bytes, `uu_decode` refusing a short, malformed or over-long line, and the NUL-free wrappers `uu_encode_str`/`uu_decode_str`; a 6-bit value 0 is written as a space (not the historical backtick) while the decoder accepts both spellings, and a short final group is zero-padded although the length character reports the true byte count; every pin is `binascii.b2a_uu`/`a2b_uu` output for the same chunk, including the 45/46-byte boundaries and a 100-byte multi-line payload; no `begin`/`end` framing, no file mode or name field, no base64 alternative | `selfhost/stdlib_uuencode_test.sa` |
| `stdlib/ui.sa` | the sxui core (`ui_*`): integer UI maths with no window, event loop, font rasteriser or I/O. Rectangles (`ui_rect`, `ui_rect_ok`, `ui_inset`, `ui_inset4`, `ui_center`, `ui_contains`, `ui_intersect`, `ui_is_empty`), weighted splits that always add back up because the last slice takes the remainder (`ui_split_cols`, `ui_split_rows`) and hit testing over a flattened list (`ui_hit`); focus traversal with wrap (`ui_focus_next`) and the button state machine (`ui_button_step`, `ui_button_clicked`, `ui_slider_value`) plus a 44 px pointer target (`ui_target_ok`, `ui_min_target`); integer easing in thousandths (`ui_ease_linear`, `ui_ease_in_quad`, `ui_ease_out_quad`, `ui_ease_in_out_cubic`, `ui_lerp`, `ui_progress`); a monospace metric model with greedy word wrap and ellipsis (`ui_advance`, `ui_line_height`, `ui_text_w`, `ui_cols`, `ui_text_h`, `ui_text_wrap`, `ui_text_ellipsis`); colour parse/format/blend/luma (`ui_colour`, `ui_colour_hex`, `ui_blend`, `ui_luma`, `ui_delta`, `ui_readable` — a channel heuristic, not WCAG maths); and a byte-exact display list of fill/text/line/clip/pop ops (`ui_dl_fill`, `ui_dl_text`, `ui_dl_line`, `ui_dl_clip`, `ui_dl_pop`, `ui_dl_ok`, `ui_dl_ops`) parsed back by an independent reader; drawing itself belongs to `stdlib/canvas.sa` | `selfhost/stdlib_ui_test.sa` |
| `stdlib/tooling.sa` | developer-tooling primitives (`tl_*`) with no process, filesystem, clock or network: one-byte/two-hex helpers and a byte-wise `tl_text_cmp`; a path glob subset with `*` (never crosses `/`), `**` (crosses `/`), `?`, `[abc]`/`[a-z]`/`[!abc]`/`[^abc]` classes and strict `tl_glob_ok` validation, matched by a bounded backtracking `tl_glob_match`; `sha256sum`-shaped checksum manifests (`tl_manifest_put`/`drop`/`select`/`get`/`find`, strict sorted `tl_manifest_ok`, `tl_manifest_changed`, `tl_stale`); and a unified diff (`tl_diff_text`, LCS edit script with three lines of context, `,count` dropped at 1 and `-0,0` starts, 512-line sides) with a verifying applier (`tl_patch_apply`, `tl_patch_ok`, `tl_refused`) that re-checks every context line and hunk count and never trusts offsets; plus gate text (`tl_status_line`, `tl_verdict`, `tl_exit_code`, `tl_budget_ok`). Diffs are byte-identical to Python `difflib.unified_diff` on the fixture cases and round-trip through an independent reader; no shell expansion, brace sets, escape byte or `\ No newline at end of file` marker | `selfhost/stdlib_tooling_test.sa` |
| `stdlib/utf8.sa` | strict RFC 3629 UTF-8 codec (`u8_*`): validation, scalar encode/decode, byte-offset ↔ code-point-index navigation, slicing, list/byte round trips, BOM strip, and maximal-subpart repair; refuses overlong forms, surrogates and > U+10FFFF; NUL-free strings, cap 65536 bytes | `selfhost/stdlib_utf8_test.sa` |
| `stdlib/utf16.sa` | UTF-16 code-unit view of UTF-8 text in both byte orders (`u16_*`): `u16_hi_base`/`u16_lo_base`/`u16_plane`, unit counting and navigation `u16_units`/`u16_units_before`/`u16_units_of`/`u16_from_units`, byte-list codecs `u16_le_bytes`/`u16_be_bytes`/`u16_unit_at`/`u16_units_from_le`/`u16_units_from_be`/`u16_from_le`/`u16_from_be`, surrogate validation `u16_valid_units`/`u16_valid_le`/`u16_valid_be` and BOM helpers `u16_bom_le`/`u16_bom_be`/`u16_bom_kind` (1 = LE, 2 = BE, 0 = none); byte output is a list because UTF-16 is full of 0x00; pinned against Python's `utf-16-le`/`utf-16-be` codecs for BMP text, the astral U+1F600 surrogate pair, a lone high surrogate and odd byte counts; no UTF-32, no endianness autodetection beyond `u16_bom_kind`, no transcoding streams, no encoding of unpaired surrogates | `selfhost/stdlib_utf16_test.sa` |
| `stdlib/utf32.sa` | UTF-32 code points of UTF-8 text in both byte orders (`u32_*`): `u32_width`/`u32_max_cp`/`u32_sur_lo`/`u32_sur_hi`, `u32_cp_ok`, `u32_codes`/`u32_from_codes`, `u32_le_bytes`/`u32_be_bytes`, `u32_code_at`/`u32_decode`/`u32_from_le`/`u32_from_be`, `u32_valid`/`u32_valid_le`/`u32_valid_be` and `u32_bom_le`/`u32_bom_be`/`u32_bom_kind` (1 = LE, 2 = BE, 0 = none); byte output is a list because three of every four UTF-32 bytes are 0x00; surrogates and values above 0x10FFFF are refused rather than encoded, a byte count that is not a multiple of four is invalid, and empty input is valid; pinned against Python's `utf-32-le`/`utf-32-be` codecs for BMP text, the astral U+1F600, a surrogate-only unit and odd byte counts; no streaming reader, no endianness guessing beyond `u32_bom_kind`, no normalisation | `selfhost/stdlib_utf32_test.sa` |
| `stdlib/uwidth.sa` | terminal display width (`uw_*`) over `stdlib/utf8.sa`: 0/1/2 columns per code point from Unicode 17.0.0 `EastAsianWidth` and `General_Category`, string width, monospace test, column padding and non-splitting column truncation; Ambiguous is 1, controls are 0; sums code points, so use `ug_width` for ZWJ sequences | `selfhost/stdlib_uwidth_test.sa` |
| `stdlib/uword.sa` | UAX #29 word boundaries (`uwb_*`) over `stdlib/utf8.sa` + `stdlib/uwidth.sa`: 19 `Word_Break` classes and `Extended_Pictographic` from the Unicode 17.0.0 data files (1,432 property entries merged to 1,100 class triples, 451 emoji entries to 156 pairs, bisection), WB1-WB999 including WB3c `ZWJ` x pictograph, WB4 skipping of `Extend`/`Format`/`ZWJ` on both sides, WB7a/b/c Hebrew quotes, WB11/WB12 decimals, WB13a/b `ExtendNumLet` and WB15/16 regional-indicator pairing; `uwb_class`/`uwb_is_extpict` for one code point, `uwb_breaks_cp`/`uwb_count_cp` over a code-point list, `uwb_breaks`/`uwb_count` over a string in byte offsets, and `uwb_word_start`/`uwb_word_end`/`uwb_slice`/`uwb_take`/`uwb_drop`; refuses malformed UTF-8 and text over 4,096 code points | `selfhost/stdlib_uword_test.sa` |
| `stdlib/varint.sa` | LEB128 variable-length integers over byte lists (`vi_*`): unsigned `vi_bytes`/`vi_decode`/`vi_decode_at`/`vi_next`/`vi_size`/`vi_encode_list`/`vi_decode_list`, zig-zag signed `vi_zigzag`/`vi_unzigzag`/`vi_bytes_signed`/`vi_decode_signed`/`vi_decode_signed_at` and the exact-domain bound `vi_max` (2^53); negative or out-of-domain values and more than eight groups are refused, and truncated or trailing input returns -1 or an empty list instead of a partial decode; byte lists rather than strings because an encoding can carry 0x00; pinned against an independent Python LEB128 model (300 = 0xAC 0x02, 3000000 = 0xC0 0x8D 0xB7 0x01, zig-zag of -150 = 299, zig-zag of 300 = 600); no protobuf tag/wire-type framing, no two's-complement signed form, no streaming reader | `selfhost/stdlib_varint_test.sa` |
| `stdlib/vector.sa` | numeric vector add, subtract, scale, dot product and squared lengths/distances | `selfhost/stdlib_text_test.sa` |
| `stdlib/video.sa` | frame pipeline over `stdlib/canvas.sa` (`vd_*`): BT.601 full-range YUV 4:2:0 packing/unpacking with integer-only averaging, `vd_y`/`vd_u`/`vd_v` and the inverse `vd_r_of`/`vd_g_of`/`vd_b_of`, frame differencing (`vd_diff_mean` in thousandths of a full step, `vd_diff_max`) and `vd_scene_cut`, a frame clock (`vd_frame_ms`, `vd_frame_of`, `vd_ms_of`, `vd_timecode`) for 1-120 fps, and an uncompressed AVI writer (`vd_clip_add`, `vd_clip_frames`, `vd_avi`) producing RIFF/AVI with avih, strh/strf 24-bit BI_RGB, bottom-up 4-byte-strided `00db` frames and an idx1 key-frame index; 256x256 frame cap, 64-frame clip cap, odd or 1-pixel frame sides refused rather than cropped; no decode, no H.264/VP8/MP4/MKV, no audio stream, no studio-range Y | `selfhost/stdlib_video_test.sa` |
| `stdlib/windows.sa` | Windows wire formats (`wn_*`), no Win32 call and no OS port: printable-ASCII UTF-16LE text (`wn_utf16`, `wn_utf16_ok`, `wn_utf16_str`, `wn_utf16_len`, `wn_utf16_units`); `CommandLineToArgvW` quoting (`wn_quote_arg`, `wn_cmdline`) with backslash-run doubling pinned by an independent re-parser; sorted environment blocks (`wn_env_block`, `wn_env_sorted_text`, `wn_env_entry`, `wn_env_item_ok`) closed by the empty entry; registry roots (`wn_hive`, `wn_hive_name`), key paths and value payloads for REG_SZ/EXPAND_SZ/BINARY/DWORD/QWORD/MULTI_SZ (`wn_reg_type`, `wn_reg_key_ok`, `wn_reg_value`, `wn_unhex`); `HRESULT_FROM_WIN32` and its `0x` spelling (`wn_hr`, `wn_hr_ok`, `wn_hr_hex`, `wn_error_text`); binary SIDs with 48-bit authorities and up to 15 sub-authorities (`wn_sid_ok`, `wn_sid_subs`, `wn_sid_size`, `wn_sid_bin`, `wn_sid_text`); PE32+ headers (`wn_dos_header`, `wn_coff_header`, `wn_opt_header64`, `wn_section`, `wn_import_desc`, `wn_thunk_name`/`wn_thunk_ord`, `wn_hint_name`) and a whole one-section image with the folded PE checksum (`wn_pe64`, `wn_pe_checksum`), byte-checked by an independent header parser; and the SxS manifest with asInvoker trust info and per-monitor-v2 DPI (`wn_manifest`, `wn_manifest_ok`, `wn_xml_escape`); no signing, no loader, no DEX/IL, no registry access at run time | `selfhost/stdlib_windows_test.sa` |
| `stdlib/winpath.sa` | lexical Windows/POSIX path normalization, join and checked child join; no I/O or OS port claim | `selfhost/stdlib_vnext_test.sa` |
| `stdlib/ws.sa` | WebSocket wire codec (RFC 6455, `ws_*`): SHA-1 accept key, base64, opening request/101 response, frame encode/decode with the 7/16/64-bit length forms, mask transform, fragmentation and control frames, close codes; every non-minimal, truncated, RSV-set or oversized input answered with an explicit refusal; no transport, no TLS, no permessage-deflate | `selfhost/stdlib_ws_test.sa` |
| `stdlib/x25519.sa` | X25519 (RFC 7748) Diffie-Hellman over the GF(2^255 - 19) limb arithmetic of `stdlib/pubkey.sa` (`x25519_*`): `x25519(scalar, u)` with RFC clamping (`x25519_clamp`: `k[0] &= 248`, `k[31] = k[31] % 64 + 64`, so the top bit is clear and bit 254 set) and the u high bit masked, `x25519_base`/`x25519_public` (u = 9), `x25519_shared`/`x25519_shared_ok` (0 for the all-zero low-order result RFC 7748 section 6.1 says to reject), `x25519_decode`/`x25519_encode`, `x25519_bit`, `x25519_sel` (limb-wise conditional select), `x25519_small` (a24 = 121665 by double and add), `x25519_ladder` over bits 254..0, and the hex/istr helpers; RFC 7748 section 5.2 vectors, the section 6.1 Alice/Bob key pair and its two-way shared secret, three further exchanges, clamp/mask/refusal cases pinned against Python `cryptography` plus a from-first-principles RFC 7748 ladder, and the dumped public key/shared secret re-derived independently; limbs are 16 x 16 bits with the `38 *` fold so every product stays below 2^53, and the swap is arithmetic rather than a branch on the scalar bit; control-flow only, no timing claim for the limb arithmetic itself; no key generation (the caller supplies the scalar), no key storage, no X448, no Ed25519 signing/verification, no HKDF, no I/O, and a scalar or point that is not exactly 32 bytes returns `[]` | `selfhost/stdlib_x25519_test.sa` |
| `stdlib/xml.sa` | basic XML reader (`xml_parse`, `xml_get`, `xml_tag`, `xml_count`, `xml_child`, `xml_attr`, `xml_text`): nested-string tree, tag paths, attribute lookup and entity decode; no namespaces, CDATA or comments | `selfhost/stdlib_xml_test.sa` |
| `stdlib/yaml.sa` | block YAML reader (`yaml_parse`, `yaml_get`, `yaml_rows`, `yaml_cell`): indentation mappings, `-` sequences, flow maps, scalar types and JSON-like string output; no anchors, tags or multi-document streams | `selfhost/stdlib_yaml_test.sa` |
| `stdlib/zlib.sa` | RFC 1950/1951 inflate (`zl_inflate`, `zl_zlib_inflate`) plus adler32 and hex: stored/fixed/dynamic Huffman, depth-limited decode tree, `zl_unfilter`/`zl_filter_row` scanline helpers | `selfhost/stdlib_zlib_test.sa` |
| `stdlib/adv_calendar.sa` | leap-year, quarter, weekday/weekend and month-length helpers; the fixture pins the Gregorian leap rule (2000/1900/2024), quarters 1..4 and the month-length table | `selfhost/stdlib_adv_calendar_test.sa` |
| `stdlib/adv_color.sa` | integer grayscale, channel inversion and brightness helpers; the fixture pins the BT.601 luma fractions, channel inversion and the max-channel brightness | `selfhost/stdlib_adv_color_test.sa` |
| `stdlib/adv_compress.sa` | byte-list run-length encoding, decoding and ratio reporting; the fixture pins `a3b2`/`a9a3` encodings, the split-run loop, decode of odd tails and the size ratio | `selfhost/stdlib_adv_compress_test.sa` |
| `stdlib/adv_crypto_lite.sa` | toy XOR and simple-checksum demonstrations; not cryptographic security; the fixture pins the byte XOR table, its involution and the djb2 reduction 5381 * 33 + byte mod 4294967291 | `selfhost/stdlib_adv_crypto_lite_test.sa` |
| `stdlib/adv_encode.sa` | hexadecimal and binary-text codec helpers; the fixture pins hex 0x41/0x42, the "ff" ceiling, odd-length and non-hex refusals, and base-2 text | `selfhost/stdlib_adv_encode_test.sa` |
| `stdlib/adv_finance.sa` | simple interest, compound growth, tax, discount and split calculations; the fixture pins simple interest, the compound multiplier, tax/discount and the exact integer split with its remainder | `selfhost/stdlib_adv_finance_test.sa` |
| `stdlib/adv_geometry2.sa` | 2D distance, midpoint, rectangle area/perimeter and containment; the fixture pins squared distance, half-integer midpoints, rectangle area/perimeter and corner-order-independent containment | `selfhost/stdlib_adv_geometry2_test.sa` |
| `stdlib/adv_graph_plus.sa` | packed adjacency-matrix construction, degree and bounded BFS; the fixture pins adjacency lookups, degree, BFS distances from several sources and the empty-graph refusals | `selfhost/stdlib_adv_graph_plus_test.sa` |
| `stdlib/adv_matrix.sa` | row-major matrix indexing, sum, transpose and scaling; the fixture pins row-major `am_get`, `am_set`, sum, the 2x3 transpose and scaling | `selfhost/stdlib_adv_matrix_test.sa` |
| `stdlib/adv_ml.sa` | small activation and numeric-list dot/sum/mean helpers; the fixture pins ReLU, the 0.01 leaky slope, dot-product truncation and mean of an empty list | `selfhost/stdlib_adv_ml_test.sa` |
| `stdlib/adv_net_plus.sa` | lexical loopback, dotted-host and IPv4-component helpers; no sockets; the fixture pins the 0..65535 port window and the lexical loopback/dot/part-count helpers | `selfhost/stdlib_adv_net_plus_test.sa` |
| `stdlib/adv_parse.sa` | ASCII number/alpha predicates, integer conversion and trimming; the fixture pins ASCII number/alpha predicates, `-` handling, integer conversion and whitespace trimming | `selfhost/stdlib_adv_parse_test.sa` |
| `stdlib/adv_physics.sa` | basic kinetic/potential energy, force, momentum and pressure formulas; the fixture pins the kinetic/potential/force/momentum/pressure formulas, including the zero divisors | `selfhost/stdlib_adv_physics_test.sa` |
| `stdlib/adv_pipeline.sa` | numeric-list map, threshold filter, sum reduction and prefix take; the fixture pins map, strict threshold filter, sum reduction and clamped prefix take | `selfhost/stdlib_adv_pipeline_test.sa` |
| `stdlib/adv_search.sa` | byte substring index, word counting and membership; the fixture pins byte offsets, the -1 miss, the empty-pattern 0 and word counts over space/tab/LF | `selfhost/stdlib_adv_search_test.sa` |
| `stdlib/adv_stats.sa` | numeric-list descriptive statistics, quartiles/IQR, correlation, regression, outlier and histogram helpers; distinct from acceptance-wired `statistics.sa`; the fixture pins mean/median/variance (population), mode, linearly interpolated percentiles and IQR, covariance, correlation, z-scores and a slope/intercept/r^2 regression | `selfhost/stdlib_adv_stats_test.sa` |
| `stdlib/adv_structures.sa` | list-encoded stack, queue and related container helpers; the fixture pins copy-on-push stacks and FIFO queues, plus empty-container peeks and pops | `selfhost/stdlib_adv_structures_test.sa` |
| `stdlib/adv_text2.sa` | ASCII slug, word-count and uppercase helpers; the fixture pins the slug mapping (runs not collapsed), word counts over four separators and ASCII upper case | `selfhost/stdlib_adv_text2_test.sa` |
| `stdlib/adv_timex.sa` | calendar and seconds-to-H:MM:SS helpers; the fixture pins the leap table, quarters, weekend days and `at_secs_to_hms` for 0/59/3600/3661/45296/86399 | `selfhost/stdlib_adv_timex_test.sa` |
| `stdlib/adv_validate.sa` | lexical email, phone and URL-like predicates; not deliverability or URL-security proof; the fixture pins the one-`@`-one-dot e-mail shape, the phone character set and the literal "http" prefix | `selfhost/stdlib_adv_validate_test.sa` |
| `stdlib/ai_real.sa` | small linear/MLP gradient-descent helpers, local model serialization and optional GET dataset fetch; the fixture pins the reductions, dot product, MSE, sigmoid identity, exp/tanh/ReLU bounds and z-score normalisation | `selfhost/stdlib_ai_real_test.sa` |
| `stdlib/blockchain_real.sa` | proof-of-work/Merkle-style ledger data helpers and local persistence; no full P2P node or blockchain-network equivalence; the fixture pins the adler32/djb2 digest pair, block index parsing, the prev-hash check, the proof-of-work prefix gate and chain line counting | `selfhost/stdlib_blockchain_real_test.sa` |
| `stdlib/crypto_real.sa` | educational stream-encryption/HMAC/key-serialization helpers; no independent cryptographic assurance; the fixture pins the LCG bytes, the three-part digest, the MAC construction, tamper refusal, sign/verify and KDF determinism | `selfhost/stdlib_crypto_real_test.sa` |
| `stdlib/data_analysis.sa` | numeric-list cleaning, transforms, descriptive statistics, regression and CSV/group helpers; the fixture pins the descriptive statistics, interpolated percentiles/IQR, cumulative/difference transforms, fills and clipping, outlier counting and the regression/error metrics | `selfhost/stdlib_data_analysis_test.sa` |
| `stdlib/db_real.sa` | in-memory/packed table, CRUD/join/index calculations and local serialization; no SQL server, concurrent transaction manager or remote database; the fixture pins adler32 `db_hash`, the pipe/LF escape forms, split/line/field access, field replacement and row/column counts | `selfhost/stdlib_db_real_test.sa` |
| `stdlib/fortress_real.sa` | caller-invoked escaping, query/path checks, security-header strings and template generation; not automatic application protection or a WAF guarantee; the fixture pins HTML escaping, tag stripping, XSS/SQLi/traversal heuristics, path joining, the CSP header, salted password verification and CSRF tokens | `selfhost/stdlib_fortress_real_test.sa` |
| `stdlib/game_real.sa` | data-oriented ECS, physics/collision/pathfinding and save/load helpers; no realtime engine or multiplayer server; the fixture pins the entity record layout, Manhattan and squared distances, movement, clamped damage/heal, collision and inventory counts | `selfhost/stdlib_game_real_test.sa` |
| `stdlib/guardian_real.sa` | source-pattern scanning, escaping, header and state helpers; callers must apply them, so vulnerable code is not automatically made safe; the fixture pins escaping, quote doubling, parameter binding, traversal refusal, CSRF determinism and the request-scoped helpers | `selfhost/stdlib_guardian_real_test.sa` |
| `stdlib/hug.sa` | 103 `make` definitions in a multi-domain convenience module spanning math, text, data and utility helpers; the fixture pins number theory (gcd/lcm/factorial/fib/powmod/isqrt/primes/binomial), list and string helpers, binary search bounds and the edit distances | `selfhost/stdlib_hug_test.sa` |
| `stdlib/ibm_quantum_real.sa` | OpenQASM 3 strings, config validation, unauthenticated GET and intended-job payload helpers; does not perform authenticated IBM POST/header job submission; the fixture pins the IAM/base/jobs/backends URLs, the service-CRN header, the 44-character key check, JSON escaping and the OpenQASM 3.0 Bell program | `selfhost/stdlib_ibm_quantum_real_test.sa` |
| `stdlib/legal_pentest_real.sa` | consent/scope tokens, checklists, payload/report and local-file helpers for authorized testing; not legal or security certification; the fixture pins the digest pair, the CVSS severity mapping, line/field access and the ethics statement; consent tokens need files | `selfhost/stdlib_legal_pentest_real_test.sa` |
| `stdlib/media_real.sa` | media-shaped data structures, transforms/metadata plans, catalog/player state and local persistence; not FFmpeg/media-codec parity; the fixture pins the IMG/AUD/VID record layouts and their width/height/format/duration/sample-rate/fps accessors | `selfhost/stdlib_media_real_test.sa` |
| `stdlib/os_real.sa` | Linux `/proc` and `/etc` readers, file wrappers and optional GET calls; host/permission dependent; the fixture pins the file primitives (write/read/append/copy/move/exists/size/line count/temp files) against a scratch file; the `/proc` readers stay host-dependent and unpinned | `selfhost/stdlib_os_real_test.sa` |
| `stdlib/pentest_real.sa` | authorized-target GET/local-file reconnaissance, payload and report helpers; not an audited exploitation or brute-force framework; the fixture pins the digest pair, the severity classifier, the word list, the XSS payload list and the ethics statement | `selfhost/stdlib_pentest_real_test.sa` |
| `stdlib/pynuke.sa` | bounded arrays, simple table aggregates, HTML/JSON/string/file and GET wrappers; not NumPy/Pandas/Requests replacement coverage; the fixture pins array constructors, reductions, standard deviation, dot/matmul/transpose/eye/reshape/clip, JSON field access and the string helpers | `selfhost/stdlib_pynuke_test.sa` |
| `stdlib/quantum.sa` | bounded five-qubit state-vector simulator and circuit/QFT/Grover/VQE/QML calculations; simulation only; the fixture pins complex arithmetic, the (re, im) state layout, X/H/CNOT on both qubits, Bell probabilities, measurement, <Z> and fidelity | `selfhost/stdlib_quantum_test.sa` |
| `stdlib/spiderx.sa` | frontier, URL/robots parsing, extraction and crawl-state helpers; not Scrapy feature parity; the fixture pins URL splitting/canonicalisation, string helpers, tag stripping, title/attribute extraction, price parsing and the robots hint | `selfhost/stdlib_spiderx_test.sa` |
| `stdlib/spiderx_fetch.sa` | thin SpiderX layer over the bounded GET-only `http_get` builtin; inherits backend/URL limits; the fixture pins the offline failure paths (empty and malformed URLs give an empty body and status 0); live fetches stay out of the byte-exact pin | `selfhost/stdlib_spiderx_fetch_test.sa` |
| `stdlib/supreme_real.sa` | string/list-encoded models named after ownership, pointer, object and concurrency concepts; not those languages' compiler/runtime semantics; the fixture pins the bit operations, range/map/filter/reduce/zip/enumerate, Result/Option unwrapping and SIMD-style addition | `selfhost/stdlib_supreme_real_test.sa` |
| `stdlib/vector_real.sa` | numeric embeddings, cosine/L2 search, packed local persistence and GET chunk fetching; not a hosted vector database; the fixture pins the `sh_poly` embeddings (recomputed in Python), the cosine/L2 geometry and the packed document record | `selfhost/stdlib_vector_real_test.sa` |
| `stdlib/web_real.sa` | in-memory router/request/response/template/session helpers and local state; no HTTP socket server or production web-framework parity; the fixture pins percent-encoding, HTML escaping, trimming, the MIME table, form/cookie extraction, the router add/match pair and JSON field access | `selfhost/stdlib_web_real_test.sa` |

## Standalone and example-only modules

**Empty as of 2026-12-29.** The 41 modules that used to be listed here
(`adv_*` plus `ai_real`, `blockchain_real`, `crypto_real`, `data_analysis`,
`db_real`, `fortress_real`, `game_real`, `guardian_real`, `hug`,
`ibm_quantum_real`, `legal_pentest_real`, `media_real`, `os_real`,
`pentest_real`, `pynuke`, `quantum`, `spiderx`, `spiderx_fetch`,
`supreme_real`, `vector_real` and `web_real`) now each own a fixture that the
new `./sx target test-stdlib-standalone` gate builds with seed-min, gen2 and
native_aot and compares byte for byte, so they moved to the maintained table
above. The heading stays because `test-doc-claims` requires the three sections
to exist and to stay ordered; a future module that lands without a maintained
reference belongs here again with `—` or an `examples/` link in the third
column.

## Detailed module notes

The sections below retain the detailed API rules, limits and independently
computed oracle descriptions. Dated headings record when a contract landed;
where an old boundary was later reversed, the current table and
[STATUS](STATUS.md) govern. For the header-based CSV toolkit, also see
[DATA_TOOLKIT](DATA_TOOLKIT.md) and `examples/data_toolkit.sa`.

## December utility modules (R07 Stage 1)

The four December example-only modules were repaired and promoted together with
the extracted `sxcfg` facade; see [STDLIB_NEW_MODULES](STDLIB_NEW_MODULES.md)
for migration notes and oracle provenance. All five fixtures execute on
`seed-min`, `gen2`, `native_aot` and `sxc_native` through `test-stdlib-next`
(and the focused `test-stdlib-r07` target).

* `sxlog` has no process-global threshold. Pass the returned `event.logger` (or
  the logger returned by `sxlog_write`) to the next operation; the input value
  is persistent. Status 1 emits, 0 filters and -1 rejects. Formatting escapes
  backslash and control bytes before adding `[LEVEL] `, so messages cannot
  inject extra records; bytes >= 128 are preserved without a UTF-8 claim.
* `sxcfg` imports `csv.sa`, `csv_table.sa` and `ini.sa` first. It accepts only
  default-section members, refuses duplicate keys and sections, preserves
  member order on set/append, and distinguishes `sxcfg_has(empty) == 1` from an
  absent key. Its refusal string is `"!"`; `sxcfg_count` uses -1 for invalid.
* `sxretry` never sleeps and cannot invoke callbacks. Attempt budgets are
  integers 1..50 and delay ordinals 0..49. Invalid delays/totals return -1;
  plans return `[0]` on failure and `[1, delay...]` on success. Products cap at
  `max_ms` and sums at 9,007,199,254,740,991 without leaving the exact IEEE
  integer window. `sxretry_linear` is only the legacy clamp alias.
* `sxcli` maps user index 0 to runtime `arg(1)` because `arg_count()` includes
  the executable. `sxcli_diagnose(flags, options)` returns `[code, index]` for
  invalid specs, unknown options, missing values, flag `=value`, excess count
  and overlong tokens. First option occurrence wins; inline `--key=` is a
  present empty value, while `sxcli_opt_status` separates 0/1/2/-1. Values
  beginning with `-` use inline form, and every token after `--` is positional.
* `sxbn` pins all 100 spellings to Unicode CLDR `common/rbnf/bn.xml` commit
  `3d45043d9cb2a93992c9970b38285bf6800a6e0c` (`LICENSE-UNICODE`). Only exact
  integers 0..99 are supported; fractions and other values return `""` / 0.

## Unicode boundaries, bidi and collation (R07 Stage 2)

The four Unicode modules in the maintained table are first-party
implementations, not bindings to ICU or a host locale library. Their tables
come from Unicode 17.0.0 first-party payloads; local paths, upstream
commit/blob identities, byte sizes and SHA256 digests are recorded in
`selfhost/stdlib_r07_unicode_provenance.tsv` and covered by `LICENSE-UNICODE`.
The fixture files below hold **268 expectations** in total; their summary lines
also carry the much larger official-corpus counters.

**61 expectations** hold sentence segmentation: all **512 official rows** /
1,855 code points (zero failures; 454 UTF-8 string rows and 58 NUL-only
scalar rows), 20 compact differential cases, all 2,495 generated property
ranges and a 4,328-point class sweep, plus malformed, empty, NUL and cap
contracts.

| Fixture | Expectations | Coverage | Backends |
| --- | ---: | --- | --- |
| `selfhost/stdlib_usentence_test.sa` | 49 | complete official UAX #29 SB1–SB11/SB998 corpus, table re-derivation and boundary API | seed-min, gen2, sxc_native |
| `selfhost/stdlib_usentence_compact_test.sa` | 12 | independent UAX #29 oracle, boundary/cap/error contract | seed-min, gen2, native_aot, sxc_native |

**86 expectations** hold line breaking: all **19,338 official rows** / 60,487
code points (zero failures; 18,790 UTF-8 string rows and 548 NUL-only scalar
rows), 57 compact differential cases, independent reconstruction of 2,945 LB
ranges + 9 `@missing` ranges + 27 SA-CM + 11 PI + 10 PF + 36 CN-EP + 129 EAW
ranges, a 4,328-point class sweep and 12,436 table-edge probes, plus malformed,
empty and cap contracts.

| Fixture | Expectations | Coverage | Backends |
| --- | ---: | --- | --- |
| `selfhost/stdlib_uline_test.sa` | 71 | complete official UAX #14 LB1–LB31 corpus, table re-derivation and slicing API | seed-min, gen2, sxc_native |
| `selfhost/stdlib_uline_compact_test.sa` | 15 | independent UAX #14 context oracle, resolved classes and bounded APIs | seed-min, gen2, native_aot, sxc_native |

**46 expectations** hold bidirectional text: all 91,707 official
`BidiCharacterTest` character and string rows (zero failures) and all 770,241
invocations of 490,846 `BidiTest` class rows. Compact/depth controls cover 28
code points / 27 strings and 47 code points / 46 strings respectively, 5 L4
checks, 67 malformed inputs, 10 document paragraphs and 7 wrapped lines.
Independent table agreement covers 1,611 explicit + 23 `@missing` class
ranges, 128 bracket pairs, 114 mirrored ranges and 428 mirror mappings, plus a
4,328-point sweep and 8,657 range-edge probes.

| Fixture | Expectations | Coverage | Backends |
| --- | ---: | --- | --- |
| `selfhost/stdlib_ubidi_test.sa` | 10 | official BidiCharacterTest + BidiTest, character and UTF-8 string parity | seed-min, gen2, sxc_native |
| `selfhost/stdlib_ubidi_depth_test.sa` | 24 | X9 removals, isolates, brackets, mirrors, paragraph L1/L2 and full table agreement | seed-min, gen2, sxc_native |
| `selfhost/stdlib_ubidi_compact_test.sa` | 12 | independent UAX #9 oracle, malformed/L4/bounded public APIs | seed-min, gen2, native_aot, sxc_native |

**75 expectations** hold the Default Unicode Collation Element Table from both
complete official SHORT corpora, not a prefix or sample. NON_IGNORABLE checked
208,070 rows (208,069 comparisons, 4,346 canonical-equivalence ties, 208,035
string cases); SHIFTED checked 229,860 rows (229,859 comparisons, 4,396 ties,
229,825 string cases), each with zero ordering/noncanonical-tie/string/parse
failures. The 35 UTF-8 skips per file are exactly its 30 surrogate rows and 5
NUL-containing rows; numeric APIs still check every one. Depth acceptance
parses all 39,749 `allkeys` mappings (37,657 NFD-stable and 2,092
canonical-equivalent entries, 964 contractions, 45,860 CEs), all 40,575
UnicodeData rows and 40 First/Last range records, and verifies 117,600
implicit-weight cases, 13,585 NFD decompositions, 10,575 nonzero
combining-class cases and 11,172 Hangul syllables. Its four-backend companion
checks 440 keys, 88 CEs, 420 strings and 121 API checks.

| Fixture | Expectations | Coverage | Backends |
| --- | ---: | --- | --- |
| `selfhost/stdlib_uca_test.sa` | 39 | complete NON_IGNORABLE_SHORT and SHIFTED_SHORT ordering, key and string comparison | seed-min, gen2, sxc_native |
| `selfhost/stdlib_uca_depth_test.sa` | 27 | raw DUCET/UCD census, contractions, implicit weights, NFD/CCC/Hangul invariants | seed-min, gen2, sxc_native |
| `selfhost/stdlib_uca_compact_test.sa` | 9 | independent UTS #10 oracle across numeric domain, malformed/cap contracts and both alternates | seed-min, gen2, native_aot, sxc_native |

Official/depth fixtures run on `seed-min`, `gen2` and `sxc_native` (bounded
`native_aot` is deliberately not used for these large corpora); every compact
fixture runs on all four backends. Run `./tools/sxbuild target
test-stdlib-r07-unicode-compact` for the compact four-backend sweep, or
`test-stdlib-r07-unicode` for the complete Stage 2 gate. `ep_r07_stage2()` is
also called unconditionally by `test-stdlib-next`.

## Toolbox modules

```sayanox
use "stdlib/statistics.sa"
use "stdlib/text_search.sa"
use "stdlib/hex_text.sa"
use "stdlib/geometry.sa"
use "stdlib/ascii.sa"

hold readings = [1, 2, 3, 4]
show stats_mean(readings)                 // 2.5
show ts_replace("one one", "one", "1")  // 1 1
show hx_encode("Hi")                     // 4869
show geo_distance_squared(0, 0, 3, 4)   // 25
show ascii_identifier("name_1")           // 1
```

* Statistics use IEEE doubles. Empty aggregates and mismatched dot products
  return zero; `stats_variance` is population variance, not sample variance.
* Text search is byte-based, not Unicode-aware. Search accepts whole byte
  positions under 1e15 (negative positions clamp to zero); empty needles match
  at the requested position. Counting and replacing use non-overlapping
  matches, and an empty needle counts zero or leaves the string unchanged.
* Hex output is lowercase and input accepts either case. `hx_valid` rejects
  malformed, odd-length and NUL-containing decoded input; `hx_decode` returns
  an empty string on failure, so use `hx_valid` to distinguish failure from a
  valid empty string. This is a codec, not cryptography.
* Geometry normalizes rectangle bounds and includes edges for containment;
  `geo_overlap` returns interval overlap length, zero for touching/disjoint.
* ASCII helpers do not perform Unicode case folding. Bytes outside ASCII are
  unchanged by case conversion and rejected by identifier validation.

### Additional modules

```sayanox
use "stdlib/vector.sa"
use "stdlib/interval.sa"
use "stdlib/fields.sa"
use "stdlib/duration.sa"
use "stdlib/running.sa"

hold a = [1, 2, 3]
hold b = [4, 5, 6]
show vec_dot(a, b)                 // 32
show iv_contains(5, 1, 3)         // 1
show fields_get("red|blue", 124, 1) // blue
show dur_format(90061)            // 25:01:01
hold highs = run_prefix_max(a)
show highs[2]                     // 3
```

* Vector and running transforms create new numeric lists. Pairwise vector
  operations require equal lengths: list operations return an empty list on
  mismatch, scalar operations return zero. Callers can compare lengths first
  to distinguish a mismatch from a legitimate empty/zero result.
* Intervals are closed and normalize reversed bounds; touching intervals
  overlap with zero overlap length. `iv_lerp` is not clamped.
* Fields are byte-delimited, without CSV escaping or quoting. Delimiters must
  be integral bytes 1–255; empty and trailing fields are retained. An empty
  result from `fields_get` can mean either an empty or an absent field; use
  `fields_count` to distinguish them.
* Duration helpers accept non-negative integral seconds below 10^15, use
  elapsed rather than clock hours, and return zero or an empty string for
  invalid input. Use `dur_valid` to distinguish invalid input from zero.
* Running helpers produce prefix extrema or consecutive differences; empty
  inputs produce empty lists. All numeric operations use IEEE doubles.

`selfhost/stdlib_text.want` includes a hand-written toolbox oracle exercised by
`test-stdlib-next` on seed-min, gen2 and native_aot.

## Unicode text

`stdlib/utf8.sa` is the scalar-value layer the byte-oriented text modules never
had. It validates **strict RFC 3629** UTF-8 — overlong forms (`C0`/`C1` leads,
padded ASCII), UTF-16 surrogates (`ED A0`..`ED BF`) and anything above U+10FFFF
(`F4 90`.., `F5`..`FF` leads) are all refused, not merely "decoded leniently".

```sayanox
use "stdlib/utf8.sa"
use "stdlib/utext.sa"          // import utf8 first; utext names its functions

hold text = "নমস্কার world"
show len(text)                 // 22 -- bytes
show ut_len(text)              // 13 -- characters
show ut_take(text, 7)          // "নমস্কার" -- never half a sequence
show ut_truncate(text, 10, "…") // fits the suffix inside the width
show u8_valid("ok")            // 1
```

Navigation converts between the two coordinate systems explicitly:
`u8_byte_index(s, i)` maps a code-point index to a byte offset, `u8_at(s, i)`
reads the scalar at a code-point index, and `u8_decode_at(s, b)` reads the scalar
at a *byte* offset. `u8_next`/`u8_prev` walk boundaries. Malformed input is
refused with `-1` (counts) or `""` (text) rather than guessed at.

`u8_sanitize` repairs malformed text with the **Unicode maximal-subpart rule**:
one U+FFFD for the longest prefix that is either a valid partial sequence or a
single byte that cannot lead. A truncated `E0 A0` therefore becomes one
replacement character, while the surrogate `ED A0 80` becomes three, because
`ED`'s second byte is already illegal. This matches Python's
`bytes.decode("utf-8", errors="replace")`, which is what the frozen oracle used.

`ut_trim` uses the exact Unicode `White_Space` property, so NBSP (U+00A0), NEL
(U+0085) and IDEOGRAPHIC SPACE (U+3000) trim while ZWSP (U+200B) and BOM
(U+FEFF) do not.

**Deliberate limits, not oversights:**

* A "character" is one **code point**, not one grapheme cluster. `"e"` + U+0301
  counts as 2, `ut_reverse` separates them, and the flag 🇮 counts as 2 regional
  indicators. Use `stdlib/ugraph.sa` when the unit should be what a reader sees.
* `ut_lower`/`ut_upper` are **ASCII-only**. Full casing is locale- and
  context-sensitive (Turkish dotless i, Greek final sigma, German sharp s) and is
  not approximated; non-ASCII scalars pass through unchanged.
* No normalization (NFC/NFD): combining marks are not composed. Display width
  lives in `stdlib/uwidth.sa` and clustering in `stdlib/ugraph.sa`, not here.
* Strings are NUL-free like the other string codecs, so U+0000 is refused by
  `u8_encode`/`u8_from`; `u8_bytes`/`u8_from_bytes` are the byte-list escape hatch.

Two frozen fixtures (`selfhost/stdlib_utf8_test.sa`,
`selfhost/stdlib_utext_test.sa`) hold this to **1,445 output expectations**
(including their two closing sentinels) computed outside Sayanox from Python's UTF-8 codec
and the `White_Space` property, including randomized malformed-byte and
round-trip vectors. Both match byte-for-byte on seed-min, gen2 and native_aot
through `test-stdlib-next`. `examples/unicode.sa` is a runnable tour that shows a
byte slice producing invalid UTF-8 where a code-point slice does not.

## Grapheme clusters and display width

`stdlib/utext.sa` counts code points, which is the right unit for storage and the
wrong unit for a reader. Two modules extend that scalar layer:

```sayanox
use "stdlib/utf8.sa"
use "stdlib/uwidth.sa"          // import utf8 first; uwidth names its functions
use "stdlib/ugraph.sa"          // import utf8 and uwidth first, in that order

hold family = u8_from([128104, 8205, 128105, 8205, 128103])
show u8_len(family)             // 5 code points
show ug_count(family)           // 1 user-perceived character
show uw_str_width(family)       // 6 -- the code-point sum over-counts
show ug_width(family)           // 2 -- one glyph, two columns

hold conjunct = u8_from([2325, 2381, 2359])   // क + virama + ष
show ug_count(conjunct)         // 1, by GB9c
show ug_reverse(family)         // reversing never splits a cluster
```

`ug_breaks` returns byte offsets, always including `0` and `len(s)`, so
`len(ug_breaks(s)) == ug_count(s) + 1`. Every other cluster function is expressed
in those terms, which is why a slice can never cut a combining mark off its base
or leave half a flag behind.

**Which rules are implemented.** GB3 through GB999 of UAX #29, including the
Unicode 15.1 Indic conjunct rule GB9c (via the `InCB` property, so क्ष and ক্ত are
one cluster each), the emoji ZWJ rule GB11, and GB12/GB13 regional-indicator
pairing, so four indicators are two flags and three are a flag plus a loose
indicator. Hangul `LV`/`LVT` are computed from the syllable block arithmetic
instead of tabulated, which keeps 798 ranges out of the data.

**Which width rule is implemented.** A code point is 0 columns if it is `Mn`,
`Me` or `Cf` (combining marks, ZWJ, variation selectors, tag characters), 2 if
`East_Asian_Width` is `W` or `F`, and 1 otherwise. `Ambiguous` is 1: the wide
ambiguous setting of some East Asian terminals is a locale choice this module
does not guess at. Controls are 0 rather than -1, because a column count is for
layout, not a `wcwidth()` return code.

**Deliberate limits, not oversights:**

* `uw_str_width` sums code points. That is already right for a base plus marks,
  because marks are 0, but a family emoji is three wide emoji joined by ZWJ, so
  the sum is 6 where a terminal draws one 2-column glyph. `ug_width` measures one
  cluster at a time and is the function to use for emoji text.
* `uw_truncate` cuts on a code-point boundary, so it can leave a trailing ZWJ or
  drop a mark whose base survived. `ug_truncate` cuts on a cluster boundary and
  is the safe one for display.
* No normalization, no bidi reordering, no locale collation, and no
  `Emoji_Presentation` heuristic: width comes from the UCD properties alone, so
  a text-presentation emoji without VS16 still measures 2 if it is Wide.
* The tables are Unicode 17.0.0 and are not tailorable. There is no runtime
  override for ambiguous width or for a custom cluster rule.

**How this is verified.** The tables are generated from the Unicode 17.0.0 UCD
files themselves (`GraphemeBreakProperty.txt`, `emoji/emoji-data.txt`,
`DerivedCoreProperties.txt`, `DerivedEastAsianWidth.txt`,
`DerivedGeneralCategory.txt`), not from a host library. Three frozen fixtures hold
the behaviour to **5,523 expectations**:

| Fixture | Expectations | What it proves | Backends |
| --- | --- | --- | --- |
| `selfhost/stdlib_ugraph_test.sa` | 4,084 | all 766 cases of the official Unicode 17.0.0 `GraphemeBreakTest.txt` (read at run time from `selfhost/stdlib_ugraph_cases.txt`), a whole-range sweep of the class/`Extended_Pictographic`/`InCB` lookups, and the cluster API against an independent rule-regex reference | seed-min, gen2, sxc_native |
| `selfhost/stdlib_uwidth_test.sa` | 1,373 | a sweep of all 1,114,112 code points frozen as run-length transitions against the UCD read independently, plus the text API | seed-min, gen2, sxc_native |
| `selfhost/stdlib_unicode_compact_test.sa` | 66 | the same rule set small enough for the bounded profile | seed-min, gen2, native_aot, sxc_native |

The two large fixtures exceed `native_aot`'s bounded 64-slot profile by design, so
the compact companion exists to keep that backend covered. Their conformance
payload is a data file read at run time (`selfhost/stdlib_ugraph_cases.txt`),
not a source literal: moving those bytes out of the fixture made gen2 and
seed-min builds several times faster for identical output, which matters
because this gate runs inside the 90-minute acceptance job. All of it runs
through `test-stdlib-next`.

Two host-library traps are worth recording, because both were caught by
cross-checking rather than by reading code: the `regex` module reports
`East_Asian_Width=W` for *every* unassigned code point — a table built from it
gives two columns to 814,042 scalars that should not — and neither `regex`'s `\X`
nor `uniseg` passes the official 17.0.0 conformance file (16 and 9 failures). The
official test file is the oracle here; host libraries are cross-checks only.
`wcwidth` disagrees on a further ~4,500 scalars by convention (it treats spacing
marks and Hangul Jamo V/T as zero and soft hyphen as one); those are documented
convention differences, not defects, and none of them sets an expectation.

74 of the 766 official cases contain U+0000, which a Sayanox string cannot carry.
U+0001 is substituted in those cases: both are `Grapheme_Cluster_Break=Control`,
so rule coverage is unchanged. `examples/graphemes.sa` is a runnable tour.

## Word boundaries

A word is the unit above a grapheme cluster and it does not follow from spaces.
`stdlib/uword.sa` implements the UAX #29 word rules on the same property tables
the rest of the text layer uses:

```sayanox
use "stdlib/utf8.sa"
use "stdlib/uwidth.sa"          // import utf8 first; uwidth names its functions
use "stdlib/uword.sa"           // import utf8 and uwidth first, in that order

show uwb_count("don't stop")            // 3 -- "don't", " ", "stop"
show uwb_breaks("3.14")                 // 0 4 -- the decimal is one word
show uwb_take("don't stop", 2)          // "don't " -- first two words
show uwb_drop("don't stop", 2)          // "stop"
show uwb_word_end("don't stop", 0)      // 5, the byte end of word 0

hold flags = u8_from([127467, 127479, 127465, 127466])
show uwb_count(flags)                   // 2 -- WB15/16 pair up indicators
```

Boundaries are **byte** offsets, like `ug_breaks` and the rest of the text layer;
`uwb_breaks_cp` answers the same question for a code-point list. `Extend`,
`Format` and `ZWJ` never start a new word (WB4), and the rules on either side of a
boundary look past them instead of rewriting the text, so an accent or a ZWJ join
inside a word does not split it. Three things the standard leaves to tailoring are
documented limits rather than defects: Han ideographs are `Word_Break=Other`, so
unsegmented CJK gets a boundary between each character and a useful count needs
the dictionary-based tailoring UAX #29 describes but does not define; sentence
boundaries (the SB rules) and line breaking (UAX #14) are different algorithms and
are not modelled; and there is no locale tailoring. `examples/words.sa` is a
runnable tour.

**How this is verified.** Two frozen fixtures hold **94 expectations**:

| Fixture | Expectations | What it proves | Backends |
| --- | ---: | --- | --- |
| `selfhost/stdlib_uword_test.sa` | 67 | all **1,944 cases** of the official Unicode 17.0.0 `WordBreakTest.txt`, read at run time from `selfhost/stdlib_uword_cases.txt` and judged twice per case — over its code points and, unless it carries U+0000, over a string built from them — plus the generated tables compared element by element against `WordBreakProperty.txt` and `emoji/emoji-data.txt` and both lookups swept at every 257th scalar (4,328 points), the properties, the string API and the failure contract | seed-min, gen2, sxc_native |
| `selfhost/stdlib_uword_compact_test.sa` | 27 | one verbatim official case per rule (WB3 through WB999, including WB3c, WB3d, WB7a/b/c and WB15/16) so the same rule set runs small enough for the bounded profile | seed-min, gen2, native_aot, sxc_native |

`examples/words.sa` is the runnable tour described above; R01 checked its output
across gen2, `native_aot` and `sxc_native`.

## Unicode identifiers (UAX #31)

`stdlib/uident.sa` provides Unicode 17.0.0 `XID_Start` and `XID_Continue`
lookups and whole-string/list validation (`uid_*`). Import `stdlib/utf8.sa`
first; also import `stdlib/unorm.sa` before it when using `uid_valid_nfkc` or
`uid_same`, because textual imports do not deduplicate a diamond.

A single leading U+005F underscore is explicitly accepted. `uid_valid` checks
the XID properties and therefore agrees with CPython's `str.isidentifier`;
`uid_valid_nfkc` additionally requires the NFKC spelling requested by UAX #31.
`uid_same` compares after NFKC, not full case-folded identifier equivalence.
Malformed UTF-8, non-scalar list elements and input over 65,536 bytes are
refused. Pattern-syntax profiles and script restrictions are separate policy,
not guesses made by this module.

**How this is verified.** Two fixtures hold **3,092 expectations**:

| Fixture | Expectations | What it proves | Backends |
| --- | ---: | --- | --- |
| `selfhost/stdlib_uident_test.sa` | 3,058 | both XID properties swept over all 1,114,112 code points and frozen as run-length transitions, from `DerivedCoreProperties.txt` itself, plus the underscore rule, the property-only versus NFKC reading, the list API, non-scalars, malformed UTF-8 and the 64 KiB refusal; the identifier cases are cross-checked against CPython's `str.isidentifier` | seed-min, gen2, sxc_native |
| `selfhost/stdlib_uident_compact_test.sa` | 34 | the same rules small enough for the bounded profile | seed-min, gen2, native_aot, sxc_native |

## Normalization (NFC/NFD and NFKC/NFKD)

`stdlib/utext.sa` compares code points, so two strings that read the same can
still differ byte for byte. Normalization removes that difference:

```sayanox
use "stdlib/utf8.sa"
use "stdlib/unorm.sa"           // import utf8 first; unorm names its functions

hold precomposed = u8_from([233])              // e-acute as one code point
hold decomposed = u8_from([101, 769])          // e + combining acute
show string_eq(precomposed, decomposed)        // 0 -- different bytes
show un_equal(precomposed, decomposed)         // 1 -- the same text
show un_nfc(decomposed)                        // e-acute, composed
show un_nfd(precomposed)                       // e + combining acute

hold hangul = u8_from([44032])                 // one syllable
show un_equal(hangul, u8_from([4352, 4449]))   // 1 -- L + V compose to it

// The compatibility family folds what canonical form deliberately keeps.
hold ligature = u8_from([64257])               // the "fi" ligature
show un_compat_equal(ligature, "fi")           // 1 -- compatibility equivalent
show un_equal(ligature, "fi")                  // 0 -- NOT canonically equivalent
show un_nfkc(u8_from([65313]))                 // "A" -- fullwidth folded
show un_nfkd(u8_from([160]))                   // " " -- no-break space folded
```

**What the canonical forms guarantee.** NFD recursively applies every canonical
decomposition and then sorts each run of marks by combining class, keeping
equal classes in their original order, so ordering is stable instead of
arbitrary. NFC does the same and then recomposes: a mark composes with the
pending starter only when no intervening mark is a starter or has a combining
class greater than or equal to its own. The two properties that make a form
useful both hold and are tested: both are idempotent, and `un_equal(a, b) == 1`
exactly when `un_nfc(a)` and `un_nfc(b)` are the same bytes.

**Which characters are canonical equivalents.** Precomposed letters and their
base-plus-marks spellings, the Ohm sign and Greek omega, the Angstrom sign and
A-with-ring (`Å`), the Kelvin sign and `K`, and Hangul syllables and their
Jamo. Composition exclusions decompose but never recompose, so they survive NFC
as their decomposition (U+0344 stays `U+0308 U+0301`, U+2126 stays U+03A9) --
that is the UCD `Full_Composition_Exclusion` list, 1,120 code points in 73
ranges here.

**Deliberate limits, not oversights:**

* Two families, one engine. NFC/NFD use the canonical decompositions only; a
  compatibility character such as the `fi` ligature, superscript two or
  fullwidth A passes through NFC unchanged and `un_equal` says it differs from
  its compatibility spelling. NFKC/NFKD use the tagged mappings as well, so
  `un_nfkc` folds those to `fi`, `2` and `A` and `un_compat_equal` calls them
  equal. No case folding in either family -- `un_compat_equal` is not
  `un_nfkc_casefold`, and `uc_fold` from `stdlib/ucase.sa` is a separate step.
* No collation and no bidi reordering. The name is normalization only.
* The tables are Unicode 17.0.0 and are not tailorable; there is no override for
  a custom composition. Hangul is arithmetic, not tabulated, so the whole AC00
  block costs no table space.
* Failure contract matches the rest of the text layer: a text function returns
  `""` and a predicate `-1` for malformed or over-long input (`un_max_bytes()`
  is 65536, shared with `stdlib/utf8.sa`); a list function returns `[]` when any
  element is not a scalar. U+0000 is a valid scalar for the list API but cannot
  travel in a Sayanox string.

**How this is verified.** The tables are generated from `UnicodeData.txt`,
`DerivedNormalizationProps.txt` and `DerivedCoreProperties.txt` themselves, not
from a host library, and the normalization behaviour is held by **1,924 expectations**
in four fixtures:

| Fixture | Expectations | What it proves | Backends |
| --- | --- | --- | --- |
| `selfhost/stdlib_unorm_test.sa` | 1,321 | all **20,034 cases** of the official Unicode 17.0.0 `NormalizationTest.txt`, read at run time from `selfhost/stdlib_unorm_cases.txt`, plus the whole API against an independent Python reference that reproduces every column of those 20,034 rows first | seed-min, gen2, sxc_native |
| `selfhost/stdlib_unorm_compact_test.sa` | 120 | the same rule set small enough for the bounded profile | seed-min, gen2, native_aot, sxc_native |
| `selfhost/stdlib_nfkc_test.sa` | 401 | all **20,034 cases** of the same official file checked through **all four** columns, from two payloads read at run time, plus the compatibility table shape, the folding cases, the predicates, `un_compat_equal` and the failure contract | seed-min, gen2, sxc_native |
| `selfhost/stdlib_nfkc_compact_test.sa` | 82 | the compatibility rule set small enough for the bounded profile | seed-min, gen2, native_aot, sxc_native |

The conformance payload is a **588,057-byte data file read at run time**, not a
source literal: as a literal the same bytes turned a 4-second gen2 build into
minutes for no extra coverage. Four negative controls confirm the oracles bite:
disabling canonical ordering changes 4 expectations, disabling the blocked-mark
test 4, disabling Hangul composition 10, and cutting recursive decomposition
back to one step 6. The list API and the string API are cross-checked against
each other on every shape, so a defect has to survive both spellings to pass.
`examples/normalization.sa` shows the `string_eq` 0 versus `un_equal` 1 contrast,
mark reordering across combining classes, blocked composition, Hangul in both
directions, and compatibility text passing through untouched.

## Unicode casing

`stdlib/utext.sa` maps case for ASCII only, which is enough for identifiers and
wrong for text. `stdlib/ucase.sa` implements the Unicode default case
conversion: one code point may map to several, which is why `uc_upper` is a
string function built on a list function.

```sayanox
use "stdlib/utf8.sa"
use "stdlib/ucase.sa"            // import utf8 first; ucase names its functions

hold sharp_s = u8_from([223])                    // the German sharp s
show uc_upper(sharp_s)                           // SS    -- two code points
show uc_title(sharp_s)                           // Ss    -- one capital, one small
show uc_lower(sharp_s)                           // the sharp s itself
show uc_fold(sharp_s)                            // ss    -- folding, not lowering

hold ligature = u8_from([64257])                 // "fi"
show uc_upper(ligature)                          // FI    -- not the ligature

show uc_fold_equal(u8_from([83, 116, 114, 97, 223, 101]),
                   u8_from([83, 84, 82, 65, 83, 83, 69]))   // 1: Strasse == STRASSE
show uc_cased(97)                                // 1
show uc_case_ignorable(769)                      // 1: a combining acute
```

**The four operations, and why they are four.** `uc_lower` and `uc_upper` are
the mappings a reader expects; `uc_title` is the mapping of a single code point
in title position, so it is *not* `uc_upper` (the sharp s titles to `Ss` and
uppercases to `SS`) and it does *not* titlecase a sentence — every code point is
mapped on its own, with no word or sentence context. `uc_fold` is Unicode
default case folding, which is a different operation from lowercasing: a
sharp s is already lowercase, so `uc_lower("ß")` is unchanged; its uppercase
mapping expands to `SS`, while default case folding maps it to `ss`. Folding is what `uc_fold_equal` uses, and it is
idempotent, so a folded string is a stable comparison key: `"Straße"` and
`"STRASSE"` compare equal, `"Straße"` and `"Straße"` with a long s do too, and
`"ﬁ"` matches `fi`.

**What is deliberately not modelled.** The sixteen conditional `SpecialCasing`
entries need locale or context that a table alone cannot supply, so they are
excluded rather than guessed: no Turkish/Azeri dot rules (`uc_upper("i")` is
always `I`, `uc_lower("I")` is always `i`), no `Final_Sigma` (a word-final
capital sigma lowercases to the plain sigma, never the final form), no
Lithuanian or Dutch `ij` tailoring. There is no `NFKC_Casefold`: that named
Unicode transformation is not interchangeable with either `uc_fold` or NFKC
from `stdlib/unorm.sa` alone. Compose explicit folding and normalization only
when that simpler, separately specified contract is what the caller needs.
Language-sensitive sentence titlecasing, CLDR data and collation are also out
of scope.

**Failure contract.** The same as the rest of the text layer: a text function
returns `""` and a predicate `-1` for malformed or over-long input
(`uc_max_bytes()` is 65536, shared with `stdlib/utf8.sa`); a list function
returns `[]` when any element is not a scalar. A Sayanox string is a C string,
so U+0000 can travel in a list but never in a string — which means the malformed
`-1` branches of the string functions are defensive: the codec helpers refuse to
build malformed bytes in the first place.

**How this is verified.** The tables are generated from `UnicodeData.txt`,
`SpecialCasing.txt` and `CaseFolding.txt` themselves, not from a host library,
and the independent Python reference is cross-checked against CPython's own
tables on every `SpecialCasing` entry (206 mapping directions) and every fold
(1,530) before any expectation is frozen — which is exactly how a wrong column
order in the parser was caught, because `SpecialCasing.txt` writes
`lower; title; upper` while `UnicodeData.txt` writes `upper; lower; title`.
**4,241 expectations** in two fixtures hold the behaviour:

| Fixture | Expectations | What it proves | Backends |
| --- | --- | --- | --- |
| `selfhost/stdlib_ucase_test.sa` | 4,184 | one row per simple-casing group read back out of the module's own compressed table (1,368), every case fold (1,585), every `SpecialCasing` direction (309), every `uc_is_special` answer (103), the shape of all four packed tables, the property and invariant sweeps, and the failure contract | seed-min, gen2, sxc_native |
| `selfhost/stdlib_ucase_compact_test.sa` | 57 | the same rule set small enough for the bounded profile | seed-min, gen2, native_aot, sxc_native |

The depth fixture exceeds `native_aot`'s bounded 64-slot profile, so the compact
companion exists to keep that backend covered; the other three run the full one.
The fixture is written in the generator-shaped subset the `seed-min` profile
accepts — list literals are built from plain numeric names and hexadecimal is
written in decimal — because the three-way parity is worth more than the nicer
spelling. `examples/casing.sa` is a runnable tour and agrees on gen2, `native_aot`
and `sxc_native`.

## Library pack

The library pack adds ten bounded, persistent helpers: `set`, `heap`,
`intmath`, `graph`, `text_metric`, `text_wrap`, `base32`, `net`, `template`
and `money`. Import dependencies explicitly: `result.sa` before `intmath.sa`,
`map.sa` before `template.sa`, and `decimal.sa` before `money.sa`.
`examples/library_pack.sa` is a runnable tour.

* Sets and heaps are numeric and persistent: operations return new lists, and
  the empty list is both a valid empty container and the usual refusal marker.
  Use `set_valid` / `heap_valid` when that distinction matters. Heaps are
  min-heaps; store negated priorities for a max-heap.
* `intmath` returns `res_ok` / `res_err` lists and refuses outside the exact
  ±9007199254740991 window. Division/modulo truncate toward zero; the remainder
  carries the dividend's sign. Error codes are 1 invalid argument, 2 overflow,
  3 divide-by-zero, 4 bad base, 5 negative where nonnegative is required.
* `graph` is an in-memory small-tool graph, not a database: at most 64 nodes and
  4096 edges, nonnegative integer weights, and algorithm results shaped as
  `[1, values...]` or `[0]`. Unreachable distances are -1.
* Text metrics and wrapping are byte-oriented, not Unicode grapheme-aware. For
  text that may contain non-ASCII, `stdlib/utf8.sa` and `stdlib/utext.sa` provide
  the code-point layer and `stdlib/ugraph.sa` / `stdlib/uwidth.sa` the cluster and
  column layers; `tw_*` itself still counts bytes.
  `base32` is RFC 4648 with canonical padding/pad-bit checks; the string API is
  NUL-free like the other string codecs, while the byte-list API handles NUL.
* `net` validates and computes IPv4/CIDR/hostname facts and also exposes the
  bounded literal-IPv4 TCP/UDP API documented in [Public IPv4 socket API](#public-ipv4-socket-api-r07-stage-4-2026-12-12).
  Its address-helper oracle runs on gen2/native_aot; the process-backed socket
  surface is not supported by seed-min. `template` substitutes once and never
  rescans inserted values. `money` keeps amounts as exact decimal strings and
  allocates by largest remainder so the parts sum back to the total.

Nine frozen fixtures (`set`, `heap`, `graph`, `intmath`, `text`, `base32`,
`net`, `template`, `money`) carry **1,617 `show` assertions** including their
nine closing sentinels. Multiline wrapped-text values make their paired `.want`
files **1,662 oracle lines** in total. Those expectations were computed outside Sayanox with Python's
`ipaddress`, `base64` and `Decimal`, then pinned in the paired `.want` files; the
library-pack generator was retired, so the `.want` bytes—not a runtime
regenerator—are these cases' oracle. The separately documented R07 Python
support files do not regenerate this library-pack fixture. The split keeps each fixture inside the bounded native_aot limits.
`test-stdlib-next` runs the eight portable fixtures on seed-min, gen2 and
native_aot; the `net` address-helper fixture runs on gen2 and native_aot because
`net.sa` now contains process-backed socket calls that seed-min does not support.
Real socket operations are separately gated on gen2 and full-native by R07 Stage 4.

## AI and machine-learning primitives

`stdlib/ai.sa` provides a small, deterministic numeric foundation for ML, not
an LLM, an automatic differentiation framework, or a GPU runtime. Lists contain
numbers (IEEE doubles); matrices are flattened **row-major**. A linear model
has one weight per feature followed by a bias. For example:

```sayanox
use "stdlib/ai.sa"
hold inputs = [0, 1]        // two rows, one feature
hold targets = [1, 3]
hold initial = [0, 0]       // weight, bias
hold model = ai_linear_fit(inputs, targets, initial, 0.1, 100)
hold predictions = ai_predict(inputs, model)
show ai_mse(predictions, targets) < 0.001  // 1
```

The complete runnable example is `examples/ai_linear.sa`. API overview:

* `ai_is_integer`, `ai_matrix_valid`, `ai_model_valid` validate dimensions;
  `ai_dot`, `ai_argmax`, `ai_relu`/`ai_relu_list` and `ai_threshold` are
  basic inference utilities. `ai_argmax` returns the first maximum or -1.
* `ai_linear` predicts one row; `ai_predict` predicts a flat matrix.
  `ai_linear_step` performs one full-batch gradient step on mean squared
  error; `ai_linear_fit` repeats it at most 10,000 times. Both use fresh
  models, never mutate inputs, and return `[]` on invalid shape, empty
  training data, or non-positive learning rate. Zero steps returns a copy.
* `ai_mse`, `ai_mae`, and exact-label `ai_accuracy` return zero for empty or
  mismatched inputs, so validate lengths before interpreting the result.
* `ai_sigmoid`, `ai_sigmoid_list`, and `ai_softmax` provide activation
  functions. `ai_exp` is a dependency-free approximation: it clamps its input
  to [-30, 30], applies a degree-16 Taylor expansion after range reduction,
  and squares five times. Softmax subtracts the maximum logit before applying
  it; differences below -30 are floored, so tiny probabilities are approximate.
* `ai_logistic_predict`, `ai_logistic_step`, and `ai_logistic_fit` provide
  binary logistic inference and full-batch gradient training with labels 0/1,
  the same model layout and limits as linear training, and no regularization.
  Sigmoid saturation makes the computed gradient an approximation at extreme
  logits. `ai_binary_loss_valid` validates probabilities and labels;
  `ai_binary_loss` computes mean cross-entropy with approximate logarithms
  and clamps endpoint probabilities to [1e-12, 1-1e-12]. Invalid or empty
  inputs return zero, so check validity first. See `examples/ai_logistic.sa`.
* `ai_dense` performs one affine layer with output-major flat weights and one
  bias per output. Compose it with `ai_relu_list` for inference. It does not
  train this layer directly.
* `ai_nn_shape_valid`, `ai_nn_predict`, `ai_nn_step` and `ai_nn_fit` implement
  a **one-hidden-layer binary classifier**: hidden ReLU and a sigmoid output,
  trained by full-batch cross-entropy backpropagation. For C input features
  and H hidden units, the flat model contains H*C hidden-major input weights,
  H hidden biases, H output weights, then one output bias. C and H are each
  limited to 1–64; the training feature count is inferred from the data and
  label lengths. Training requires binary labels, nonempty data, a positive
  rate and 0–10,000 integer steps. Invalid input returns `[]`; zero steps
  copies the model. ReLU has derivative zero at exactly zero. Initialize
  hidden units asymmetrically to avoid identical units; all-zero initialization
  can prevent learning. The example `examples/ai_neural.sa` trains XOR.
* `ai_standardize` applies supplied means and nonzero scales to each feature;
  fit preprocessing parameters on training data and reuse them during
  inference. `ai_nearest` returns the first nearest row by squared Euclidean
  distance, or -1 on invalid/empty data.

List-returning operations return `[]` on shape errors, which is also a valid
empty result in some cases. Validate inputs explicitly when that distinction
matters. Callers must provide finite values; floating-point overflow and NaN
are not detected. Gradient descent is sensitive to data scale and learning
rate and is not guaranteed to converge. This is a small-data, CPU-only
implementation, with no model persistence, autodifferentiation, GPU, or pretrained model. Its checked-in hand-computed oracle tests linear, logistic and neural training,
including one analytically checked backprop step and XOR, shape refusals,
metrics, ties, standardization and dense inference on seed-min, gen2 and
`native_aot` via `test-stdlib-next`.

## CSV documents and tables

`stdlib/csv_table.sa` builds on `stdlib/csv.sa` for complete multi-row CSV
rather than single records. Import the row module before the table module:

```sayanox
use "stdlib/csv.sa"
use "stdlib/csv_table.sa"
hold table = ct_parse("name,role\r\nAda,engineer\r\nMina,designer\r\n")
hold engineers = ct_filter_eq(table, 1, "engineer", 1)
show ct_cell(engineers, 1, 0)  // Ada
```

* `ct_parse` accepts LF and CRLF record separators, with commas, doubled
  quotes and CR/LF inside quoted fields. Bare CR outside quotes, unclosed
  quotes, quotes in unquoted fields and text after a closing quote are refused.
  Rows may have different widths. Empty input has zero rows; a blank line is
  one empty field; a final record separator adds no extra row.
* Tables are opaque packed strings containing the existing packed-row format.
  `ct_valid` validates both levels even for malformed caller-supplied data.
  `ct_row_count` and `ct_columns` return -1 for invalid/missing data;
  `ct_row` and `ct_cell` return an empty string for missing data, so use the
  counts to distinguish a missing cell from an empty one.
* `ct_append` and `ct_set` return new tables; `ct_header_index` finds the first
  exact header match. `ct_filter_eq` can preserve the header and skips rows
  missing the selected column. `ct_select` projects an ordered list of column
  indexes, allowing duplicates but refusing a missing column in any row.
  Invalid updates return `!`, which `ct_valid` rejects.
* `ct_write` emits CRLF separators and quotes fields as needed. A final empty
  record is terminated so parse/write preserves it; the single literal `!`
  is quoted to reserve the error marker. An invalid table or output over the
  byte cap returns `!`.

Inputs and packed/output strings are capped at 262144 bytes, with at most
1024 rows and 1024 fields per row. This is an in-memory implementation, not a
streaming parser; repeated packed-string construction and lookups can be
costly for large tables. Strings are byte strings, not Unicode-aware text.
Boundary, malformed-frame and parse/write round-trip tests are checked across
seed-min, gen2 and native_aot via `test-stdlib-next`. See `examples/csv_table.sa`.

### Incremental CSV records

Import `stdlib/csv.sa` before `stdlib/csv_stream.sa`. `cs_feed(state, chunk)` and
`cs_feed_d(state, chunk, delim)` retain only an unfinished record and return a
status byte plus packed leftover state and completed rows; `cs_status`,
`cs_state` and `cs_rows` unpack that result, and `cs_flush` finishes input.
Quoted CRLF and doubled quotes may cross chunk boundaries. An unterminated
quote is refused, and a record beyond `cs_max_bytes()` (65,536 bytes) is refused
rather than buffered without bound. Each feed rescans the pending record, so
the memory bound does not imply constant amortized time for tiny chunks.

Two frozen fixtures hold **116 expectations**:

| Fixture | Expectations | What it proves | Backends |
| --- | ---: | --- | --- |
| `selfhost/stdlib_csv_stream_test.sa` | 96 | one document fed at 1, 2, 3, 5, 7, 13, 64 and whole-byte chunks must produce identical rows, checked against Python's own `csv` module over the same bytes, plus quoted CRLF across chunk boundaries, an unterminated quote, a stray quote, an invalid delimiter, the 64 KiB record cap and the writer round trip | seed-min, gen2, sxc_native |
| `selfhost/stdlib_csv_stream_compact_test.sa` | 20 | the same streaming rules small enough for the bounded profile | seed-min, gen2, native_aot, sxc_native |

### CSV dialects (TSV, semicolon, pipe)

The comma API is the default dialect. Every separator-sensitive operation also
has a `_d` variant that takes the **delimiter byte**, so one codec reads and
writes TSV, semicolon and pipe files with identical RFC 4180 quoting rules:

| Function | Default form |
| --- | --- |
| `csv_parse_row_d(line, delim)` | `csv_parse_row(line)` |
| `csv_is_valid_row_d(line, delim)` | `csv_is_valid_row(line)` |
| `csv_write_row_d(packed, delim)` | `csv_write_row(packed)` |
| `csv_needs_quote_d(s, delim)` | `csv_needs_quote(s)` |
| `ct_parse_d(doc, delim)` | `ct_parse(doc)` |
| `ct_write_d(table, delim)` | `ct_write(table)` |

`csv_delim_ok(delim)` accepts **TAB (9)** or a printable ASCII byte in 33..126
other than the double quote (34). Common values: comma 44, semicolon 59, pipe
124. The quote byte cannot separate fields, CR/LF are the record terminators,
and space (32) is refused because leading/trailing spaces are significant field
data in this codec. An unsupported delimiter makes the `_d` readers return the
`!` error marker and the `_d` writers return `""`.

Quoting is decided **per dialect**: a field containing the active delimiter, a
double quote, CR or LF is quoted and its quotes doubled. A comma is ordinary
data in a TSV file, and a tab is ordinary data in a comma file:

```sayanox
use "stdlib/csv.sa"
use "stdlib/csv_table.sa"
hold tsv = "name\tnote\r\nwidget\tred, large\r\n"
hold table = ct_parse_d(tsv, 9)
show ct_cell(table, 1, 1)      // red, large
show ct_write_d(table, 44)     // name,note\r\nwidget,"red, large"
show ct_write_d(table, 59)     // name;note\r\nwidget;red, large
```

The packed table format is delimiter-independent, so a table parsed from one
dialect can be written in another and all cells survive. Record separators,
caps, refusals and the `!` marker behave exactly as in the comma dialect.

One documented divergence from Python's `csv` module: for a row whose only
field is empty this codec writes the empty string, while Python writes `""`.
Both forms parse back to one empty field here.

`selfhost/stdlib_csv_dialect_test.sa` pins **473 checks** plus its closing
sentinel (**528 output lines**, because some displayed rows contain newlines)
against Python's own `csv` module — an implementation independent of this codec — over comma, TAB,
semicolon and pipe, including randomized fields containing separators, quotes,
CR/LF and UTF-8 bytes, malformed-row refusals, refused delimiters and
document round trips. It runs on seed-min, gen2 and native_aot through
`test-stdlib-next`. See `examples/csv_dialect.sa`.

### CSV table queries

`stdlib/csv_query.sa` adds relational-style operations. Import `csv.sa`,
`csv_table.sa` and `decimal.sa` before it; see `examples/csv_query.sa`.

* `cq_join(left, right, left_col, right_col, keep_header)` is a stable inner
  join on exact byte-string keys, emitting all left fields followed by all
  right fields. Duplicate keys produce all matches in left-major/right-major
  order. Missing join keys in data rows are skipped. With `keep_header = 1`,
  both headers must exist and contain their join columns.
* `cq_distinct(table, col, keep_header)` retains the first row per exact key.
  `cq_sort(table, col, descending, keep_header)` performs stable bytewise
  lexical sorting; this is neither numeric nor locale/Unicode collation. Both
  reject data rows missing the selected column.
* `cq_sum` and `cq_mean` aggregate string-encoded decimals without double
  conversion. Mean accepts a precision and uses nearest/ties-away-from-zero
  rounding. Sum of an empty data set is `0`; mean of one is invalid.
  `cq_group_sum(table, key_col, value_col, keep_header)` returns two columns
  in first-seen key order. Its header, when requested, uses the original
  column names. Missing cells, invalid decimal values, sums beyond 256 digits
  and invalid flags are refused rather than silently skipped. `cq_sum` and
  `cq_mean` signal errors with the empty string; table operations return `!`.

All `keep_header`, `skip_header` and `descending` flags are 0 or 1. Join and
group results obey the 1024-row, 1024-field and 262144-byte table caps. These
are bounded in-memory operations; join, distinct, grouping and sorting can be
quadratic or worse due to packed-string scans and should be used for small
tables. They do not implement SQL or streaming. Tests exercise ordering, ties,
ragged rows, invalid input, join expansion limits, exact large values and
rounding on seed-min, gen2 and native_aot via `test-stdlib-next`.

## Relational store

`stdlib/store.sa` is the database module: an in-memory relational store with
insert, filtered update and delete, projection, sorting and predicates. It is
independent of the CSV modules -- it does not parse CSV -- but it exchanges data
with them through the same packed row form and can be written to a file as a
single frame.

```sayanox
use "stdlib/store.sa"
hold staff = db_insert(db_new(3), "1,Ada,36")
staff = db_insert(staff, "2,Mina,41")
hold older = db_where_n(staff, "2:>:38")
show db_hits(older)                        // 1
show db_get(staff, db_hit(older), 1)       // Mina
show db_rows(db_update(older, 2, "42"))    // 1,Ada,36 then 2,Mina,42
```

* A table is one flat string: a row count, a column count and the cells in
  row-major order, separated by `chr(31)`. `db_new(cols)` fixes the shape, so an
  empty table still knows its column count, and `db_insert` refuses a row with
  the wrong arity, an empty row, or a cell containing a separator byte, a newline,
  a tab or a comma. Those refusals are what make every later scan unambiguous.
* A query is `column:operator:value`. `=` and `!=` compare stored bytes, which
  keeps identifiers exact; `<`, `<=`, `>` and `>=` compare numerically when both
  sides are decimal numbers and bytewise otherwise, so `"9"` sorts below `"10"`
  while names still sort by byte. `has`, `^` and `$` are byte-exact substring,
  prefix and suffix tests -- there is no case folding and no Unicode awareness.
* A value may start with `~` to name an arithmetic expression over the matching
  row's own cells (`a` is its first cell, `b` its second): `2:>:~a+30` selects
  rows whose third cell exceeds their first cell plus 30. Exactly one operator and
  two operands are supported; a chained expression such as `~a+1+1` is refused
  rather than given an invented precedence.
* `db_where` selects the first matching row and `db_where_n` selects all of them.
  The selection lives in the returned state (table, then `chr(30)`, then a
  comma-separated row list, then `chr(30)`, then the sort column), so a filtered
  result feeds straight back into `db_update`, `db_delete` or `db_project`. An
  empty selection is a refusal, never a whole-table write: `db_update` and
  `db_delete` on an unselected table return `""`.
* `db_sort` returns a new table in ascending stable order and clears the
  selection. `db_project` returns a new table with the listed column indexes in
  the listed order, so a repeated index duplicates a column.
* `db_rows` and `db_from_rows` convert to and from the `a,b,c` line per row form
  used by `stdlib/csv_table.sa`; `db_table_frame` and `db_frame` produce strings
  for `write_file`, and `db_frame_table` reads either back.

Bounds are explicit and refusals are empty strings, so checking `len(x) == 0`
is always safe: 64 columns, 4096 rows, 1024 bytes per cell, 8 selected rows (a
ninth match refuses the query) and 128 rows for a sort, which is a stable
insertion sort over string-encoded rows. Malformed queries, unknown operators
and impossible column indexes are refused rather than answered wrongly; the
fixture's 23 refusal lines pin each one.

There is no persistence engine, no transactions, no built-in secondary index
(`store_index.sa` below supplies derived snapshots), no wire protocol and no SQL parser: this is a bounded in-memory store for small
datasets, and every operation rebuilds a string. The fixture `selfhost/stdlib_store_test.sa` (**103 `show` statements**) is
compared byte for byte against `selfhost/stdlib_store.want` (**150 output lines**;
 multiline packed-row displays account for the difference), an oracle
computed by an independent Python implementation, on seed-min, gen2 and native_aot via `test-stdlib-store`.

## Derived indexes

`stdlib/store_index.sa` builds indexes over a `stdlib/store.sa` table. Import
`store.sa` first.

```sayanox
use "stdlib/store.sa"
use "stdlib/store_index.sa"
hold staff = db_insert(db_new(3), "1,Ada,36")
staff = db_insert(staff, "2,Mina,41")
staff = db_insert(staff, "3,Ada,29")
hold by_name = ix_hash_build(staff, 1)
show ix_rows_for(by_name, staff, "Ada")      // 0,2
hold by_age = ix_ordered_build(staff, 2)
show ix_range(by_age, staff, ">=", "36")     // 0,1  (key order, not table order)
show ix_key_at(by_age, 0)                    // 29
```

* `ix_hash_build(table, col)` keeps one entry per distinct key with the rows
  holding it, in first-seen order: `ix_lookup` returns the first such row, and
  `ix_rows_for`/`ix_count_key` return all of them and their count. Keys repeat
  freely, which is why a key maps to a row list rather than to a single row.
* `ix_ordered_build(table, col)` keeps every row in ascending key order.
  `ix_range(index, table, op, value)` binary-searches it for `=`, `>`, `>=`,
  `<` and `<=`, and `ix_between(index, table, lo, hi)` answers an inclusive
  range. Rows come back in **key order**, which is not the order `db_where_n`
  reports; `parity.*` lines in the fixture pin the sets and the bounds both.
* Ordering uses the store's own rule (numeric when both sides are numbers,
  bytewise otherwise), so `"9"` orders below `"10"` and `"A"` before `"a"`. An
  index and a scan therefore never disagree about what "greater" means.
* An index is a **snapshot**: it records the table's row count, column count and
  a folded byte sum. `ix_stale(index, table)` reports a mutation and
  `ix_valid` is its inverse; every lookup, count and range on a stale index
  returns `""` rather than a row number that no longer means anything. Rebuild
  after a mutation instead of trusting the old index.
* Bounds are the store's bounds plus an index-specific cap of 128 distinct keys
  (hash) and 128 rows (ordered), because past that the bookkeeping costs more
  than the scan it replaces. Keys may hold any byte except `chr(28)`-`chr(31)`;
  an empty key is a legitimate entry for a NULL cell.
* This is not a durable database index: there is no B-tree, no page layout, no
  incremental maintenance, and no concurrency. Every build is a full pass, so it
  pays off when one index answers many queries.

`selfhost/stdlib_store_index.want` (89 lines) is an independently computed
Python-reference oracle. `test-stdlib-store` compares it byte for byte with
`selfhost/stdlib_store_index_test.sa` on seed-min, gen2 and native_aot.

## Joins, grouping and set operations

`stdlib/store_rel.sa` answers the questions that need two tables or a grouping
pass. Import `store.sa` first; `store_index.sa` is independent of it.

```sayanox
use "stdlib/store.sa"
use "stdlib/store_rel.sa"
hold staff = db_insert(db_new(3), "1,Ada,10")
staff = db_insert(staff, "4,Ravi,10")
hold dept = db_insert(db_new(2), "10,eng")
show db_rows(sr_join(staff, 2, dept, 0))       // 1,Ada,10,10,eng then 4,Ravi,10,10,eng
show db_rows(sr_left_join(staff, 2, dept, 0))  // adds an unmatched row when there is one
hold sales = db_insert(db_new(3), "eng,Ada,10")
sales = db_insert(sales, "eng,Mina,20")
show db_rows(sr_group_sum(sales, 0, 2))        // eng,30
show db_rows(sr_group_avg(sales, 0, 2))        // eng,15,0,2
```

* **Keys match on exact bytes.** `"42"` and `"042"` are different keys even though
  the store's ordering predicates call them numerically equal: matching is
  equality, and equality here is byte equality. A NULL key (empty cell) matches
  only another NULL key.
* **`sr_join`** emits all left cells then all right cells, one row per matching
  pair, left-major then right-major. **`sr_left_join`** emits an all-NULL right
  half for an unmatched left row, so the output width never varies and a fixed
  column list stays valid.
* **Aggregates** report groups in first-seen key order. `sr_group_avg` returns
  four columns — key, quotient, remainder and count — because the average is integer
  division and hiding the truncation would be a lie. `sr_group_min`/`sr_group_max`
  seed from the first non-NULL value, so an all-NULL group reports NULL rather
  than 0, while `sr_group_sum` treats NULL as 0 and keeps the group.
* **An aggregate over text is refused**, not evaluated: summing names would
  silently add zeros. The whole call returns `""`.
* **Set operations keep duplicates**: `sr_union` is concatenation, `sr_intersect`
  and `sr_except` are the `ALL` variants that keep left-side duplicates, and
  `sr_distinct_rows` removes whole-row duplicates in first-seen order.
  `sr_same_rows` compares two tables ignoring order and duplicates.
* **Frames and states both work.** Every function accepts what `db_insert` returns
  (a state) and what `db_table_frame` returns (a bare frame); the fixture pins
  that both give the same answer, so a caller never has to remember which one it
  is holding.
* A join result is capped at 4096 rows, so a cartesian product of two wide tables
  is refused rather than materialised; 64 x 64 is inside the cap and produces
  every pair.

`selfhost/stdlib_store_rel.want` (104 lines) is a third independently computed
Python-reference oracle. `test-stdlib-store` compares it byte for byte with
`selfhost/stdlib_store_rel_test.sa` on seed-min, gen2 and native_aot.

## Mature exact decimals

`stdlib/decimal.sa` is a complete exact-decimal arithmetic surface over canonical
strings (optional `-`, digits, optional `.digits`; no exponent; up to 256
significant digits). It never converts a decimal to a language `num`, so it is
exact where IEEE doubles are not — the right tool for money, ledgers and
fixed-point scientific work. Every operation returns the canonical string, or
`""` on invalid input / overflow / division by zero.

Arithmetic and rounding:

* `dec_add`, `dec_sub`, `dec_mul` — exact; result above 256 digits gives `""`.
* `dec_div(a, b, places)` — rounded to `places` fractional digits, nearest with
  ties away from zero; `places` is an integer 0..255.
* `dec_round(s, places)` — same rounding, canonical (unpadded) output.
* `dec_mod(a, b)` — remainder of truncated division, carrying the dividend's
  sign, so `a == dec_add(dec_mul(dec_trunc(a/b), b), dec_mod(a, b))`.
* `dec_pow(base, exp)` — exact integer power by repeated squaring; `exp` is an
  integer 0..4096; any intermediate/final overflow gives `""`.

Sign, magnitude and ordering:

* `dec_abs`, `dec_negate`, `dec_sign` (`-1`/`0`/`1`, or `2` on invalid input).
* `dec_is_zero`, `dec_is_negative`, `dec_is_integer`.
* `dec_compare` (`-1`/`0`/`1`, or `2` on invalid) and the predicates `dec_eq`,
  `dec_lt`, `dec_le`, `dec_gt`, `dec_ge` (each `1`/`0`; an invalid operand makes
  every predicate `0` — use `dec_compare` to detect the invalid case).
* `dec_min`, `dec_max` — the smaller/larger canonical operand.

Integer rounding and display:

* `dec_trunc` (toward zero), `dec_floor` (toward −∞), `dec_ceil` (toward +∞).
* `dec_to_fixed(s, places)` — round then pad to **exactly** `places` fractional
  digits, e.g. `dec_to_fixed("2", 3)` → `2.000`, `dec_to_fixed("-1.5", 2)` →
  `-1.50`. This is the money/display form; `dec_round` stays unpadded.

```sayanox
use "stdlib/decimal.sa"
show dec_mul("3", "19.99")            // 59.97
show dec_to_fixed("74.660025", 2)     // 74.66
show dec_mod("-7", "3")               // -1
show dec_pow("1.5", 3)                // 3.375
show dec_max("-3.5", "2")             // 2
```

Irrational/transcendental operations (`sqrt`, `log`, `exp`) are intentionally out
of scope: they do not fit the exact terminating-decimal contract. The mature
surface is pinned by `selfhost/stdlib_decimal_mature_test.sa` (**201 checks** plus its closing
sentinel, **202 output lines**) against an independent Python-`Fraction` oracle on seed-min, gen2 and native_aot through
`test-stdlib-next`; `examples/decimal_money.sa` shows an invoice that splits to
the exact cent.

## Exact decimals in JSON

`stdlib/json_decimal.sa` composes `json_deep.sa` with `decimal.sa` to update
existing JSON numeric values without conversion through `jd_num` or IEEE
floating-point numbers. Import both dependencies before the module:

```sayanox
use "stdlib/json_deep.sa"
use "stdlib/decimal.sa"
use "stdlib/json_decimal.sa"
hold doc = "{\"id\":9007199254740993,\"price\":0.1}"
show jdec_add(doc, "price", "0.2")
// {"id":9007199254740993,"price":0.3}
```

`jdec_read` returns the canonical exact decimal string. `jdec_set`, `jdec_add`,
`jdec_sub`, `jdec_mul`, `jdec_div` and `jdec_round` return updated JSON while
preserving all bytes outside the target. Every operation validates the full
JSON document and requires an existing number at the dotted raw-key/array-index
path; duplicate keys follow the reader's first-match rule. Empty string means
failure, including malformed JSON, absent or nonnumeric paths, invalid or
overflowing decimal operands and division by zero. Decimal numbers with JSON
exponent notation are valid JSON but **not supported** by this decimal
representation and are refused; normal `jd_num` still uses IEEE doubles.
Division and rounding follow `decimal.sa`'s nearest, ties-away-from-zero rule.
The existing 256-digit decimal limit applies. The boundary oracle exercises
large integers, precision, whitespace preservation, duplicate keys, failure
cases and rounding on seed-min, gen2 and native_aot via `test-stdlib-next`. See
`examples/json_exact_decimal.sa`.

## LLM inference building blocks

`stdlib/llm.sa` is an experimental **CPU-only** set of transformer building
blocks, not a complete language model. Import `stdlib/ai.sa` before it:

```sayanox
use "stdlib/ai.sa"
use "stdlib/llm.sa"
hold ids = [0, 1]
hold embeddings = llm_embed(ids, [1, 0, 0, 1], 2)
hold result = llm_attention(embeddings, embeddings, embeddings, 2)
```

* `llm_bytes` yields NUL-free input bytes as numeric token IDs; this is not
  BPE or compatible with a pretrained tokenizer.
* `llm_embedding_valid` checks IDs and a flat vocabulary-by-width embedding
  table. `llm_embed` looks up rows, with limits of 256 tokens, vocabulary rows
  and embedding dimensions. Invalid input and empty input both return `[]`.
* `llm_attention_valid` and `llm_attention` implement single-head scaled
  causal attention on equal-shaped, row-major Q/K/V matrices, limited to 64
  tokens and 64 dimensions. Each position sees only itself and earlier tokens.
  Softmax uses `ai_exp`'s documented approximate -30 floor. The full-sequence implementation
  is quadratic in context length.
* `llm_multihead_valid` and `llm_multihead` apply independent causal attention
  to adjacent head slices of pre-projected Q/K/V. The number of heads must
  divide the width; token and width caps remain 64. The output concatenates
  heads in feature order and does not apply an output projection.
* `llm_cache_append` returns a fresh K or V cache with one projected row
  appended (maximum 64 rows, width 1–64). `llm_attention_step_valid` and
  `llm_attention_step` evaluate one query against caller-owned K/V caches,
  including the current token's already-appended K/V. For the same prefix,
  the step equals the corresponding row of full causal multi-head attention.
  Both caches must have equal shape; invalid inputs return `[]`. This is an
  inference primitive, not an automatic cache manager or generation loop.
  Copying on append is linear in cache size; no GPU or in-place optimization
  is implied. See `examples/llm_cache.sa`.
* `llm_bytes_valid` and `llm_bytes_decode` provide a byte-token round trip.
  NUL, nonintegral and out-of-range IDs are rejected; valid empty output and
  invalid input both decode to an empty string. This is not UTF-8 validation.
* `llm_layernorm_valid` and `llm_layernorm` perform per-row population layer
  normalization with gamma and beta. Width and row count are limited to 64;
  input values must lie in [-1e6, 1e6] and epsilon in [1e-12, 1e6]. The
  bounded square root is approximate. Gamma, beta and all inputs must be
  finite; validators do not test for NaN. Invalid or empty results are `[]`.
* `llm_project_valid` and `llm_project` apply output-major affine weights to
  each row (up to 64 tokens and 64 input/output features). `llm_add` adds
  equal-length flat lists for residual connections or positional embeddings.
  Invalid shapes and valid empty data may both produce `[]`.
* `llm_block_valid` and `llm_block` implement one **pre-norm** CPU inference
  block: layernorm, Q/K/V projections, multi-head causal attention and output
  projection plus residual; then layernorm, affine-ReLU-affine feed-forward
  plus residual. For width W and feed-forward width F the flat parameters are,
  in order: norm1 gamma and beta (W each); Q, K, V, O output-major weights
  (W*W) and biases (W), interleaved; norm2 gamma and beta (W each); FF1
  output-major weights (F*W) and bias (F); FF2 output-major weights (W*F)
  and bias (W). The total is `4*W*W + 2*W*F + 9*W + F`. W is 1–16, F is
  1–64, heads must divide W, context is at most 64. Layernorm epsilon and
  numeric bounds are as above. The second layernorm can refuse an out-of-range
  intermediate even when `llm_block_valid` accepted the initial inputs.
  Empty input and invalid execution both return `[]`. This implements a
  particular ReLU pre-norm architecture, not general model compatibility,
  training, positional encoding or cached block decoding. See
  `examples/llm_block.sa` for toy weights.
* `llm_model_valid`, `llm_model_logits` and `llm_generate` implement a small
  one-block **greedy autoregressive** CPU model. The config is
  `[vocab, width, ff_width, heads, epsilon, context, eos, max_new_tokens]`;
  the flat model is token embeddings `[vocab,width]`, learned positional
  embeddings `[context,width]`, the block parameters described above,
  output-major logits weights `[vocab,width]`, then logits biases `[vocab]`.
  Vocab/context <=64, width <=16, FF width <=64, and max tokens <=64. The
  prompt must contain at least one in-vocabulary integer ID and fit in the
  context. EOS is -1 to disable it; otherwise a generated EOS is included in
  the output and stops generation. When the context is already full, one
  final token can still be predicted. Invalid inputs, zero output length or
  a numerical range refusal may all return `[]`. Values must be finite;
  there is no overflow/NaN detection. `llm_model_valid` checks structure,
  not every intermediate. The entire prefix is recomputed at each step; this
  is deterministic but not an optimized or pretrained LLM. See
  `examples/llm_generate.sa` for a small hand-constructed model.
* `llm_bigram_valid` and `llm_bigram_generate` provide deterministic greedy
  decoding from a supplied V-by-V bigram logits table (V <= 64, at most 256
  generated tokens). The prompt token is not included, the emitted EOS is
  included, and -1 disables EOS; ties choose the lowest ID. A zero limit and
  invalid requests both return `[]`, so validate first. This is a toy bigram
  model and **not** a transformer generation loop. See `examples/llm_bigram.sa`.
* `llm_logits` applies an output-major affine projection; `llm_greedy` chooses
  the first largest score or -1 for empty logits. `examples/llm_attention.sa`
  demonstrates the path with toy weights; those weights are not trained.
  `examples/llm_multihead.sa` composes projection, multi-head attention, a
  residual connection and layer normalization using toy weights.

### Bounded CPU model interchange

`stdlib/llm_model_io.sa` imports and validates the **custom** one-block model
format shown in `examples/llm_toy_model.json`. Import `stdlib/json_deep.sa`,
`stdlib/ai.sa`, `stdlib/llm.sa` and then `stdlib/llm_model_io.sa`:

```sayanox
hold doc = read_file("examples/llm_toy_model.json")
hold valid = llm_io_valid(doc)
hold config = llm_io_config(doc)
hold weights = llm_io_weights(doc)
hold output = llm_generate([0], weights, config)
```

The JSON object must have exactly `format`, `config`, and `weights` fields.
`format` is `sayanox-llm-v1`; the other arrays use the exact flat model
layout and configuration described above. Documents are capped at 256 KiB,
weights at 8192 numbers, and each numeric token at 24 bytes. Only ordinary
JSON decimal notation is supported (no exponent), with absolute value at most
one million. Values become IEEE doubles. Validation checks the complete JSON,
shapes, dimensions, and token bounds; inference can still reject out-of-range
intermediates. Invalid data returns `0` from `llm_io_valid` and empty lists
from the accessors. The accessors validate independently and return fresh
lists. **Enforce a file size limit before `read_file` for untrusted files:**
the built-in reads the file before the in-memory size check can run.

The sample contains hand-authored toy weights, not pretrained weights. This
JSON format does **not** import GGUF, Hugging Face, ONNX or arbitrary
pretrained architectures, and it cannot execute on a GPU. SafeTensors has the
separate bounded reader documented immediately below. Those capabilities
require model-specific architecture/tokenizer support, binary loaders, GPU
device/kernel integration and real-hardware testing. See
`examples/llm_model_file.sa` for the complete runnable CPU example.

### SafeTensors for the custom CPU model

`stdlib/llm_safetensors.sa` reads a standard SafeTensors byte container for
**this repository's specific one-block architecture**, not arbitrary
pretrained models. Import `json_deep.sa`, `ai.sa`, `llm.sa` and then
`llm_safetensors.sa`. Provide a list of integer bytes to:

* `llm_safetensors_valid(bytes)` checks framing, JSON, required metadata,
  F32 tensor shapes, contiguous offsets, finite values and model dimensions.
* `llm_safetensors_config(bytes)` and `llm_safetensors_weights(bytes)` return
  fresh lists or `[]` on invalid data, usable with `llm_generate`.

The header must have exactly `__metadata__`, `config`, and `weights` entries;
metadata is `{ "format": "sayanox-llm-v1" }`. Both tensors are rank-one
little-endian F32, with config of length eight followed by weights in the
layout above. Exponents, offsets and shape integers use strict unsigned decimal
header notation; NaN, infinity, magnitudes above 1e6, gaps, overlap, trailing
bytes, unsupported dtypes and malformed shapes are rejected. F32 values are
converted to IEEE doubles, including subnormals. The parser caps the entire
buffer at 1 MiB, header at 64 KiB, and each tensor at 8192 elements; these are
small-model limits, not a general large-model loader. Byte inputs must be
finite integers 0–255. Parsing, not reading, is bounded: enforce file-size
limits before loading an untrusted file.

`examples/llm_toy_model.safetensors` is a tiny hand-authored example, not a
pretrained model. `examples/llm_safetensors_file.sa` uses `read_bytes` and runs
on gen2; seed-min and `native_aot` do not support `read_bytes`. The byte-list
parser itself is checked on seed-min, gen2 and `native_aot` against a pinned binary fixture,
plus malformed framing, offsets, dtype, NaN, infinity and truncation controls.
The example file was also read with the independent Python `safetensors` 0.8.0
parser. Actual pretrained models still need matching architectures, tokenizers,
parameter mappings and tests with real weights. No GPU execution is provided.

Callers must provide finite numeric values. The validators check dimensions
and token IDs, not NaN/overflow. Tests cover causal masking, per-head scaling, normalization, invalid
shapes, caps and projection using independent expected outputs on
seed-min, gen2 and native_aot (`test-stdlib-next`). No pretrained weights,
general pretrained model compatibility, a pretrained tokenizer, GPU kernels or GPU
device runtime are provided. GPU support would require an actual device
backend and hardware tests; CPU execution must not be described as GPU support.

## Exact decimal strings

`stdlib/decimal.sa` is a **separate representation**, not a change to the
language's IEEE-double `num` type. It stores decimal values as strings:

```sayanox
use "stdlib/decimal.sa"
show dec_add("0.1", "0.2")              // 0.3
show dec_mul("-12.50", "0.04")          // -0.5
show dec_add("9007199254740993", "1")   // 9007199254740994
```

`dec_valid` accepts optional minus, one or more ASCII integer digits and an
optional point followed by digits. Leading and trailing zeros are permitted;
whitespace, plus signs and exponents are not. `dec_normalize` canonicalizes
zeros and sign; `dec_negate`, `dec_add`, `dec_sub`, `dec_mul`, `dec_div` and `dec_round` return
canonical strings. `dec_round` takes 0–255 fractional places and rounds to
nearest, with ties away from zero; it does not pad trailing zeros.
`dec_div(a, b, places)` uses decimal long division and the same rounding
rule, returning an empty string for division by zero or invalid places.
For example `dec_div("1", "8", 3)` is `0.125` and `dec_div("1", "3", 2)`
is `0.33`; this is rounded decimal division, not an exact rational type. `dec_compare` returns -1, 0 or 1, and **2 on invalid
input**. Other public operations return an empty string on invalid input or a
result exceeding 256 digits. Inputs are limited to 256 digits excluding sign
and point. Arithmetic is exact within those limits and uses no decimal-to-num
conversion; multiplication and division use bounded grade-school digit
arithmetic and may be slow near the limits. Exponent notation and arbitrary
unbounded precision are not provided.

`selfhost/stdlib_text.want` includes boundary cases and deterministic vectors
independently calculated using Python's `decimal` module; `test-stdlib-next`
checks byte-identical results on seed-min, gen2 and native_aot. See
`examples/exact_decimal.sa` for a runnable example.

## Numeric-only modules and the historical three-lane subset

`tiny.sa` and `num_util.sa` use numbers, `when`, `give` and recursion, the
early portable subset shared by seed-min, gen2 and `native_aot`. That is an
implementation profile for these modules, not a current rule that stdlib has
only two kinds of module: typed `str` and `list` parameters and returns are now
accepted across those lanes, and the coverage tables above govern each module's
actual gate matrix.

The typed-parameter boundary was checked on 2026-10-13 with a
`greet(name: str) -> str` / `total(xs: list) -> num` probe. A bare string `+`
chain in a `give` (`give "hi " + name`) used to emit `char * + char *` on gen2;
that lowering was fixed on the same date (`test-gen2-expr-lowering`). Library
code still commonly accumulates into a `hold` and returns it because the pattern
is portable and easy to audit. An older typed-signature scanner also lost track
of an odd raw `"` in a comment; that defect is fixed and permanently covered by
`./sx target test-comment-quotes` on both C-output lanes.

## Rules for adding a helper to tiny.sa

* Keep this module numeric-only and within the six-parameter portable profile.
  Its existing helpers avoid body-local `hold`, although current native lanes
  support locals; use the smallest profile that expresses the helper clearly.
* Definition-before-use remains the module's readable layout, not a compiler
  restriction: current seed-min and gen2 emit prototypes for forward calls,
  covered by `test-gen2-forward`.
* Add independently computed expected output to a maintained program and run
  the appropriate `./sx target` gate (for these helpers,
  `./sx target test-stdlib-growth`). Do not add Makefile recipes; the Makefile
  is retired. The 2026-10-10 additions are in
  `selfhost/stdlib_growth_test.sa`, with values worked out by hand.

## Use

```sayanox
use "stdlib/tiny.sa"
show isqrt(50)        // 7
show collatz_steps(6) // 8
```

`use` is resolved relative to the file that contains it.

## `json_util.sa`: flat-object JSON, deliberately small (2026-10-13)

`j_` builds and reads **flat** JSON objects: string/number/boolean values,
plus number arrays (`j_arr_numbers`). `j_get_text`, `j_get_number` and
`j_get_flag` read the *first* `"key":` occurrence, `j_has` tests presence,
and the builders escape quotes, backslashes and control bytes. Verified
byte-identically on seed-min, gen2 and native_aot by `test-stdlib-modules`
(`selfhost/stdlib_json_test.sa`, expected values computed by hand).

Documented non-goals, by design: nested objects/arrays as values, exponent
notation in numbers, and `\u` escapes above U+007F on the read path. A JSON
document outside that shape is not silently misread into a wrong answer the
library claims is right — it is simply outside what these helpers promise,
and this section is the promise.

## Portable interpolation helpers (2026-10-11)

`tiny.sa` adds `lerp(a,b,t)`, `saturate(x)`, `smoothstep01(x)` and
`distance_sq(x1,y1,x2,y2)`. All accept numbers and work on seed-min, gen2 and
`native_aot`. `lerp` intentionally extrapolates for t outside [0,1]; `saturate`
clamps to [0,1]; `smoothstep01` clamps before applying x*x*(3-2*x).
`distance_sq` returns squared Euclidean distance, not distance. These use
double arithmetic (no promise against overflow or NaN propagation).

`test-stdlib-interpolation`, included by `test-stdlib` and `test-stdlib-growth`,
checks endpoints, fractions, extrapolation and distance on seed-min, gen2 and
`native_aot` when built. This is a small utility library, not a full standard
library: no JSON, HTTP or cryptography implementation is added here.

## Algorithm and text modules (2026-10-13)

Three modules add 52 helpers, all in `./sx target test-stdlib-modules`. The expected
output is 99 hand-computed values from `selfhost/stdlib_modules_test.sa`, and
seed-min, gen2 and native_aot must print byte-identical stdout.

**`num_util.sa` (`nu_`)** — numeric helpers that need no `str` or `list`
parameter, so they run on the native-AOT subset too. The only double-to-integer
conversion the pure-min dialect offers is truncation-toward-zero through the
modulo operator (`x % 1000000000000000` truncates the fractional part because
`sx_mod` casts both operands to `long`), and every rounding helper here is
built on that one fact:

```sayanox
make nu_trunc(x) {
  give x % 1000000000000000
}
```

`nu_floor`/`nu_ceil`/`nu_round`/`nu_frac` derive from it, `nu_mod_pos` is
Euclidean modulo (the result takes the sign of the divisor, unlike `%`),
`nu_int_div` is floor division, `nu_wrap` folds a value into `[lo, hi]`,
`nu_map_range` rescales one interval onto another, `nu_median3` is the median of
three, and `nu_pi`/`nu_deg2rad`/`nu_rad2deg`/`nu_turn` cover angles.
`show` prints with `%g`, so `nu_pi()` displays as `3.14159`.

**`list_algo.sa` (`la_`)** — typed list algorithms. Every transform returns a
NEW list; none of them mutates its argument, and the fixture re-checks the
input length after each call. `la_sort` is insertion sort (`la_insert_sorted`
does one step), `la_sorted` reports whether a list is non-decreasing,
`la_slice`/`la_take`/`la_drop` clamp out-of-range indices instead of failing,
`la_distinct` keeps first occurrences, and `la_zip_add` stops at the shorter
list.

**`str_text.sa` (`t_`)** — typed, byte-oriented text helpers. Strings are C
`char *`; a "character" is one byte, so these helpers are ASCII-oriented and
will split a multi-byte UTF-8 sequence (the same limitation `str_util.sa`
documents). `t_index_of`/`t_last_index_of` return `-1` when absent, `t_slice`
clamps, `t_trim*` strip ASCII space/tab/newline/CR, `t_cmp` gives
`<0 / 0 / >0`, `t_word_count` counts whitespace-separated runs, `t_replace(s, from, to)` replaces each matching byte, not substrings, `t_hash` is a small `h * 31 + c` fold, and
`t_parse_uint` stops at the first non-digit.

The four helpers added on 2026-10-31 are oracle-gated:
`t_count_char(s, c)` counts byte occurrences (an absent byte counts 0),
`t_starts_with`/`t_ends_with` compare exact byte runs (an empty prefix/suffix
matches, a longer one never does), and `t_normalize_ws` collapses every run of
ASCII space/tab/LF/CR to one space while dropping leading and trailing
whitespace, so it is idempotent and maps whitespace-only input to `""`.
`selfhost/stdlib_text_test.sa` is a fixture with a hand-written
`selfhost/stdlib_text.want`; `test-stdlib-next` compiles it with seed-min, gen2
and `native_aot` and requires all three stdout streams to byte-match that file,
i.e. the expected bytes are not produced by any of the compilers under test.
The CR cases used to build the byte with `chr(13)` because the pure-min `native_aot`
backend dropped `\r` from a source literal (register R13). That decoder was
fixed on 2026-10-31 and the fixture now uses source literals, so those two lines
are the R13 regression test on all three backends.

`selfhost/stdlib_json_boundary_test.sa` is a shared R07 boundary fixture. Its
first **103 assertions** cover the JSON pair: minification with whitespace
inside strings, empty-document updates, key prefixes, deletion,
well-formedness, dotted-path replacement/insertion/creation, number policy,
escaping and malformed-document refusals. Later blocks add bounded model JSON,
SafeTensors and exact-decimal JSON checks (**78 later assertions**); the
combined fixture has **181 output lines**, byte-compared with `selfhost/stdlib_json_boundary.want` on seed-min,
gen2 and `native_aot` by `test-stdlib-next`.

### Rules these modules follow

* One statement per line; `give xs }` on one line is rejected.
* Early fixtures keep helpers in definition-before-use order for readability;
  current seed-min and gen2 emit forward-call prototypes (`test-gen2-forward`).
* Bind intermediate indexed values with `hold` in portable library code;
  direct indexed returns now have their own `test-give-index` coverage.
* **An index may be a numeric expression** (`xs[i - 1]`, `xs[(a + b) / 2]`,
  `xs[p.k]`) in a value position, inside a `when`/`while` condition and inside
  a `for` bound, on all three backends since the 2026-10-13 increment
  (`./sx target test-gen2-index-expr`). `la_sorted` uses `xs[i] < xs[i - 1]` and is
  the live stdlib exercise for it. Gen2 also supports modulo, len() and
  nested indexes; arbitrary calls, comma/string/empty indexes, unbalanced
  parentheses and trailing operators remain refused. See
  `test-gen2-index-expr` and `test-gen2-expr-lowering` for the exact boundary.
* Where the bounded seed-min profile requires it, tests bind list literals and
  call results to a `hold` before passing or indexing them. Later list-expression
  and postfix forms have their own backend-specific gates (`test-list-expr`,
  `test-list-postfix`); do not treat an extension on one lane as portable.

## Scope confirmation (2026-10-15, superseded 2026-10-22 for two items)

At this checkpoint no nested JSON reader or cryptographic module was provided.
`json_util` itself remained text building plus limited flat-object extraction,
not a validating JSON parser: it did not promise nested values, exponent parsing,
Unicode scalar validation or arbitrary escaped-key lookup.

> Superseded on 2026-10-22 by `stdlib/json_deep.sa` and `stdlib/crypto.sa`
> (see "Nested JSON and cryptography" below). The sentences above still
> describe `json_util.sa` itself, which was not changed: it is still the flat,
> non-validating module. What changed is that two *new* modules now cover the
> nested-JSON and hashing cases, each with its own gate.
HTTP/crawler integration tests are explicitly optional (`./sx target test-network`):
they use a Python local test server and curl and are not bootstrap dependencies.
The optional HTTP builtin's implementation is not a pure-.sa HTTP/TLS stack.

## Public IPv4 socket API (R07 Stage 4; 2026-12-12)

`stdlib/net.sa` separates its strict, pure address helpers from its socket
functions. The socket API uses Sayanox `spawn`/child-pipe operations to supervise
`tools/sxnet_socket_relay.py`; that helper creates genuine AF_INET TCP/UDP kernel
sockets. It is not the fixed HTTP fixture bridge in `tools/sxnet_io_lib.sa`.

| API | Return/behavior |
|---|---|
| `net_tcp_connect(ip, port)` | Child handle, or `0`; IPv4 literal only, nonzero port; connect attempt times out after five seconds |
| `net_tcp_listen(ip, port)` | Numeric list `[handle, bound_port]`, or `[]`; port zero asks the kernel for an ephemeral port |
| `net_tcp_accept(handle)` | Blocks for the listener's one accepted peer; returns `1` on accept, `0` on failure/cancel |
| `net_udp_connect(ip, port)` | Connected UDP child handle, or `0` |
| `net_udp_bind(ip, port)` | Numeric list `[handle, bound_port]`, or `[]`; port zero is supported |
| `net_socket_send(handle, bytes)` | Sends on a connected TCP/UDP handle; returns byte count or `-1` |
| `net_udp_sendto(handle, ip, port, bytes)` | Sends one datagram on a UDP handle; returns byte count or `-1` |
| `net_socket_recv(handle, max_bytes)` | Blocking read, maximum 1–4096 bytes; TCP may return a partial stream read |
| `net_udp_recvfrom(handle, max_bytes)` | Blocking one-datagram read, maximum 1–4096 bytes, with IPv4 peer metadata |
| `net_socket_close(handle)` | Closes the socket/reaps the child; returns `1` on clean exit, otherwise `0` |

Receive functions return length-framed strings rather than mixed-type lists so
they remain representable on the seed language profile:

* TCP/connected UDP: `<status> <byte-count>\n<payload>`.
* UDP `recvfrom`: `1 <byte-count> <peer-ipv4> <peer-port>\n<payload>`.
* `net_socket_frame_status(frame)` returns `1` for data, `0` for TCP EOF, `-1`
  for a refused/failed operation, and `-2` for a malformed result. An empty UDP
datagram is valid status-1 data. `net_socket_frame_data(frame)` extracts the
  exact payload using its declared byte count; `net_udp_frame_peer/port` extract
  source metadata from a status-1 datagram result.

The payload cap is 4096 bytes. UDP receive truncates a larger datagram to the
requested maximum. TCP connect is bounded to five seconds, but `net_tcp_accept`,
`net_socket_recv`, and `net_udp_recvfrom` are synchronous and may block
indefinitely waiting for a peer/data; the API has no cancellation or timeout
parameter. Each TCP listener accepts one peer only. Helpers are not a general
web stack: no DNS resolution, IPv6, TLS, proxying, multi-peer event loop, or
socket-option surface is promised. Addresses must pass the library's strict
four-octet parser; hostnames and shell metacharacters are rejected before spawn.
Payload bytes are length-framed and may contain NUL/newline bytes.

**Supported/tested profile:** Linux x86-64, a repo checkout/current working
directory where `tools/sxnet_socket_relay.py` is executable, Python 3.9+ on
`PATH`, and Sayanox gen2 or full-native child-process builtins. Set
`SAYANOX_SOCKET_RELAY` to override the helper executable path. Missing helper,
interpreter, process capability, or kernel bind/connect permission fails closed
(`[]`, `0`, or `-1` as appropriate); there is no fallback to curl/nc or the
HTTP fixture shim. The Stage 4 gate binds TCP and UDP only to `127.0.0.1`, checks
NUL/newline payloads, exact 4096-byte datagrams, oversized inputs, invalid
address/port refusals, idle-listener cancellation, missing-helper behavior, and
byte-for-byte parity on gen2/full-native. Other operating systems, architectures,
Python versions and non-loopback network policies are unvalidated and outside the
current claim.

## Offline list algorithms (2026-10-16)

Four real `.sa` helpers extend the existing standalone `list_algo` module:

| Helper | Contract | Cost |
|---|---|---|
| `la_lower_bound(xs, v)` | First index with value >= v, or `len(xs)` | O(log n) comparisons |
| `la_upper_bound(xs, v)` | First index with value > v, or `len(xs)` | O(log n) comparisons |
| `la_merge_sorted(a, b)` | Fresh sorted merge, retains duplicates; equal values taken from a first | O(n + m) elements |
| `la_rotate(xs, shift)` | Fresh left rotation; negative shifts rotate right; reduced modulo length | O(n) elements |

Bounds and merge require ascending sorted input with finite numeric values;
there is no sortedness validation or NaN/Infinity total-order promise. Bound
indices are insertion positions in `[0, len(xs)]`, not -1 sentinels. Merge
accepts empty lists and aliased inputs. Rotation requires integer shifts within
the runtime's signed-integer modulo range; empty input avoids modulo zero.
Fresh results never alias an input, including zero rotations and empty-side
merges. No helper changes input elements or list length.

`./sx target test-stdlib-list-search` requires **all three** seed-min/gen2/native_aot
backends (no `native_aot` skip), compiles C with strict pointer/prototype diagnostics,
and checks exact output against an independent expected success marker. The
fixture checks explicit bound positions plus a small-domain linear oracle,
duplicates, missing endpoints, negative values, empty/singleton inputs, merge
contents, negative/wrapped shifts, and input preservation after result pushes.
The gate is included by `test-stdlib-modules` (therefore `test-stdlib` and
`test-stdlib-growth`) and `native-test`. Existing module/JSON fixtures remain.
Logs: [2026-10-16 offline stdlib](gate-logs/2026-10-16-stdlib/).

### Explicit non-goals at the 2026-10-16 checkpoint

At that date this remained a **small utility library, not a full standard
library**. The increment did not add a nested-JSON printer, Unicode text model,
heterogeneous lists, filesystem metadata API or pure-.sa HTTP/TLS stack. `json_util` remains flat and non-validating; `f_exists`
means readable **and nonempty**, not filesystem existence (empty/missing files
are indistinguishable there). `t_hash` is non-cryptographic. HTTP/network
examples and their optional dependencies stay outside required bootstrap gates.
The new module code and tests use no network or interpreter dependency.

This is a dated scope record, not the current inventory. Nested JSON *reading*
(`stdlib/json_deep.sa`) and cryptographic hashing (`stdlib/crypto.sa`) landed on
2026-10-22; nested JSON *writing* later landed in `stdlib/json_write.sa`, and
the Unicode text layer is documented above. The current non-goals are the
per-module limits and the R06–R09 register, not this 2026-10-16 list.

## Nested JSON and cryptography (2026-10-22)

Two modules, both written in the dialect shared by seed-min, gen2 and
`native_aot`, and both checked on those three lanes by their own gate.

### `stdlib/json_deep.sa` -- reading nested JSON

`jd_*` reads a value at a **path**: `"user.name"`, `"items.2.id"`,
`"a.b.0.1.c"`. Reader helpers: `jd_valid` (whole-document check), `jd_type`
(`object`/`array`/`string`/`number`/`bool`/`null`/`none`), `jd_has`, `jd_raw`
(the exact source slice of the value), `jd_text` (a string value, escapes
decoded, `\uXXXX` folded to UTF-8), `jd_num`, `jd_flag`, `jd_len` (members of
an object, elements of an array, bytes of a string) and `jd_key` (the i-th key
of an object, for walking a document whose keys are not known in advance).

What it refuses is as pinned as what it accepts: `test-stdlib-json-deep`
checks 8 accepted documents (including `null`, `-0.5e+10`, `[]`, `{}` and
`[[[[1]]]]`) and **15 refusals** -- empty input, a trailing comma in an object
and in an array, an unterminated array, a missing colon, an unquoted key,
trailing text after a complete value, the numbers `01`, `1.` and `1e`, a
missing value after a colon, the truncated literal `tru`, an unknown `\x`
escape, and the mismatched closers `[1}` and `{"a":1}}`. The same gate feeds flat objects
through both `json_util.sa` and `json_deep.sa` and requires the two to agree,
so the new module cannot drift away from the old one on the cases both cover.

`jd_set_raw(doc, path, raw_val)` replaces an **existing** value at a path,
including the root (empty path). Both the document and replacement must be
complete valid JSON; invalid inputs or a missing path return the empty string.
It preserves surrounding source bytes and exact number text, uses the reader's
first-duplicate-key and raw-key matching rules, and does not create missing
members or array elements. `jd_delete_raw` removes an existing non-root
value, returning an empty string for invalid input or a missing path.
`jd_object_put_raw` inserts or replaces a member in an existing object at a
parent path; its key is a complete JSON string and matches by raw escape
spelling. Both operations preserve unrelated bytes and do not create missing
containers. `jd_object_ensure_raw` sets an object-only dotted path and creates
missing intermediate objects. It refuses traversal through existing arrays or
scalars, validates raw JSON key spellings, and replaces the root for an empty
path. `jd_array_insert_raw(doc, parent_path, index, raw_val)` inserts
before an integer index or appends at the array length; invalid JSON, a missing
or non-array parent, and fractional or out-of-range indexes return the empty
string. Keys containing dots cannot be addressed by path, but can be
inserted with `jd_object_put_raw`. For pretty-printing see `json_write.sa`.
`jd_num` still converts to an IEEE double; use `jd_raw` for exact number text.

### `stdlib/crypto.sa` -- SHA-256 and HMAC-SHA256

`cx_sha256(text)` and `cx_hmac(key, text)` answer lower-case hex; the `_list`
forms take byte lists, so data that is not valid text (or that contains a zero
byte, which a Sayanox string cannot carry) still hashes; the `_raw` forms
answer a byte list. `cx_hex`, `cx_hex_byte`, `cx_unhex` and `cx_bytes` convert
between the three representations, and `cx_eq_hex` compares two digests
without caring about letter case.

The implementation is pure arithmetic: the dialect the seed accepts has no
bitwise operators, so the 32-bit words are carried as numbers and the
rotations, shifts, `and`, `or`, `xor` and `not` of the algorithm are done with
division and remainder. That is slower than a `uint32_t` implementation and it
is the price of running on seed-min, gen2 and `native_aot`.

`test-stdlib-crypto` checks the FIPS 180-4 vectors (empty string, `abc`, the
two-block message), the padding boundaries at 55, 56, 63, 64 and 65 bytes, RFC
4231 HMAC cases 1, 2 and 3, hex round-trips, the nine bit primitives, and a
tamper fixture where one flipped byte must change the digest. When `sha256sum`
is installed the gate also compares against it; when it is not, that one check
prints `[SKIP]` and the rest still runs, because no bootstrap gate may depend
on a tool outside the minimal set.

This module provides SHA-256 and HMAC-SHA256 primitives (`tools/sxpkg` uses it
for package digests and symmetric keyed signatures). Asymmetric signatures live
in `stdlib/pubkey.sa` below.

### `stdlib/pubkey.sa` -- Curve25519 Schnorr-SHA256 public-key signatures

`stdlib/pubkey.sa` implements portable pure-Sayanox asymmetric key derivation,
deterministic Schnorr signing, and public-key-only verification on the twisted
Edwards curve `-x^2 + y^2 = 1 + d*x^2*y^2` over `GF(2^255 - 19)` using the
RFC 8032 Ed25519 basepoint `B` and prime subgroup order `L`:

* `pk_seed_from_passphrase(pass)` / `pk_pubkey(seed_hex)` / `pk_keyid(pub_hex)`
* `pk_sign(seed_hex, msg)` -> 128-hex `(R || S)` deterministic signature
* `pk_verify(pub_hex, msg, sig_hex)` -> `1` iff `S < L`, `A` and `R` decode to
  canonical curve points, and `[8*S]B == [8]R + [8*e]A` (never touches the
  secret seed)

`./sx target test-sxpkg-pubkey` pins 3-way native parity (`seed-min == gen2 == native_aot`)
on `selfhost/stdlib_pubkey_test.sa` plus end-to-end `sxpkg` package (`pubsig=`)
and index (`INDEX.sig`) verification with `.sec` deleted. Arithmetic uses 16-bit
limbs inside IEEE-754 doubles (exact below `2^53`), with no constant-time
side-channel claim.


## `csv.sa`: CSV rows without string lists (2026-10-26)

The dialect refuses string-valued list elements, so a parsed CSV row cannot be
a `list` of `str`. `csv.sa` uses the same trick as `cli.sa`: a **packed string**
where every field is stored as its decimal byte length, a colon, and the raw
bytes (`3:abc0:` holds `abc` and the empty field). `csv_parse_row` returns that
packed form; `csv_ok`, `csv_count`, `csv_at`, `csv_push` and `csv_empty` are the
operations on it, and `csv_write_row` turns it back into a CSV record.

* `csv_parse_row` handles one record (no trailing newline). A quoted field may
  contain commas, CR, LF and doubled quote characters. A quote inside an
  unquoted field, an unclosed quoted field, or any byte other than a comma
  after a closing quote makes the row invalid: the result is the single-byte
  error marker `chr(33)`, which `csv_ok` rejects and `csv_count` reads as zero.
  An empty line is one empty field; a trailing comma makes one more.
* `csv_write_row` quotes a field only when it contains a comma, a quote, CR or
  LF, and doubles every quote inside it. Quote characters are always built
  with `chr(34)` so no source line needs an escape.
* Strings stay byte strings. A UTF-8 rune is several bytes and is preserved as
  several bytes; this is not a Unicode-aware CSV implementation.
* Gate: `./sx target test-stdlib-csv` pins 44 hand-computed values from
  `selfhost/stdlib_csv_test.sa` on seed-min and gen2, requires native_aot to
  produce byte-identical stdout, checks that the module stands alone, and
  checks that its `csv_` prefix coexists with `stdlib/str_text.sa`'s `t_`
  helpers.


## The 2026-10-26 batch: `url.sa`, `datetime.sa`, `hash.sa`

Three more portable modules, one gate (`./sx target test-stdlib-next`). Their expected
output is **not** produced by running Sayanox: `selfhost/stdlib_url.want`,
`selfhost/stdlib_datetime.want` and `selfhost/stdlib_hash.want` were computed
independently with host Python standard libraries (`urllib.parse`,
`datetime`/`calendar`, `zlib`) plus hand-written rolling-hash and Luhn oracles.
At that landing the three codec sections contained 106 output lines (39 URL,
43 datetime and 24 checksum values, including their success markers). Later
AI/LLM acceptance blocks share these fixtures to stay within compiler slot
budgets: their current complete oracles total **425 lines** (169 URL, 100
datetime and 156 checksum). `test-stdlib-next` requires seed-min, gen2 and
native_aot to reproduce the complete files byte-for-byte, and also checks that
each codec stands alone and that the `csv_` / `surl_` / `dt_` / `sh_` prefixes
coexist in one spliced program.

* **`url.sa` (`surl_`)** — `surl_encode` percent-encodes every byte outside
  `A-Z a-z 0-9 - . _ ~` as uppercase `%XX`. `surl_decode_ok` rejects a stray
  percent sign or a non-hex escape, and `surl_decode` returns an empty string
  in that case. `%00` is refused too: strings are C strings, so a NUL byte
  would silently truncate. A query is a packed string of alternating
  length-prefixed key/value fields (same trick as `cli.sa` and `csv.sa`),
  because the dialect refuses string-valued list elements. `surl_query_parse`
  splits on `&` and the first `=`, decodes both sides, and refuses the whole
  query on one bad escape; `surl_query_write` re-encodes and rejoins it.

* **`datetime.sa` (`dt_`)** — proleptic Gregorian, years 1..9999. `dt_jdn`
  is the Julian Day Number; `dt_from_jdn` inverts it by binary search over
  years and a linear scan over months that call `dt_jdn` itself, so the inverse
  cannot drift from the forward conversion. Weekdays are `0 = Monday ..
  6 = Sunday`. Invalid dates return documented sentinels (`-1`, `[0,0,0]` or
  the empty string) instead of a guess. No floating-point transcendental
  functions and no platform date APIs are involved.

* **`hash.sa` (`sh_`)** — checksums only, **not cryptographic**; use
  `stdlib/crypto.sa` for SHA-256/HMAC. `sh_poly` is a rolling hash modulo the
  31-bit prime 2147483647, which keeps every product below 2^53 so a C double
  holds each step exactly. `sh_adler32` is RFC 1950 Adler-32 as one number
  (`B * 65536 + A`). `sh_luhn_check_digit` computes a Luhn check digit for an
  all-digit payload and `sh_luhn_valid` validates a complete number; both
  refuse non-digit input.

## vNext helpers (2026-11-13)

The new helpers keep failure explicit and stay inside the published runtime:

* `result.sa` represents a fallible numeric operation as `[tag, value, error]`.
  `res_ok`/`res_err` construct valid results, `res_valid` rejects malformed or
  non-integer error codes, and `res_value_or`/`res_error_or` provide fallbacks.
  It is not an exception mechanism and does not carry string payloads.
* `deque.sa` is a persistent ring deque. Push/pop return new `Deque`/`DequePop`
  structs instead of mutating the caller's value, which keeps it portable across
  seed-min, gen2 and bounded native_aot. Capacity is bounded to 1..4096.
* `lru.sa` is a persistent numeric LRU cache with a capacity of 1..256. `lc_put`
  inserts or overwrites and promotes a key; a full insertion evicts exactly the
  least-recently-used entry. `lc_fetch` returns `LruFetch { cache, hit, value }`,
  promotes on a hit, and keeps hit/miss counters in the returned cache. Use
  `lc_peek` for a non-promoting read and `lc_keys` to inspect MRU-to-LRU order.
  Invalid cache shapes are refused as `[]`; invalid requests leave a valid cache
  unchanged and answer a non-hit. See `examples/lru_cache.sa`.
* `rate_limit.sa` is a persistent token bucket for callers that already own a
  monotonic integer clock. `rl_take(bucket, now, cost)` returns
  `TokenBucketDecision { bucket, allowed, retry }`; it refills through `now`,
  spends on success and otherwise leaves the refilled state intact. `retry` is
  whole ticks until admission, or `-1` for a zero-rate bucket that cannot refill.
  Capacity is 1..1,000,000,000, rate is 0 through capacity and all refill
  arithmetic saturates before an elapsed-time product can overflow. It does not
  read a wall clock, coordinate between processes or provide a distributed rate
  limit; callers persist/share the returned value when those properties matter.
* `fs_safe.sa` distinguishes a readable empty file from a missing/non-regular
  path via `fsx_read_ok`, refuses directories/symlinks for checked writes, and
  provides a lexical relative-child join. It does not provide atomic rename or
  symlink-race-proof open.
* `task_pool.sa` owns up to eight child handles and refuses foreign/dead handles.
  `tp_close_all` always clears the pool and returns one status per live child.
  This is process-level concurrency; there are no threads or shared-memory
  synchronization primitives in the published runtime.
* `winpath.sa` normalizes Windows separators, drive roots and UNC roots purely
  lexically. It is useful for tools/tests on any host, but it is not a Windows
  runtime port and does not resolve symlinks.

Executable oracles: `selfhost/stdlib_vnext_test.sa`,
`selfhost/stdlib_lru_test.sa` and `selfhost/stdlib_rate_limit_test.sa`
(portable subset), plus `selfhost/stdlib_vnext_io_test.sa` +
`selfhost/stdlib_vnext_worker.sa`
(filesystem/process subset), run by `./sx target test-stdlib-next`.

## Key derivation (2026-12-30)

`stdlib/kdf.sa` (`kdf_*`) is RFC 5869 HKDF and RFC 8018 PBKDF2 over the
SHA-256 in `stdlib/crypto.sa`.

```sayanox
use "stdlib/kdf.sa"

hold prk = kdf_hkdf_extract(cx_bytes("salt"), cx_bytes("input keying material"))
show cx_hex(kdf_hkdf_expand(prk, cx_bytes("ctx"), 42))    // 42 bytes of OKM

show cx_hex(kdf_pbkdf2(cx_bytes("password"), cx_bytes("salt"), 8, 32))
```

`kdf_ct_eq` compares two secret byte lists by accumulating every difference
instead of exiting on the first one, so its running time depends on the lengths
only. HKDF-Expand uses the RFC's one-byte block counter and refuses zero or
more than 255 blocks; PBKDF2 refuses a zero iteration count and caps the
derived length at 1024 bytes so a typo cannot ask for unbounded work.

Cost is honest: PBKDF2 spends one HMAC per iteration per 32-byte block, and a
Sayanox HMAC-SHA256 runs on doubles with arithmetic bit operations, so the
fixture uses small counts and a deployment that wants 100k iterations pays for
them in wall time. Pick the salt, the iteration count and the policy outside
this module.

Scope: no randomness, no salt or iteration policy, no scrypt/argon2/bcrypt, no
password verification format, no I/O.

## HMAC-SHA3 (2026-12-30)

`stdlib/hmac_sha3.sa` (`hmac_*`) is RFC 2104 HMAC instantiated with the SHA-3
from `stdlib/sha3.sa`.

```sayanox
use "stdlib/hmac_sha3.sa"

hold tag = hmac_sha3_256(sha3_bytes("key"), sha3_bytes("The quick brown fox"))
show sha3_hex(tag)
// f7005cd351f68062dae84960737be699fae731135019ae6455f44ad4b874fe67
show hmac_istr(hmac_ct_eq(tag, tag))            // 1
show hmac_istr(hmac_block(256))                // 136 (the SHA3-256 sponge rate)
```

The block size is the sponge rate, not SHA-2's 64 bytes: 136 for SHA3-256 and
72 for SHA3-512. A key longer than the block is replaced by its hash and then
zero-padded, exactly as RFC 2104 says; `hmac_ct_eq` compares two tags by
accumulating every difference instead of returning at the first mismatch.

Scope: HMAC only. No KMAC (the SHA-3-native MAC of NIST SP 800-185), no
cSHAKE, no HKDF-over-SHA-3, no key storage or key policy, no randomness, no
streaming or incremental API, no I/O. A key that is not a list of 0..255
values returns `[]`.

## Ed25519 signatures (2026-12-30)

`stdlib/ed25519.sa` (`ed25519_*`) is RFC 8032 Ed25519: SHA-512 for the hashes,
the twisted-Edwards point layer of `stdlib/pubkey.sa` for the group, and
`pk_scalar_muladd_L` for the mod-L scalar arithmetic.

```sayanox
use "stdlib/ed25519.sa"

hold seed = ed25519_unhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
show ed25519_public_hex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
// d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a
hold sig = ed25519_sign(seed, [])
show ed25519_hex(sig)          // e5564300...0c00000000000000
show ed25519_istr(ed25519_verify(ed25519_public(seed), [], sig))    // 1
```

The scalar comes out of SHA-512(seed) clamped with `b[0] &= 248` written as
`b[0] - b[0] % 8` and `b[31] = b[31] % 64 + 64` -- the same
clear-then-add shape that X25519's clamp bug taught us. The nonce is
deterministic (SHA-512(prefix || M) mod L), so there is no randomness anywhere;
verification rejects S >= L, non-canonical or off-curve points, and any
signature whose recomputed [S]B - [k]A does not encode to exactly R.

Scope: signing and verification only. No key generation, no key storage, no
Ed25519ph/Ed25519ctx, no conversion to X25519, no RSA or ECDSA, no JOSE/JWT
framing, no I/O. The scalar multiplication is a plain double-and-add, so no
constant-time claim is made.

## HKDF, HMAC-SHA512, BLAKE2 and Base58 (2026-12-30)

Four smaller primitives landed together:

* `stdlib/hkdf.sa` (`hkdf_*`) -- RFC 5869 extract/expand over SHA-256 and
  SHA-512, output capped at 255*HashLen, an empty salt meaning the HashLen zero
  bytes.
* `stdlib/hmac_sha512.sa` (`hmac_sha512`, `hmac_sha384`) -- RFC 2104 over the
  new SHA-512, with the 128-byte block size and hash-when-too-long keys.
* `stdlib/blake2.sa` (`blake2_*`) -- RFC 7693 BLAKE2b and BLAKE2s, unkeyed,
  keyed and truncated to any legal length.
* `stdlib/base58.sa` (`b58_*`, `b64u_*`) -- Base58/Base58Check and unpadded
  base64url.

```sayanox
use "stdlib/hkdf.sa"
use "stdlib/blake2.sa"
use "stdlib/base58.sa"

hold prk = hkdf_extract_sha256([], [11, 11, 11])
show hkdf_sha256_hex([], [11, 11, 11], [0, 1, 2, 3], 42)   // base vector
show blake2b_hex([97, 98, 99])                             // ba80a53f...
show b58_encode([0, 0, 1, 2, 3])                           // "11Ldp"
```

## SHA-512 and SHA-384 (2026-12-30)

`stdlib/sha512.sa` (`sha512_*`) is FIPS 180-4 SHA-512 plus SHA-384 sharing one
compression function.

```sayanox
use "stdlib/sha512.sa"

show sha512_text("abc")
// ddaf35a193617aba...a9ac94fa54ca49f
show sha512_384_text("abc")
// cb00753f45a35e8b...ca134c825a7
show sha512_istr(sha512_block_len())     // 128
show sha512_istr(len(sha512([])))        // 64
show sha512_istr(len(sha512_384([])))    // 48
```

Every 64-bit word is a two-element `[hi, lo]` list of 32-bit halves, so no
intermediate ever leaves the exact-integer window. The constants are not
transcribed from the standard by hand: the round constants fall out of the cube
roots of the first 80 primes and the IVs out of the square roots of the first 8
(SHA-512) and next 8 (SHA-384) primes, and the fixture generator re-derives both
before emitting the tables.

Rotation helpers are power-of-two arithmetic and `xor`/`and`/`not` are bit
loops, because seed-min refuses the bit builtins. One bug the oracle caught: the
closing `state + working` addition must be a real 64-bit addition per word.
Adding the two 32-bit halves independently gives the right low half and silently
drops the carry into the high half, which turned SHA-512("") from `cf83e135...`
into `cf83e134...` -- a one-bit error in the first digest byte.

Scope: one-shot hashing only. No streaming or incremental update, no HMAC, no
HKDF, no SHA-512/224, no SHA-512/256, no hardware acceleration, no I/O and no
constant-time claim. Input values are masked to a byte.

## X25519 (2026-12-30)

`stdlib/x25519.sa` (`x25519_*`) is RFC 7748 X25519 Diffie-Hellman: the
Montgomery ladder over Curve25519's `GF(2^255 - 19)`, reusing the 16-limb
arithmetic that `stdlib/pubkey.sa` already publishes.

```sayanox
use "stdlib/x25519.sa"

hold alice = x25519_unhex("77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a")
hold bob = x25519_unhex("5dab087e624a8a4b79e17f8b83800ee66f3bb1292618b6fd1c2f8b27ff88e0eb")
hold alice_pub = x25519_public(alice)
show x25519_public_hex(alice)   // 8520f009...4eba4a98eaa9b4e6a
hold secret = x25519_shared(alice, x25519_public(bob))
show x25519_hex(secret)         // 4a5d9d5b...6f09b3c1e161742
show x25519_istr(x25519_shared_ok(secret))   // 1
```

The scalar is clamped exactly as the RFC says: the low three bits of `k[0]`
are cleared and `k[31]` becomes `k[31] % 64 + 64`, which clears the top bit
and sets bit 254. (An `| 64` written as `+ 64` is wrong whenever bit 6 is
already set -- `0xc4` would become `0x84` -- and the fixture pins that case.)
The high bit of the u-coordinate is masked in `x25519_decode`. The ladder walks
bits 254..0 with `x25519_sel`, a limb-wise `a + bit * (b - a)` blend, so no
branch depends on a scalar bit.

Scope: X25519 only. There is no key generation (no randomness here, the caller
supplies the scalar), no key storage or policy, no X448, no Ed25519 signing or
verification (see `stdlib/pubkey.sa` for a Schnorr scheme), no HKDF, no
streaming, no I/O. A scalar or point that is not exactly 32 bytes returns `[]`,
and `x25519_shared_ok` answers 0 for the all-zero low-order result that RFC
7748 section 6.1 tells callers to reject. The select is constant-flow, but no
timing claim is made for the limb arithmetic itself.

## SHA-3 and SHAKE (2026-12-30)

`stdlib/sha3.sa` (`sha3_*`) is the FIPS 202 Keccak sponge: SHA3-256, SHA3-512,
SHAKE128 and SHAKE256.

```sayanox
use "stdlib/sha3.sa"

show sha3_256_hex(sha3_bytes("abc"))
// 3a985da74fe225b2045c172d6bd390bd855f086e3e9d525b46bfe24511431532
show sha3_512_hex([])
// a69f73cca23a9ac5c8b567dc185a756e97c982164fe25859e0d1dcc1475c80a6...

hold stream = shake256(sha3_bytes("abc"), 64)      // 64 bytes of XOF output
show sha3_hex(stream)
```

A 64-bit lane is not exact in an IEEE-754 double, so the 1600-bit state is a
flat 200-byte list and lane `i` lives at bytes `8i..8i+7`: lanes are XORed byte
by byte, rotated by permuting bit positions, and `~a & b` is computed bit by
bit. The round constants are generated from the LFSR of FIPS 202 section 3.2.5
and decoded from hex text at run time (the min lanes reject hex literals), and
the rho/pi tables come from the spec's own walk. `sha3_permute` copies the
state before writing, so a caller's state is never mutated.

Cost is honest: one permutation is ~24 rounds of bit-level arithmetic, so a
call costs roughly 0.05-0.15 ms per 136-byte block on native and the fixture
keeps to a few dozen permutations.

Scope: hashing only. There is no HMAC-SHA3, no pre-standard Keccak-256 padding
(the `0x01` variant used by some Ethereum tooling), no cSHAKE/KMAC/TupleHash,
no incremental or streaming API — each call takes the whole message — and no
I/O. SHAKE output is capped at `sha3_max_out()` (1024 bytes) and a request for
0 or more than the cap returns `[]`. No constant-time claim is made.

## gzip (2026-12-30)

`stdlib/gzip.sa` (`gz_*`) reads RFC 1952 members on top of `stdlib/zlib.sa`,
which now also exposes the shared block loop as `zlib_inflate_stream(data,
start_bit)` so a container reader can own the header and trailer.

```sayanox
use "stdlib/gzip.sa"
use "stdlib/tar.sa"

hold member = read_bytes("site.tar.gz")     // host-supplied bytes
hold tarball = gz_inflate(member)           // [] on any refusal
show tar_list(tarball)                      // a.txt / dir/b.txt
show tar_istr(tar_ok(tarball))              // 1
```

The header walk skips FEXTRA, FNAME and FCOMMENT and verifies FHCRC against
the low 16 bits of the CRC-32 of the header bytes; the trailer's CRC-32 and
ISIZE are both checked, so a truncated or damaged member returns `[]`
(`gz_crc_text` says which check refused). A `.tar.gz` is therefore two honest
layers: `gz_inflate` then `tar_ok` / `tar_entry_*`.

Scope, honestly: decompression only — there is no gzip writer because
`stdlib/zlib.sa` does not compress. Only the first member of a concatenated
stream is read (`gzip -c a b` output loses the second member), there is no
streaming and no zlib/raw-deflate sniffing, output is capped at
`zlib_max_out()` (65536 bytes), and an empty member is indistinguishable from a
refusal because both return `[]` (`gz_crc_text` tells them apart). No I/O, no
clocks: MTIME, XFL and OS are skipped, never interpreted.

## ChaCha20-Poly1305 (2026-12-30)

`stdlib/chacha.sa` (`chacha_*`) is RFC 8439: the ChaCha20 stream cipher, the
Poly1305 one-time authenticator, and the AEAD construction that combines them.

```sayanox
use "stdlib/chacha.sa"

hold key = sbytes_hex_decode("000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f")
hold nonce = sbytes_hex_decode("000000090000004a00000000")

show sbytes_hex_encode(sbytes_slice(chacha_block(key, 1, nonce), 0, 8))
// 10f1e7e4d13b5915  (RFC 8439 section 2.3.2)

hold pt = sbytes_from_str("attack at dawn")
hold sealed = chacha_aead_seal(key, nonce, [], pt)          // ciphertext || tag
show sbytes_hex_encode(chacha_aead_open(key, nonce, [], sealed))   // 61747461...
show sbytes_hex_encode(chacha_aead_open(key, nonce, [], chacha_copy(sealed)))  // same
```

32-bit state words are ordinary numbers below 2^32 (`chacha_add32`,
`chacha_xor32`, `chacha_rotl32`), and Poly1305 works on ten 13-bit limbs so
every product stays below 2^53 and the module agrees byte for byte on seed-min,
gen2 and native. `chacha_aead_open` accumulates every tag-byte difference
instead of returning at the first mismatch, so it does not leak which byte
failed; the lengths it operates on are still visible to an observer.

Scope, and it matters for this one: there is **no nonce generation and no
replay protection**. Reusing a (key, nonce) pair with ChaCha20-Poly1305
reveals the XOR of the two plaintexts and lets an attacker forge tags, so the
caller must supply a fresh 12-byte nonce for every message and keep the counter
space unused. There is no XChaCha20 (24-byte nonces), no key derivation, no key
storage, no cross-lane timing claim, and no I/O: keys, nonces and messages are
byte lists.

## AES (2026-12-30)

`stdlib/aes.sa` (`aes_*`) is FIPS-197 plus the three modes that need no
platform: ECB, CBC with PKCS#7 padding, and CTR.

```sayanox
use "stdlib/aes.sa"

hold key = aes_unhex("000102030405060708090a0b0c0d0e0f")
hold block = aes_unhex("00112233445566778899aabbccddeeff")
show aes_hex(aes_enc_block(aes_expand(key), block))
// 69c4e0d86a7b0430d8cdb78070b4c55a  (FIPS-197 appendix C.1)

hold ct = aes_cbc_encrypt(key, aes_unhex("101112131415161718191a1b1c1d1e1f"), aes_unhex("00ff"))
show aes_hex(aes_cbc_decrypt(key, aes_unhex("101112131415161718191a1b1c1d1e1f"), ct))   // 00ff
```

`bit_and`/`bit_or`/`bit_xor`/`shl`/`shr` exist only on gen1-min/gen2, so every
eight-bit operation here is arithmetic (`aes_band`, `aes_bor`, `aes_bxor`,
eight iterations per call) and the module compiles and agrees byte for byte on
seed-min, gen2 and native. The S-boxes are generated from the field inverse and
the affine map rather than transcribed, and the fixture pins FIPS-197 appendix
C, SP 800-38A ECB/CBC/CTR vectors and CBC round-trips over 0..100 bytes.

Scope: no GCM/CCM or any AEAD, no key derivation, no randomness, no key
storage, no constant-time claim (the S-box lookups are data dependent), no
hardware acceleration and no I/O. Keys and plaintexts are byte lists supplied
by the host.

## tar archives (2026-12-30)

`stdlib/tar.sa` (`tar_*`) writes and reads POSIX ustar archives as byte lists.
The container is the whole feature: 512-byte headers with octal fields, a
header checksum, members padded to 512 bytes, and two zero blocks that end the
archive.

```sayanox
use "stdlib/tar.sa"

hold a = tar_add([], "notes/readme.txt", tar_bytes("hello\n"))
a = tar_finish(a)
show tar_istr(tar_ok(a))                     // 1: headers and checksums check out
show tar_istr(tar_entry_count(a))            // 1
show tar_text(tar_entry_name(a, 0))          // notes/readme.txt
show tar_text(tar_extract(a, "notes/readme.txt"))   // hello

hold b = tar_add_dir([], "empty")
show tar_istr(tar_entry_is_dir(tar_finish(b), 0))   // 1: `typeflag` 5
```

Names use the ustar `prefix` + `name` pair, so the longest name is 256 bytes
(155 + `/` + 100); a longer path, or a member larger than 8 GiB, is refused
instead of being silently truncated. `tar_ok` walks the member chain, requires
the terminator, and returns 0 on a short archive, a bad checksum, a bad magic
or a size that runs past the end, so a reader never indexes outside the byte
list.

Scope: this is uncompressed ustar only. There is no gzip/bzip2/xz wrapping (the
compressor is a separate concern), no GNU long-name `L`/`K` entries, no
PAX extended headers, no sparse files, no hard/symbolic links, no ownership or
permission policy, and no file system access or I/O: the host supplies and
receives byte lists, and decides where they land.

## Developer tooling (2026-12-29)

`stdlib/tooling.sa` (`tl_*`) is the part of a build tool that can be decided
from text: which paths a pattern selects, which checksums changed, and what a
patch would do. It never spawns a process, reads a file or looks at a clock.

```sayanox
use "stdlib/tooling.sa"

show tl_istr(tl_glob_match("src/**/*.sa", "src/a/b/c.sa"))    // 1
show tl_istr(tl_glob_match("*.sa", "src/a.sa"))               // 0: `*` stops at `/`

hold m = tl_manifest_put("", "0123...ef", "src/a.sa")         // 64 lowercase hex
show tl_istr(tl_manifest_changed(m, tl_manifest_drop(m, "src/a.sa")))  // 1

hold patch = tl_diff_text("one\ntwo\n", "one\nTWO\n")
show patch                       // --- a / +++ b / @@ -1,2 +1,2 @@ / -two / +TWO
show tl_patch_apply("one\ntwo\n", patch)   // the patched text
show tl_istr(tl_patch_ok("one\nxx\n", patch))  // 0: context mismatch refused
```

The glob subset is `*` (any bytes except `/`), `**` (any bytes including `/`),
`?` and `[abc]` / `[a-z]` / `[!abc]` classes; there is no brace expansion, no
escape byte and no shell word splitting. Manifests are `sha256sum`-shaped,
sorted by path, duplicate-free and newline-terminated, and `tl_manifest_ok`
enforces all of that.

`tl_diff_text` builds a longest-common-subsequence edit script and prints a
unified patch with three lines of context, dropping the `,count` at one and
starting an empty range at the line before the insertion point, exactly as
GNU diff does. `tl_patch_apply` re-verifies every context line and both hunk
counts, so a patch built against a different file is refused instead of being
applied at the wrong offset. Both sides are capped at 512 lines and must be
newline terminated; there is no `\ No newline at end of file` marker, no
binary diff and no three-way merge.

## The sxui core (2026-12-29)

`stdlib/ui.sa` (`ui_*`) is the part of a UI that can be decided without a
window: layout maths, widget state, text metrics, colour and a display list.
A host feeds pointer and key state in and gets numbers and bytes back; the
raster side belongs to `stdlib/canvas.sa`.

```sayanox
use "stdlib/ui.sa"

hold cols = ui_split_cols(ui_rect(10, 20, 300, 200), [1, 2, 1], 10)
show ui_istr(ui_hit(cols, 200, 100))          // 1: the middle column
show ui_istr(ui_button_clicked(2, ui_button_step(2, 1, 0)))   // 1: released inside

hold dl = ui_dl_fill([], ui_colour("#20406080"), ui_rect(4, 8, 100, 20))
dl = ui_dl_text(dl, ui_colour("#FFFFFF"), 8, 12, "hi")
show ui_istr(len(dl))                          // 26: 13-byte fill + 11-byte header + 2 bytes
```

Layout splits are integer: shares are floored and the last slice takes the
remainder, so slices always add back up to the inner width. Easing works in
thousandths, text is one fixed 6x14 monospace metric (wrap moves a word to the
next line unless it is longer than a whole line), and colours are 8-bit
channels with `ui_blend` compositing by source alpha. `ui_readable` is a
per-channel difference heuristic and is **not** WCAG contrast maths.

The display list is a byte format: `1` fill (13 bytes), `2` text (11 + n
bytes), `3` line (13), `4` clip push (9), `5` clip pop (1). `ui_dl_ok` walks it
and refuses unknown opcodes and truncated records; tests parse the bytes back
with an independent reader.

Scope: no window creation, no event queue, no font rasteriser, no image I/O, no
accessibility API and no platform widgets.

## Windows wire formats (2026-12-29)

`stdlib/windows.sa` (`wn_*`) builds and checks the byte layouts Windows itself
consumes, without a Win32 call, a registry handle, a loader or any claim of a
Windows runtime port. Paths stay in `stdlib/winpath.sa`; this module starts at
the bytes.

```sayanox
use "stdlib/windows.sa"

hold pe = wn_pe64([176, 1, 0, 195], 5368709120)   // PE32+ with one .text section
show wn_istr(len(pe))                              // 1024: 512-byte headers + one raw block
show wn_hr_hex(wn_hr(5))                           // "0x80070005"
show wn_sid_text(wn_sid_bin("S-1-5-18"))           // "S-1-5-18"
```

Text is UTF-16LE for printable ASCII only (`wn_utf16`), and command lines follow
the `CommandLineToArgvW` rules: quotes wrap arguments holding a space, tab or
quote, and backslash runs before a quote double (`2n+1` before a quote, `2n` at
the end of a quoted argument). `wn_cmdline` and `wn_env_block` take
newline-separated text because a Sayanox list holds numbers, not strings.

The PE writer emits a 64-byte DOS header with `e_lfanew` at 0x80, the PE
signature, a COFF header, the 240-byte PE32+ optional header (ImageBase
0x140000000, 4096/512 alignment, subsystem 3, `0x0160` DLL characteristics) and
one `.text` section at RVA 0x1000, then fills the folded PE checksum. Tests parse
the result with an independent header reader and recompute the checksum with the
field zeroed.

Scope: no code signing, no relocations, no resource directory, no import-table
linker (only the descriptor/thunk/hint-name byte builders), no DEX/IL, no actual
registry or environment access.

## Byte regular expressions (2026-11-17)

`stdlib/regex.sa` answers "does this text contain that shape, and where" without
leaving Sayanox and without a host regex engine. It matches **bytes**, because a
Sayanox string is a NUL-free byte string: `.` is one byte and a class covers
0..255. Use the text layer (`stdlib/utf8.sa`, `stdlib/ugraph.sa`) first when the
question is about characters rather than the bytes that carry them.

```sayanox
use "stdlib/regex.sa"

hold log = "2026-11-17 INFO worker: job 41 finished"
show rx_text("\\d+ms|\\d+", "took 120ms, retry 41")   // "120ms": the left alternative wins
show rx_span("\\d+", log)                                // [0, 4]: byte offsets, ready to slice
show rx_group("(\\w+): job (\\d+)", log, 2)             // "41"
show rx_replace("(\\w+) (\\w+)", "left right", "\\2 \\1")  // "right left"
show rx_full("[a-z]+", "hello")                           // 1
show rx_valid("(a*)*")                                    // 0: refused, not guessed at
```

### Syntax

| Form | Meaning |
| --- | --- |
| `abc` | literal bytes |
| `.` | any byte except LF (`\n`) |
| `[a-z0-9_]`, `[^abc]` | class, negated class; `]` first is a literal `]` |
| `\d` `\D` `\w` `\W` `\s` `\S` | ASCII classes and their complements |
| `\n` `\r` `\t` `\f` `\v` `\a` `\xHH` | escapes; `\` before punctuation is that punctuation |
| `(x)`, `(?:x)` | capturing and non-capturing group |
| `x|y` | alternation, left preferred |
| `x*` `x+` `x?` | greedy repetition; `x*?` `x+?` `x??` are the lazy forms |
| `x{m}` `x{m,}` `x{m,n}` | counted repetition (m, n <= 64); `?` suffix makes it lazy |
| `^` `$` `\A` `\Z` `\b` `\B` | start, end (also before a final LF), absolute start/end, word boundary/not |

Preference order is Python's backtracking order, not POSIX leftmost-longest:
`a|ab` on `"ab"` matches `"a"`, `a*` is greedy, and `re.fullmatch`'s
backtrack-until-the-end rule is what `rx_full` implements. `\d`, `\w` and `\s`
are the ASCII sets (`re.ASCII`), so the result does not depend on the host
locale or on Unicode tables being present.

### API

Spans are byte offsets, ready to slice; a capture vector is
`2*(groups+1)` numbers where group 0 is the whole match and an unset group is
`-1`. Lists hold numbers only, so the API returns spans and one group's text at a
time instead of a list of strings.

| Call | Answer |
| --- | --- |
| `rx_valid(p)` | 1 when the pattern compiles, 0 when it is refused |
| `rx_find(p, s)` / `rx_find_from(p, s, at)` | `[1, start, end, g0s, g0e, g1s, ...]`, `[0]` no match, `[-1]` refused or out of budget |
| `rx_span(p, s)` / `rx_groups(p, s)` | `[start, end]` / the flat capture vector; `[]` when there is no match |
| `rx_text(p, s)` / `rx_group(p, s, k)` | the matched text / group `k`'s text (`""` when unset) |
| `rx_slice_s(s, a, b)` | `s[a:b]` with Python's clamping, for turning a span into text |
| `rx_search(p, s)` | 1 when a match exists anywhere |
| `rx_match(p, s)` / `rx_full(p, s)` | anchored at 0 / anchored and covering the subject |
| `rx_find_all(p, s)` / `rx_count(p, s)` | flat `[s0, e0, s1, e1, ...]` / how many |
| `rx_replace(p, s, r)` / `rx_replace_first` | text with every / the first match replaced |
| `rx_escape(s)` | a pattern that matches `s` literally |

In a replacement, `&` is the whole match, `\1`..`\9` are group texts, and `\\`
is a literal backslash. `rx_find_all` follows Python's post-3.7 rule: after an
empty match the search resumes at the same offset with an empty match refused,
so a non-empty match may start where the empty one did (`.*?` on `"ab"` yields
`(0,0)`, `(0,1)`, `(1,1)`, `(1,2)`, `(2,2)`).

### Refusals and limits

An engine that silently reinterprets a pattern is worse than one that says no.
`rx_valid` answers 0 and `rx_find`/`rx_find_from` answer `[-1]` for:
backreferences (`\1`), lookaround (`(?=`, `(?!`, `(?<=`, `(?<!`), inline flags
(`(?i)`), named groups,
possessive quantifiers (`x*+`), POSIX classes (`[[:alpha:]]`), unknown letter
escapes (`\q`), a class range whose end is below its start, an unterminated
class or group, a quantifier with nothing to repeat, `{m,n}` with `m > n`, and
an **unbounded** repetition whose body can match the empty string (`(a*)*`,
`(a?)+`) — that last one would loop forever, so it is refused instead of
hanging. The helpers that have no -1 channel are precise about it: `rx_search`,
`rx_match` and `rx_full` answer 0, `rx_span`, `rx_groups` and `rx_find_all`
answer `[]`, and `rx_replace` returns the subject unchanged — the same answer
they give for "no match", which is why `rx_valid` and `rx_find` exist to tell
the two cases apart. `a{,3}`, `a{` and `a{1,2,3}` are literals, the same reading
Python gives them.

Limits are stated: `rx_max_pattern()` 200 bytes, `rx_max_input()` 1024 bytes,
`rx_max_groups()` 16, `rx_max_matches()` 256 per find-all/replace,
`rx_max_repeat()` 64 for one counted repetition, `rx_max_output()` 65,536 bytes
for a replacement result (a longer one is cut at the cap), and `rx_budget()`
250,000 steps per anchored attempt. The VM is a real backtracking
engine, so a pathological pattern can still need exponential time; the step
budget turns that into an answer of -1 instead of a hang, and -1 is reported
apart from "no match". A whole search tries up to `len(subject)+1` offsets, so
the budget is per attempt and not a promise about one `rx_find` call.

### Verification

`selfhost/stdlib_regex_test.sa` carries **288 frozen expectations** plus its
closing sentinel (**289 oracle lines**), and `selfhost/stdlib_regex.want` is the
byte oracle:

| Lines | Oracle |
| --- | --- |
| 64 | pattern acceptance, form by form |
| 92 | first-match spans and captures |
| 20 | anchored match and full match (including fullmatch backtracking) |
| 24 | non-overlapping matches and counts, including the empty-match rule |
| 32 | replacements, `&` and `\1`..`\9` |
| 24 | `rx_escape` and each escaped pattern matching its own text |
| 20 | the refusal contract, hand-written because Python accepts those forms |
| 12 | the limit contract: subject, pattern, match and step caps, pinned |

Everything except the two contract sections is computed outside Sayanox with
Python 3.11's own `re` module in `re.ASCII` mode. Beyond the frozen fixture, the
implementation was fuzzed against the same oracle on 3,520 generated
pattern/subject pairs (spans, capture vectors, anchored, full, find-all) and 720
replacement pairs, with **zero disagreements**; those fuzz corpora are not
tracked. The fixture matches byte for byte on seed-min, gen2 and `native_aot`
through `test-stdlib-next`, and `examples/regex.sa` is a runnable tour whose
output is identical on seed-min, gen2, `native_aot` and `sxc_native`.

**Not** implemented: Unicode-aware classes (`\w` is ASCII even on UTF-8 text),
case-insensitive matching, multiline mode, backreferences, lookaround, named
groups, streaming over a subject larger than the input cap, and a
`rx_split` that would need a list of strings — that list type does not exist
here, so callers split with `rx_find_all` spans plus `rx_slice_s`.

## Sniffing and creating (2026-11-21)

Two gaps in the data layer, both closed the way every other module here is:
a frozen fixture whose expected bytes are computed outside Sayanox, run on four
backends by `test-stdlib-next`.

### `csv.sa`: finding the separator

A CSV file does not declare its delimiter, and a caller that has to guess has
usually hard-coded a comma. `csv_sniff(sample)` answers the delimiter **byte**
that explains a sample, or `-1` when nothing explains it, and
`csv_parse_row_sniff(line, sample)` sniffs and parses in one step so a `-1` never
reaches `csv_parse_row_d`.

```sayanox
use "stdlib/csv.sa"
hold sample = "name\tnote\nwidget\tred, large\n"
show csv_sniff(sample)                          // 9, a TAB
show csv_parse_row_sniff("name\tnote", sample)  // 4:name4:note
```

A row is packed in `csv.sa`'s `<len>:<bytes>` form, so a field may itself
contain a TAB or a comma without confusing the reader.

The rule is mechanical, not statistical, so a wrong guess is reproducible:

* A sample is split at LF, a trailing CR is dropped, and empty lines are
  ignored. At most the first **4096 bytes** and the first **64 non-empty lines**
  are looked at; a caller-supplied bound past the end of the sample is clamped
  to it. More input is not an error, it is simply not examined.
* A candidate matches a line set when **every** line holds the same number of
  unquoted separator bytes, at least one of them, and every line is also a valid
  row under `csv_is_valid_row_d`. A byte is unquoted when it sits outside a
  quoted field, so `"a,b",c` is two fields and not three, and a doubled quote
  inside a field does not end it.
* The winner is the matching candidate with the most unquoted separators in the
  **first** line; a tie keeps the earlier candidate. `csv_sniff` tries
  comma (44), TAB (9), semicolon (59) and pipe (124) in that order;
  `csv_sniff_list(sample, cands)` takes the caller's own list, in the caller's
  order, and skips a candidate `csv_delim_ok` refuses.
* A sample with no candidate separator at all, an unterminated quote, or a line
  that disagrees with the first line's count gives `-1` from `csv_sniff` and
  `""` from `csv_parse_row_sniff`. A one-column file is a **refusal**, not
  evidence for a comma: it is also exactly what a semicolon file with one column
  looks like.

`csv_sep_count`, `csv_line_cut`, `csv_first_line` and `csv_sniff_lines` are
public because a caller may want the pieces (count one line's fields, take the
header, check one candidate delimiter against a document) and because pinning
them is what makes the sniffing rule testable at all. Nothing here looks at file
names, header words or data types. A row that quotes a field in the middle
(`a"b,c`) is refused rather than read as data, so a sample containing such a row
refuses to be sniffed at all -- that is deliberate, and it is why a sniffer
belongs in front of a parser instead of in place of one. `examples/csv_sniff.sa`
is a runnable tour of the four cases above.

### `json_deep.sa`: creating a path, not only replacing one

`jd_set_raw` and its siblings can only touch a member that already exists, so
building a document out of nothing meant hand-writing JSON text. `jd_put_raw`
walks a dotted path, creates the containers that are missing, and sets the leaf:

```sayanox
use "stdlib/json_deep.sa"
show jd_put_raw("{}", "a.b", "1")        // {"a":{"b":1}}
show jd_put_raw("{}", "a.0", "[true]")   // {"a":[[true]]}
show jd_put_raw("[]", "0.x", "\"y\"")    // [{"x":"y"}]
show jd_put_raw("{\"a\": [1, 2]}", "a.2", "3")   // {"a": [1, 2,3]}
```

The container kind is inferred from the way the path indexes into it, which is
the one rule that keeps a dotted path unambiguous: a segment made only of
decimal digits indexes an **array**, any other segment is the key of an
**object** member. A missing array is created with exactly one element, index
`0`; index `3` in an empty array would need three empty slots, so it is refused
rather than silently padded. Appending to an existing array at its length is
allowed, beyond the length is not. Existing members are replaced whole, a
scalar is never retyped into a container, and every other byte of the document —
spacing, `1e2`, `1.50`, `-0`, `\u0062`, trailing whitespace, a duplicate key —
survives untouched, which is why the last example above grows `[1, 2]` into
`[1, 2,3]` instead of reformatting the array. Both inputs must be complete valid JSON, and any refusal
returns the empty string: a segment that is not all digits used against an
array (`a.b`, `a.-1`), an index past the end of an existing array, an index above
0 where a new array has to be created, a scalar in the middle of the path,
`NaN`, `01`, `1e`, a trailing comma, an unterminated string, and a scalar root
addressed below itself. Leading zeros inside an index are **not** a refusal --
`a.01` reads as index 1, because that is what the reader does with it, and both
are pinned. An **empty path** is the one exception
that is not a refusal: it replaces the whole document, through `jd_set_raw`.

`jd_put_raw` shares `jd_seg`, `jd_seg_count` and the byte-level splice of
`jd_set_raw`, and adds `jd_replace_at`, `jd_new_container`, `jd_build_tail`,
`jd_check_path` and `jd_append_child`. Keys containing dots still cannot be
addressed by path; `jd_object_put_raw` takes a raw JSON key spelling for those.
`examples/json_create.sa` builds a document from `{}` one path at a time and
shows the append-at-length, sparse-index, scalar-in-the-way and byte-preservation
cases side by side.

### Verification

| Fixture | Rows | What it pins | Backends |
| --- | --- | --- | --- |
| `selfhost/stdlib_csv_sniff_test.sa` | 106 (`selfhost/stdlib_csv_sniff.want`, 108 lines) | `csv_sep_count` over quoted and unquoted lines, `csv_line_cut` bounds and CR handling, `csv_first_line`, per-delimiter line agreement, the four-candidate winner, tie order, the 64-line and 4096-byte caps, custom candidate lists with an illegal entry, and every refusal path | seed-min, gen2, native_aot, sxc_native |
| `selfhost/stdlib_json_put_test.sa` | 133 (`selfhost/stdlib_json_put.want`, 135 lines) | The `jd_put_raw` documents (creation of objects and arrays, whole-member replacement, byte preservation, every refusal) re-read with the existing `jd_valid`/`jd_num`/`jd_text`/`jd_len`/`jd_flag` readers, plus a length guard on each result | seed-min, gen2, native_aot, sxc_native |

Both `.want` files were produced by a host-side generator that computes the
expected bytes with Python's own `json` module — parse, edit, re-serialise —
**and** splices them byte by byte out of the original document, and both results
must agree before a single line is frozen; the same generator also re-reads every
accepted document through an independent parser. Seven sniffing rows deliberately
disagree with Python's `csv` module (`x,"y` and `a"b,c`: an unterminated quoted
field), which is this codec's documented refusal and is written down as such
instead of being hidden. The fixtures are frozen: nothing regenerates them at
gate time, and `test-stdlib-next` requires all four backends to produce those
exact bytes and to agree with each other.

## Configuration files (2026-11-22)

A `.ini` or `pyproject`-shaped file is the most common thing a program has to
read that is not JSON, and neither `stdlib/json_deep.sa` nor `stdlib/csv.sa`
answers it: a configuration file has sections, an unlabelled `key = value` form,
comments, and values that a CSV reader would split on the comma inside
`select = "E, W"`. `stdlib/ini.sa` reads one into a `stdlib/csv_table.sa` table
and writes it back out.

```sayanox
use "stdlib/csv.sa"
use "stdlib/csv_table.sa"
use "stdlib/ini.sa"
hold cfg = "[deps]\nmath = 0.1.0\n"
show ini_valid(cfg)                          // 1
show ini_count(ini_parse(cfg))               // 1
show ini_value(ini_parse(cfg), "deps", "math")  // 0.1.0
show ini_round_trips(cfg)                    // 1
```

Because the parsed document **is** a table, everything the CSV layer already
does to a table works on a configuration file: `ct_row`, `ct_cell`, `ct_select`
and `ct_filter_eq` answer "every dependency of this file" without `ini.sa`
knowing about the question, and `ini_write` is the inverse direction.

The rules the module documents, each one pinned:

* A line ends at chr(10) and a trailing chr(13) is dropped, so LF and CRLF files
  parse identically (rule 1). An empty line is skipped, and so is a line whose
  first non-space byte is `;` or `#` — a *line*, so a marker inside a value is
  data and there are no inline comments (rule 2).
* `[name]` names a section; only spaces may follow the closing bracket, and a
  header with no name in it is refused, because the default section is spelled by
  writing its members before any header (rule 3, `ini_default_section()`).
* The first `=` splits a member line; a line without one, an empty key, and a key
  holding a bracket or a line byte are refused (rule 4).
* A value that both starts and ends with `chr(34)` loses those bytes and decodes
  `\\`, `\"`, `\n`, `\r`, `\t`; any other backslash inside it is refused, and a
  quote in the middle of a value is ordinary data (rule 5).
* A repeated key in one section and a repeated section header are refused rather
  than resolved, so a reader never silently picks one of two spellings (rule 7).
* Sections are enumerated in order of first appearance with the default section
  first (rule 8), which is what makes `ini_section_at(table, 0)` the empty string
  and `ini_set` put a new default member at the **head** of the table — the place
  `ini_write` prints it, ahead of the first header line.
* `ini_write` quotes a value exactly when the raw bytes would not survive the
  rules above (rule 9), which is why a value may begin with `;` or `#` unquoted,
  and why a comment line read from a file does not come back out: the table has
  nowhere to put it. `ini_round_trips` compares tables, not text, so that last
  loss is visible in `ini_write` and does not make a round trip fail.

Malformed input is refused, never repaired: `ini_parse` gives the single byte
chr(33), which no valid table starts with, and the lookups answer `""` or `-1`
for a table that is not a table. The input is capped at `ini_max_bytes()`
(65536), and the `csv_table.sa` caps apply on top — a document whose members
overflow the 1,024 rows a table can hold is refused outright, not truncated.
That row cap is pinned *where it is imposed*, by the `csv_table.sa` oracle:
reaching it through `ini_parse` needs a document of 1,023 members, and
`ini_parse` pays for every member a scan of the table built so far, which the
table-as-a-string representation copies as it walks (measured on the gen2
build: 0.5 s at 32 members, 3.6 s at 64, 26 s at 128 — cubic, so a cap-sized
document never finishes inside a gate budget). The ini oracle therefore pins
the byte cap at both boundaries and a generated 32-member document, and
`docs/REMAINING_WORK.md` carries the cost. Nothing lower-cases a key or a
section: a file that wants case-insensitive lookups folds both sides through
`stdlib/ucase.sa` at the call site. `examples/ini_config.sa` is a runnable tour
of reading, asking, changing and saving one file.

### Verification

| Fixture | Rows | What it pins | Backends |
| --- | --- | --- | --- |
| `selfhost/stdlib_ini_test.sa` | 1,026 (`selfhost/stdlib_ini.want`, 1,026 lines) | every rule above one line at a time (acceptance and refusal, the 65536-byte cap at both boundaries, a generated 32-member document, and a UTF-8 value that costs more bytes than characters) | seed-min, gen2, native_aot, sxc_native |
| `selfhost/stdlib_ini_write_test.sa` | 335 (`selfhost/stdlib_ini_write.want`, 335 lines) | `ini_set`/`ini_unset`/`ini_drop_section` rebuilt step by step against a model of the same rules and re-read through `ct_row_count`/`ct_cell`, a comment marker inside a value, section order, and a table handed over by `ct_filter_eq` — which has no header row, so no default section is invented for it | seed-min, gen2, native_aot, sxc_native |

Two files because bounded `native_aot` gives a program one slot per top-level
name and one patch slot per call site, and the single fixture passed neither
limit; the pair is the same checks cut at a block boundary.

The expectations were computed outside Sayanox, by a host-side model written
from the rule text and never from the module's output; the accepted documents
were then re-parsed with Python's `configparser` (`RawConfigParser`, strict, `=`
as the only delimiter). 33 documents are accepted by the oracle, 32 agree with
`configparser` member for member, and the one divergence is the documented
default section: members written before any header, which `configparser` refuses
with `MissingSectionHeaderError` and rule 6 reads. Both `.sa` and `.want` are
frozen — nothing regenerates them at gate time — and `test-stdlib-next` requires
all four backends to produce those exact bytes and to agree with each other.

## The 41 former standalone modules gain three-lane fixtures (2026-12-29)

All 41 modules that `test-doc-claims` used to count as standalone/example-only
now have `selfhost/stdlib_<name>_test.sa` plus a frozen `<name>.want`, and
`./sx target test-stdlib-standalone` builds each fixture with seed-min, gen2 and
native_aot and requires the same bytes from all three. The fixtures share one
small helper module, `selfhost/stdlib_fixture_lib.sa` (`fx_eq`, `fx_near`,
`fx_str`, `fx_diff`, `fx_list`, `fx_istr`, `fx_rep`, `fx_done`).

Every pin is an oracle value: textbook arithmetic (gcd, BT.601 luma, Bell
amplitudes), a rule stated in the module header (Gregorian leap years, RLE
counts, MIME table), an independent Python model of an in-tree digest
(`adler32`, `sh_poly(s, 33, 5381)`, `sh_poly(s, 131, 7)`, the vector-real
`sh_poly` embedding), or a documented invariant (XOR involution, MAC tamper
refusal, `q_fidelity(|0>,|0>) = 1`). None of the values were copied out of a
module's own output.

Writing the fixtures exposed real defects, all fixed in this change:

* **Thirteen `adv_*` modules did not compile at all.** `adv_calendar`,
  `adv_color`, `adv_crypto_lite`, `adv_matrix`, `adv_ml`, `adv_net_plus`,
  `adv_parse`, `adv_pipeline`, `adv_structures`, `adv_text2`, `adv_timex` and
  `adv_validate` had been truncated mid-statement (a missing `make` header, a
  `while` header or a trailing `give`), so `./sx native stdlib/<name>.sa`
  refused them. They are now complete and formatted one statement per line.
* **`%` truncates its operands, so `x - x % 1` never floors.** `9.5 % 1` is 0,
  so the widely used `hold f = x - x % 1` idiom was a no-op. It silently broke
  `hug_isqrt` (isqrt(144) was 11.3281), `hug_lower_bound`/`hug_upper_bound`,
  `adv_stats`/`data_analysis` percentiles (p25 of [1,2,3,4] was 1, not 1.75),
  their histograms, `adv_calendar`/`adv_timex` quarters, `adv_timex`
  `at_secs_to_hms` (3661 printed `01:00:01`), `adv_finance` `af_split`,
  `pynuke` `pk_eye` (all zeros) and the multi-qubit gates in `quantum.sa`
  (`q_gate_x` on qubit 1 did nothing). The fixes take the modulo before the
  division, count down with a new `*_floor` helper, or lower the odd bit first
  (`(lo + hi - (lo + hi) % 2) / 2`).
* **`adv_compress` `acm_rle_enc` looped forever on a run of ten or more** and
  never split runs, because the counter update lived inside a `when` that the
  loop could not leave. It now caps at nine (`aaaaaaaaaaaa` -> `a9a3`).
* **`adv_graph_plus` crashed on an empty graph** (`g[0]` on `[]`); `gp_edge`,
  `gp_set`, `gp_degree` and `gp_bfs` now return early.
* **`pynuke pk_strip` was a stub** that returned its input ("Simplified: return
  as-is for now") and `pk_json_get_field` appended the `"`/`,`/`}` delimiter
  before testing it, so `{"a":5}` yielded `5}` and string values yielded `""`.
  Both were rewritten (quoted values included).
* **`web_real web_trim` was the same stub**, and `web_cookie_parse` delegated to
  the `&`-terminated form parser, so `a=1; b=2` returned `1; b=2` for `a`.
* **`data_analysis da_fill_mean` filled with the mean including the null
  placeholder** instead of the mean of the live values that `da_drop_null`
  keeps; `[1,0,3]` now fills with 2, not 1.3333.
* **`guardian_real guard_path_normalize` left `./` segments in place**; only
  `..` was refused.

### What the min profile refuses, and how these modules were adapted

Seed-min and gen2 share the pure-min frontend, so every module in this batch had
to be written in the subset it accepts. Each rule below cost at least one module
a failing stage until it was fixed; they are the checklist for the next fixture:

* **Only comparisons inside parentheses.** `(a[i] - 48)` is refused
  ("numeric operator requires numeric operands" or "unexpected ... in a
  parenthesized expression": no arithmetic, no subscripts, no strings). The
  arithmetic is hoisted into named locals placed *after* the guard that guards
  them, so an `otherwise` branch still sees its variables.
* **One statement per line.** `when c { give 1 }`, `when c { hold x = 1 }` and
  `make f(a: num) -> num { give a + 1 }` are all rejected, as is a call whose
  arguments span two lines. Blocks open on the header line and every `}` sits
  alone; 300+ inline blocks and 24 continued calls in this batch were expanded.
* **No identifier starting with `__`.** `hold __h0 = s[i] - 48` compiles into
  nonsense (`hold __h0 = 3` then `v2 + __h0` reports "string expression"), so the
  hoisted temporaries from the batch are named `hx0`, `hx1`, ... instead.
* **No literal newline inside a string.** `concat(out, "` + newline + `  ")` is
  "unterminated string" for these lanes and a broken `sx_cat` macro for gen2;
  `"\n  "` is the spelling that survives all three.
* **No `numstr`/`sh_istr`/`istr` builtin.** Fourteen modules used `sh_istr` and
  three used `numstr` for their integer counters; each now defines a local
  `<module>_istr` (same digits, same `-` sign) and `quantum`/`ibm_quantum_real`
  add a `<module>_fstr` for the small fractional text in rotation angles and
  probabilities, built from comparison and subtraction because `%` truncates.
* **No `concat` nested inside a literal-first `concat`.** The emitter maps
  `concat("lit", x)` to the two-argument `sx_cat` macro, so
  `concat("class=\"", concat(cls, "\""))` left a bare `concat(...)` call and
  `gcc -Werror=implicit-function-declaration` failed; the inner call is hoisted.
* **No `+` between a number and a string-indexed byte.**
  `s[i] + key[i % len(key)]` types the right side as a string, so `pynuke`
  `pk_encrypt`/`pk_decrypt` normalise each byte with `- 0` first.

The `os_real` fixture writes under `/tmp/sx_os_real_*`; the `/proc` and `/etc`
readers are exercised but not pinned, because their values belong to the host.

## PBKDF2, HMAC-SHA256, AES-GCM, Bech32, JWT and RIPEMD-160 (2026-12-31)

Six more crypto modules, all pure `.sa` with no file, socket, clock or process
builtin, each with a `selfhost/stdlib_<name>_test.sa` oracle whose `.want` is a
byte-exact copy of a verified native run. Seed-min, gen2 and native_aot must
produce those exact bytes.

* `stdlib/hmac_sha256.sa` (`hmac_sha256`, `hmac256_*`) -- RFC 2104 HMAC over
  SHA-256: 64-byte block, over-long keys hashed first, pads XORed byte by byte.
  PBKDF2 and JWT both build on it.
* `stdlib/pbkdf2.sa` (`pbkdf2_*`) -- RFC 8018 section 5.2 over HMAC-SHA-256 and
  HMAC-SHA-512. Iterations are capped at 200,000 and the derived key at 1,024
  bytes; the fixture stays inside a gate budget by pinning one-to-ten-iteration
  vectors rather than the 4,096-iteration convention. PBKDF2 is compute-hard
  only: no scrypt, no Argon2, no memory-hard option, and none is claimed.
* `stdlib/aes_gcm.sa` (`gcm_*`) -- NIST SP 800-38D AEAD on top of
  `stdlib/aes.sa`. Only 96-bit nonces and 128-bit tags are supported; the
  general-nonce and truncated-tag modes are refused rather than guessed. GHASH
  is a straightforward bit-by-bit GF(2^128) multiply: correct and short, not
  table-based and not constant time.
* `stdlib/bech32.sa` (`bech32_*`) -- BIP-173 Bech32 and BIP-350 Bech32m. The
  two differ only in the constant the BCH checksum is XORed with, so one
  `bech32_assemble` serves both. Address policy (witness versions, program
  lengths, chain validation) is explicitly out of scope.
* `stdlib/jwt.sa` (`jwt_*`) -- JWS compact serialisation with HS256/HS384/HS512.
  The header is written by the module, the payload is opaque text (JSON parsing
  is `stdlib/json.sa`'s job), and `alg: none` is refused. No asymmetric
  algorithm, no JWE, no claim validation.
* `stdlib/ripemd160.sa` (`rmd_*`) -- RIPEMD-160, the hash Base58Check addresses
  in the wider Bitcoin ecosystem are built on. It is a legacy 160-bit hash;
  nothing here recommends it for new designs.

Bugs found while pinning these fixtures, all fixed before this landed:

* **PBKDF2 fixtures vs. `push` aliasing**: `rmd_pad` read `len(msg)` *after*
  padding the caller's list in place, so the length field described the padded
  buffer (448 bits instead of 0) and every RIPEMD-160 digest was wrong. The byte
  count is now read before padding.
* **AES-GCM bit extraction**: `gcm_bit` divided a byte down to a place value
  without taking it modulo 2, so a byte with several bits set answered its
  quotient instead of one bit; single-bit test vectors passed while every real
  ciphertext failed. The module now takes the bit modulo 2.
* **AES-GCM GHASH shift direction**: the halving step carried the low bit of
  byte `j+1` into byte `j`, which is the little-endian convention; GCM numbers
  bits big-endian, so the carry has to come from byte `j-1`.
* **Bech32 regrouping**: `bech32_convert_bits` extracted `(acc >> bits)` without
  masking to the target width, and its no-padding check tested divisibility
  instead of requiring the leftover bits to be zero.
* **Bech32 validation**: the decoder accepted a control-character HRP because
  only the encoder checked the 33..126 range, and the total-length check counted
  the six checksum groups twice. Both are pinned now.
