"""Schnorr signatures over RFC 3526 group 14 (2048-bit MODP, prime-order subgroup), standard library only.

Used where an HMAC is not enough because its key must be stored where any process of the user can read it: the
LinkedIn host's yes (06_LinkedIn permissions) and the owner's own decisions (smm_core.owner, round 3). A PIN derives,
with scrypt and its own salt, a private number x that is NEVER stored; only the public y = g^x mod p is kept. Without
the PIN nobody can make a valid signature. Limit: y (and so the PIN) can be guessed offline by whoever can read the
file that holds y; a long PIN (a passphrase) makes that impractical."""
from __future__ import annotations

import hashlib
import secrets

P = int("FFFFFFFFFFFFFFFFC90FDAA22168C234C4C6628B80DC1CD129024E088A67CC74020BBEA63B139B22514A08798E3404DDEF9519B3CD3A431B302B0A6DF25F14374FE1356D6D51C245E485B576625E7EC6F44C42E9A637ED6B0BFF5CB6F406B7EDEE386BFB5A899FA5AE9F24117C4B1FE649286651ECE45B3DC2007CB8A163BF0598DA48361C55D39A69163FA8FD24CF5F83655D23DCA3AD961C62F356208552BB9ED529077096966D670C354E4ABC9804F1746C08CA18217C32905E462E36CE3BE39E772C180E86039B2783A2EC07A28FB5C55DF06F4C52C9DE2BCBF6955817183995497CEA956AE515D2261898FA051015728E5A8AACAA68FFFFFFFFFFFFFFFF", 16)
Q = (P - 1) // 2
G = 4                                     # 2^2: a square, so it generates the subgroup of prime order Q
KDF_N, KDF_R, KDF_P = 2 ** 17, 8, 1


_GROUP_OK: dict = {}


def in_group(y: int) -> bool:
    """y is an element of the prime-order subgroup (no small-subgroup or non-member key). Remembered per process (round
    4 B perf: it ran a full 2048-bit exponentiation on every row)."""
    v = _GROUP_OK.get(y)
    if v is None:
        v = 1 < y < P - 1 and pow(y, Q, P) == 1
        if len(_GROUP_OK) < 64:
            _GROUP_OK[y] = v
    return v


_W = 4                                     # fixed-base comb for g: (2048 / 4) rows of 2^4 entries (round 6: cheaper to build per process)
_COMB: list = []


def _comb(rows: int | None = None) -> list:
    """The table, grown only as far as the exponents asked so far need (round 6 perf: a new process that checks a few
    short exponents no longer builds the whole table)."""
    want = (P.bit_length() + _W - 1) // _W if rows is None else rows
    base = _COMB[-1][-1] * _COMB[-1][1] % P if _COMB else G      # base^(2^W) of the last row built
    while len(_COMB) < want:
        row = [1] * (1 << _W)
        for j in range(1, 1 << _W):
            row[j] = row[j - 1] * base % P
        _COMB.append(row)
        base = row[-1] * base % P              # base^(2^W)
    return _COMB


def gpow(e: int) -> int:
    """g^e mod p with the precomputed comb (round 4 B perf: about 10x faster than pow for a 2048-bit exponent)."""
    e %= Q
    t = _comb((e.bit_length() + _W - 1) // _W) if len(_COMB) * _W < e.bit_length() else _COMB
    acc, i, mask = 1, 0, (1 << _W) - 1
    while e:
        d = e & mask
        if d:
            acc = acc * t[i][d] % P
        e >>= _W
        i += 1
    return acc


def derive(pin: str, salt: bytes, label: bytes, n: int | None = None) -> int:
    d = hashlib.scrypt(pin.encode(), salt=label + b"|" + salt, n=n or KDF_N, r=KDF_R, p=KDF_P, dklen=64,
                       maxmem=256 * 1024 * 1024)
    return int.from_bytes(d, "big") % (Q - 1) + 1


def public(x: int) -> int:
    return gpow(x)


def fingerprint(y: int) -> str:
    return hashlib.sha256(f"{y:x}".encode()).hexdigest()[:16]


def _h(*parts) -> int:
    return int.from_bytes(hashlib.sha256("|".join(str(x) for x in parts).encode()).digest(), "big") % Q


def sign(x: int, msg: str) -> str:
    k = secrets.randbelow(Q - 1) + 1
    r = gpow(k)
    e = _h(r, msg)
    return f"{e:x}.{(k + e * x) % Q:x}"


def verify(y: int, msg: str, sig: str) -> bool:
    try:
        e_hex, s_hex = str(sig).split(".")
        e, sv = int(e_hex, 16), int(s_hex, 16)
    except (ValueError, AttributeError):
        return False
    if not (0 < e < Q and 0 < sv < Q) or not in_group(y):
        return False
    r = (gpow(sv) * pow(y, -e, P)) % P               # g^s * y^-e: e is a 256-bit hash, so y^-e is a short exponent
    return _h(r, msg) == e
