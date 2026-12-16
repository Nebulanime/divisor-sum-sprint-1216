import os
import sys
from math import gcd, isqrt


def _build_primes(limit):
    sieve = bytearray([1]) * (limit + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            start = i * i
            sieve[start::i] = bytearray(len(range(start, limit + 1, i)))
    return [i for i in range(2, limit + 1) if sieve[i]]


_PRIMES = _build_primes(1000)
_PROD = 1
for _p in _PRIMES:
    _PROD *= _p
_PRIME_SET = tuple(_PRIMES)

_MASK64 = (1 << 64) - 1
_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
_TINY = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def _splitmix(x):
    x = (x + 0x9E3779B97F4A7C15) & _MASK64
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK64
    return z ^ (z >> 31)


def is_prime(n):
    if n < 2:
        return False
    for p in _TINY:
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    bases = (2, 3, 5, 7) if n < 3215031751 else _BASES
    for a in bases:
        a %= n
        if not a:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n):
    if n & 1 == 0:
        return 2
    if n % 3 == 0:
        return 3
    attempt = 0
    while True:
        seed = _splitmix(n + attempt * 0x2545F4914F6CDD1D)
        c = seed % (n - 1) + 1
        y = _splitmix(seed) % (n - 1) + 1
        g = r = q = 1
        ys = y
        x = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = r - k
                if lim > 128:
                    lim = 128
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += lim
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
            if g == n:
                attempt += 1
                continue
        return g


def factor(n):
    parts = []
    tz = (n & -n).bit_length() - 1
    if tz:
        parts.extend([2] * tz)
        n >>= tz
    if n > 1:
        g = gcd(n, _PROD)
        if g != 1:
            for p in _PRIME_SET:
                if n % p == 0:
                    while n % p == 0:
                        n //= p
                        parts.append(p)
                if n == 1:
                    break
                if p * p > n:
                    break
    if n > 1:
        prime_seen = {}
        stack = [n]
        while stack:
            m = stack.pop()
            pr = prime_seen.get(m)
            if pr is None:
                pr = is_prime(m)
                prime_seen[m] = pr
            if pr:
                parts.append(m)
                continue
            r = isqrt(m)
            if r * r == m:
                stack.append(r)
                stack.append(r)
                continue
            c = int(m ** (1.0 / 3.0))
            while c * c * c > m:
                c -= 1
            while (c + 1) * (c + 1) * (c + 1) <= m:
                c += 1
            if c * c * c == m:
                stack.append(c)
                stack.append(c)
                stack.append(c)
                continue
            d = pollard(m)
            stack.append(d)
            stack.append(m // d)
    return parts


def sigma(n, cache):
    got = cache.get(n)
    if got is not None:
        return got
    counts = {}
    for p in factor(n):
        counts[p] = counts.get(p, 0) + 1
    total = 1
    for p, e in counts.items():
        total *= (pow(p, e + 1) - 1) // (p - 1)
    cache[n] = total
    return total


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(in_dir)
    if not names:
        return
    name = names[0]
    for cand in names:
        if cand.endswith(".in"):
            name = cand
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read().split()
    if not data:
        return
    count = int(data[0])
    cache = {}
    out = []
    append = out.append
    for tok in data[1:count + 1]:
        append(str(sigma(int(tok), cache)))
    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w") as fh:
        fh.write("\n".join(out))
        fh.write("\n")


if __name__ == "__main__":
    main()
