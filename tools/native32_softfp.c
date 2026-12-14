// Integer-only IEEE-754 binary64 support used by the RV64IM native32 backend.
//
// This file is the readable source for the small position-independent helper
// encoded in tools/native32_softfp_words.sa.  The helper intentionally uses no
// floating-point C operators: its RV64 code is valid for RV64IM (no F or D
// extension).  The AArch64 backend uses hardware FP instructions for arithmetic
// and shares only the integer-only %g formatter.
//
// Helper ABI:
//   uint64_t native32_softfp_eval(uint32_t op, uint64_t a, uint64_t b)
//   int32_t  native32_softfp_format(uint64_t bits, char *out)
//
// eval op values are native32 operator codes: 1 +, 2 -, 3 *, 4 %, 5 ==,
// 6 !=, 7 <, 8 <=, 9 >, 10 >=, 11 /, 12 unary negate, 13 signed i32 -> f64,
// 14 f64 -> signed i32 (toward zero), 15 f64 -> signed i64 (toward zero).
// A modulo conversion fault (zero divisor or INT64_MIN % -1) returns the
// reserved NaN bit pattern 0x7ff8000000000051; no valid remainder can produce
// NaN, so the caller can turn that result into the native32 exit-1 trap.

#include <stdint.h>

#define SF_SIGN       UINT64_C(0x8000000000000000)
#define SF_EXP        UINT64_C(0x7ff0000000000000)
#define SF_FRAC       UINT64_C(0x000fffffffffffff)
#define SF_HIDDEN     UINT64_C(0x0010000000000000)
#define SF_INF        UINT64_C(0x7ff0000000000000)
#define SF_QNAN       UINT64_C(0x7ff8000000000000)
#define SF_MOD_ERROR  UINT64_C(0x7ff8000000000051)

typedef unsigned __int128 sf_u128;

typedef struct {
  uint64_t sig;
  int32_t exp;
  uint32_t sign;
  uint32_t kind; // 0 finite nonzero, 1 zero, 2 infinity, 3 NaN
} sf_parts;

static uint32_t sf_msb64(uint64_t x) {
  uint32_t n = 0;
  while (x >>= 1) ++n;
  return n;
}

static sf_parts sf_decode(uint64_t bits) {
  sf_parts p;
  uint32_t ef = (uint32_t)((bits >> 52) & 2047);
  uint64_t frac = bits & SF_FRAC;
  p.sign = (uint32_t)(bits >> 63);
  p.sig = 0;
  p.exp = 0;
  p.kind = 0;
  if (ef == 2047) {
    p.kind = frac ? 3 : 2;
    return p;
  }
  if (ef == 0) {
    if (frac == 0) {
      p.kind = 1;
      return p;
    }
    uint32_t top = sf_msb64(frac);
    uint32_t sh = 52 - top;
    p.sig = frac << sh;
    p.exp = -1022 - (int32_t)sh;
    return p;
  }
  p.sig = SF_HIDDEN | frac;
  p.exp = (int32_t)ef - 1023;
  return p;
}

static uint64_t sf_shr_jam64(uint64_t x, uint32_t n) {
  if (n == 0) return x;
  if (n >= 64) return x ? 1 : 0;
  return (x >> n) | ((x << (64 - n)) != 0);
}

static uint64_t sf_round_pack(uint32_t sign, int32_t exp, uint64_t ext) {
  uint64_t signbit = (uint64_t)sign << 63;
  if (ext == 0) return signbit;
  if (exp < -1022) {
    uint32_t shift = (uint32_t)(-1022 - exp);
    ext = sf_shr_jam64(ext, shift);
    exp = -1022;
  }

  uint32_t tail = (uint32_t)(ext & 7);
  uint64_t sig = ext >> 3;
  if (tail > 4 || (tail == 4 && (sig & 1))) ++sig;
  if (sig >= (SF_HIDDEN << 1)) {
    sig >>= 1;
    ++exp;
  }
  if (exp > 1023) return signbit | SF_INF;
  if (sig == 0) return signbit;

  if (exp == -1022 && sig < SF_HIDDEN) {
    return signbit | sig;
  }
  return signbit | ((uint64_t)(exp + 1023) << 52) | (sig & SF_FRAC);
}

static uint64_t sf_add(uint64_t a, uint64_t b) {
  sf_parts x = sf_decode(a), y = sf_decode(b);
  if (x.kind == 3 || y.kind == 3) return SF_QNAN;
  if (x.kind == 2 || y.kind == 2) {
    if (x.kind == 2 && y.kind == 2 && x.sign != y.sign) return SF_QNAN;
    return (x.kind == 2 ? a : b) & (SF_SIGN | SF_INF);
  }
  if (x.kind == 1 && y.kind == 1) {
    return (x.sign && y.sign) ? SF_SIGN : 0;
  }
  if (x.kind == 1) return b;
  if (y.kind == 1) return a;

  if (x.exp < y.exp || (x.exp == y.exp && x.sig < y.sig)) {
    sf_parts t = x; x = y; y = t;
  }
  uint32_t diff = (uint32_t)(x.exp - y.exp);
  uint64_t xa = x.sig << 3;
  uint64_t ya = sf_shr_jam64(y.sig << 3, diff);
  uint64_t z;
  uint32_t sign;
  int32_t exp = x.exp;
  if (x.sign == y.sign) {
    z = xa + ya;
    sign = x.sign;
    if (z & (UINT64_C(1) << 56)) {
      z = sf_shr_jam64(z, 1);
      ++exp;
    }
  } else {
    z = xa - ya;
    sign = x.sign;
    if (z == 0) return 0; // round-to-nearest cancellation is +0
    while ((z & (UINT64_C(1) << 55)) == 0) {
      z <<= 1;
      --exp;
    }
  }
  return sf_round_pack(sign, exp, z);
}

static uint64_t sf_mul(uint64_t a, uint64_t b) {
  sf_parts x = sf_decode(a), y = sf_decode(b);
  uint32_t sign = x.sign ^ y.sign;
  uint64_t signbit = (uint64_t)sign << 63;
  if (x.kind == 3 || y.kind == 3) return SF_QNAN;
  if ((x.kind == 2 && y.kind == 1) || (y.kind == 2 && x.kind == 1)) return SF_QNAN;
  if (x.kind == 2 || y.kind == 2) return signbit | SF_INF;
  if (x.kind == 1 || y.kind == 1) return signbit;

  sf_u128 prod = (sf_u128)x.sig * (sf_u128)y.sig;
  uint32_t shift;
  int32_t exp = x.exp + y.exp;
  if ((prod >> 105) != 0) {
    shift = 50;
    ++exp;
  } else {
    shift = 49;
  }
  uint64_t ext = (uint64_t)(prod >> shift);
  sf_u128 mask = (((sf_u128)1) << shift) - 1;
  if ((prod & mask) != 0) ext |= 1;
  return sf_round_pack(sign, exp, ext);
}

static uint64_t sf_div(uint64_t a, uint64_t b) {
  sf_parts x = sf_decode(a), y = sf_decode(b);
  uint32_t sign = x.sign ^ y.sign;
  uint64_t signbit = (uint64_t)sign << 63;
  if (x.kind == 3 || y.kind == 3) return SF_QNAN;
  if ((x.kind == 2 && y.kind == 2) || (x.kind == 1 && y.kind == 1)) return SF_QNAN;
  if (x.kind == 2 || y.kind == 1) return signbit | SF_INF;
  if (x.kind == 1 || y.kind == 2) return signbit;

  int32_t exp = x.exp - y.exp;
  uint64_t rem;
  if (x.sig >= y.sig) {
    rem = x.sig - y.sig;
  } else {
    rem = (x.sig << 1) - y.sig;
    --exp;
  }
  uint64_t ext = UINT64_C(1) << 55;
  for (int32_t bit = 54; bit >= 0; --bit) {
    rem <<= 1;
    if (rem >= y.sig) {
      rem -= y.sig;
      ext |= UINT64_C(1) << bit;
    }
  }
  if (rem != 0) ext |= 1; // sticky bit for the exact rational remainder
  return sf_round_pack(sign, exp, ext);
}

static uint64_t sf_from_i64(int64_t value) {
  uint32_t sign = value < 0;
  uint64_t mag = sign ? (uint64_t)(0 - (uint64_t)value) : (uint64_t)value;
  if (mag == 0) return 0;
  uint32_t top = sf_msb64(mag);
  uint64_t sig;
  int32_t exp = (int32_t)top;
  if (top <= 52) {
    sig = mag << (52 - top);
  } else {
    uint32_t shift = top - 52;
    sig = mag >> shift;
    uint64_t rem = mag & ((UINT64_C(1) << shift) - 1);
    uint64_t half = UINT64_C(1) << (shift - 1);
    if (rem > half || (rem == half && (sig & 1))) ++sig;
    if (sig >= (SF_HIDDEN << 1)) {
      sig >>= 1;
      ++exp;
    }
  }
  return ((uint64_t)sign << 63) | ((uint64_t)(exp + 1023) << 52) | (sig & SF_FRAC);
}

static int64_t sf_to_i64(uint64_t bits) {
  sf_parts p = sf_decode(bits);
  if (p.kind >= 2) return INT64_MIN;
  if (p.kind == 1 || p.exp < 0) return 0;
  if (p.exp > 63) return INT64_MIN;

  uint64_t mag;
  if (p.exp >= 52) {
    mag = p.sig << (uint32_t)(p.exp - 52);
  } else {
    mag = p.sig >> (uint32_t)(52 - p.exp);
  }
  if (p.sign) {
    if (mag > (UINT64_C(1) << 63)) return INT64_MIN;
    return (int64_t)(0 - mag);
  }
  if (mag > INT64_MAX) return INT64_MIN;
  return (int64_t)mag;
}

static int32_t sf_to_i32(uint64_t bits) {
  sf_parts p = sf_decode(bits);
  if (p.kind >= 2) return INT32_MIN;
  if (p.kind == 1 || p.exp < 0) return 0;
  if (p.exp > 31) return INT32_MIN;

  uint64_t mag;
  if (p.exp >= 52) {
    mag = p.sig << (uint32_t)(p.exp - 52);
  } else {
    mag = p.sig >> (uint32_t)(52 - p.exp);
  }
  if (p.sign) {
    if (mag > (UINT64_C(1) << 31)) return INT32_MIN;
    return (int32_t)(uint32_t)(0 - mag);
  }
  if (mag > INT32_MAX) return INT32_MIN;
  return (int32_t)mag;
}

static int sf_is_nan(uint64_t x) {
  return (x & SF_EXP) == SF_EXP && (x & SF_FRAC) != 0;
}

static int sf_compare(uint64_t a, uint64_t b) {
  if (sf_is_nan(a) || sf_is_nan(b)) return 2; // unordered
  uint64_t aa = a & ~SF_SIGN, bb = b & ~SF_SIGN;
  if (aa == 0 && bb == 0) return 0;
  uint32_t sa = (uint32_t)(a >> 63), sb = (uint32_t)(b >> 63);
  if (sa != sb) return sa ? -1 : 1;
  if (aa == bb) return 0;
  if (sa == 0) return aa < bb ? -1 : 1;
  return aa > bb ? -1 : 1;
}

static uint64_t sf_mod(uint64_t a, uint64_t b) {
  int64_t x = sf_to_i64(a), y = sf_to_i64(b);
  if (y == 0 || (x == INT64_MIN && y == -1)) return SF_MOD_ERROR;
  int64_t rem = x % y;
  return sf_from_i64(rem);
}

uint64_t native32_softfp_eval(uint32_t op, uint64_t a, uint64_t b) {
  if (op == 1) return sf_add(a, b);
  if (op == 2) return sf_add(a, b ^ SF_SIGN);
  if (op == 3) return sf_mul(a, b);
  if (op == 4) return sf_mod(a, b);
  if (op == 11) return sf_div(a, b);
  if (op == 12) return a ^ SF_SIGN;
  if (op == 13) return sf_from_i64((int32_t)a);
  if (op == 14) return (uint64_t)(int64_t)sf_to_i32(a);
  if (op == 15) return (uint64_t)sf_to_i64(a);

  int cmp = sf_compare(a, b);
  if (op == 5) return cmp == 0;
  if (op == 6) return cmp != 0;
  if (op == 7) return cmp == -1;
  if (op == 8) return cmp == -1 || cmp == 0;
  if (op == 9) return cmp == 1;
  if (op == 10) return cmp == 1 || cmp == 0;
  return 0;
}

static uint64_t sf_pow10(uint32_t n) {
  const uint64_t ten = UINT64_C(0x4024000000000000);
  uint64_t acc = UINT64_C(0x3ff0000000000000);
  uint64_t base = ten;
  while (n != 0) {
    if (n & 1) acc = sf_mul(acc, base);
    n >>= 1;
    if (n != 0) base = sf_mul(base, base);
  }
  return acc;
}

static uint64_t sf_round_positive_integer(uint64_t bits) {
  sf_parts p = sf_decode(bits);
  if (p.kind == 1 || p.exp < -1) return 0;
  if (p.exp == -1) {
    // In the formatter this is only used for values >= 100000, but keep the
    // helper total and correctly handle [0.5, 1).
    return p.sig == SF_HIDDEN ? 0 : 1;
  }
  if (p.exp >= 52) return p.sig << (uint32_t)(p.exp - 52);
  uint32_t shift = (uint32_t)(52 - p.exp);
  uint64_t integer = p.sig >> shift;
  uint64_t rem = p.sig & ((UINT64_C(1) << shift) - 1);
  uint64_t half = UINT64_C(1) << (shift - 1);
  if (rem > half || (rem == half && (integer & 1))) ++integer;
  return integer;
}

static uint32_t sf_write_u32(uint32_t value, char *out, uint32_t at) {
  char rev[10];
  uint32_t n = 0;
  do {
    uint32_t q = value / 10;
    rev[n++] = (char)('0' + (value - q * 10));
    value = q;
  } while (value != 0);
  while (n != 0) out[at++] = rev[--n];
  return at;
}

static int32_t sf_format_finite(uint64_t bits, char *out) {
  uint32_t sign = (uint32_t)(bits >> 63);
  uint64_t mag = bits & ~SF_SIGN;
  uint32_t at = 0;
  if (sign) out[at++] = '-';
  if ((mag & ~SF_SIGN) == 0) {
    out[at++] = '0';
    return (int32_t)at;
  }

  sf_parts p = sf_decode(mag);
  int32_t e2 = p.exp;
  // floor(e2 * log10(2)); 78913 / 2^18 differs from log10(2) by less
  // than 8e-7, so the scaled value needs at most one exact decade correction.
  int32_t numer = e2 * 78913;
  int32_t e10 = numer / 262144;
  if (numer < 0 && numer % 262144 != 0) --e10;

  uint64_t scaled;
  if (e10 >= 0) {
    scaled = sf_div(mag, sf_pow10((uint32_t)e10));
  } else {
    uint32_t n = (uint32_t)(0 - e10);
    if (n <= 308) {
      scaled = sf_mul(mag, sf_pow10(n));
    } else {
      scaled = sf_mul(sf_mul(mag, sf_pow10(308)), sf_pow10(n - 308));
    }
  }

  const uint64_t one = UINT64_C(0x3ff0000000000000);
  const uint64_t ten = UINT64_C(0x4024000000000000);
  while (sf_compare(scaled, ten) >= 0) {
    scaled = sf_div(scaled, ten);
    ++e10;
  }
  while (sf_compare(scaled, one) < 0) {
    scaled = sf_mul(scaled, ten);
    --e10;
  }

  uint64_t q64 = sf_round_positive_integer(sf_mul(scaled, UINT64_C(0x40f86a0000000000)));
  uint32_t q = (uint32_t)q64;
  if (q >= 1000000) {
    q = 100000;
    ++e10;
  }
  char digits[6];
  for (int32_t i = 5; i >= 0; --i) {
    uint32_t quot = q / 10;
    digits[i] = (char)('0' + (q - quot * 10));
    q = quot;
  }
  uint32_t used = 6;
  while (used > 1 && digits[used - 1] == '0') --used;

  if (e10 < -4 || e10 >= 6) {
    out[at++] = digits[0];
    if (used > 1) {
      out[at++] = '.';
      for (uint32_t i = 1; i < used; ++i) out[at++] = digits[i];
    }
    out[at++] = 'e';
    int32_t exp = e10;
    if (exp < 0) {
      out[at++] = '-';
      exp = -exp;
    } else {
      out[at++] = '+';
    }
    if (exp < 10) out[at++] = '0';
    at = sf_write_u32((uint32_t)exp, out, at);
    return (int32_t)at;
  }

  int32_t point = e10 + 1;
  if (point <= 0) {
    out[at++] = '0';
    out[at++] = '.';
    for (int32_t i = 0; i < -point; ++i) out[at++] = '0';
    for (uint32_t i = 0; i < used; ++i) out[at++] = digits[i];
    return (int32_t)at;
  }
  if ((uint32_t)point >= used) {
    for (uint32_t i = 0; i < used; ++i) out[at++] = digits[i];
    for (int32_t i = (int32_t)used; i < point; ++i) out[at++] = '0';
    return (int32_t)at;
  }
  for (int32_t i = 0; i < point; ++i) out[at++] = digits[i];
  if ((uint32_t)point < used) {
    out[at++] = '.';
    for (uint32_t i = (uint32_t)point; i < used; ++i) out[at++] = digits[i];
  }
  return (int32_t)at;
}

int32_t native32_softfp_format(uint64_t bits, char *out) {
  uint64_t exp = bits & SF_EXP;
  uint64_t frac = bits & SF_FRAC;
  uint32_t sign = (uint32_t)(bits >> 63);
  if (exp == SF_EXP) {
    uint32_t at = 0;
    if (sign) out[at++] = '-';
    const char *word = frac ? "nan" : "inf";
    out[at++] = word[0];
    out[at++] = word[1];
    out[at++] = word[2];
    return (int32_t)at;
  }
  return sf_format_finite(bits, out);
}
