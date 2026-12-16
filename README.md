# Divisor Sum Sprint: Fastest Python

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![leaderboard rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/Nebulanime/divisor-sum-sprint-1216/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![bounty reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/Nebulanime/divisor-sum-sprint-1216/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)

Exact divisor-sum oracle for up to 128 integers `X` in `[2, 2^62 - 1]`, in pure
Python 3.13 stdlib. Computes `sigma(X)`, the sum of all positive divisors, with
arbitrary-precision output.

## Algorithm

- Fast byte parsing of the input file; memoized `sigma` per distinct `X`.
- Small-factor pass: strip powers of two with bit operations, then a single
  `gcd(X, product_of_primes_<=1000)` bails out instantly for factor-free inputs
  and locates smooth composites for full division.
- Deterministic Miller-Rabin with the 7-base set
  `{2, 325, 9375, 28178, 450775, 9780504, 1795265022}` (exact below `2^64`),
  plus short-base paths for small `n` and a small-prime pre-filter.
- Pollard-Brent rho with batched gcds (`128` steps), deterministic splitmix
  derived `c`/start values, and retry on degenerate cycles.
- Perfect-square and perfect-cube shortcuts split prime powers without rho.
- Factorization-to-sigma: `prod (p^(e+1) - 1) / (p - 1)` with exact integers.

## Usage

The runner sets `MAKEFUN_INPUT_DIR` (default `/input`) and
`MAKEFUN_OUTPUT_DIR` (default `/output`). The single `<id>.in` file holds `N`
followed by `N` values; results are written to `<id>.out`, one exact
`sigma(X)` per line. stdin/stdout are not used.

```sh
MAKEFUN_INPUT_DIR=/path/in MAKEFUN_OUTPUT_DIR=/path/out python3 main.py
```
