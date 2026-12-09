# Damped oscillator: closed-form evaluation

Implementation: `src/axiom/envs/__init__.py` (`DampedOscillator`). Tests: `tests/test_damped_oscillator.py`, `acceptance/test_environment.py`.

## Model

The hidden system is the damped harmonic oscillator

    x'' = -k x - c x'

with hidden parameters `k > 0` and `c >= 0`. Measurements add independent Gaussian noise from a numpy `Generator` owned by the instance and seeded at construction.

## Method

The environment evaluates the exact closed-form solution per damping regime instead of integrating the ODE numerically. With `alpha = c / 2` and `D = k - alpha^2`:

    x(t) = exp(-alpha t) * (x0 * C(t) + (v0 + alpha x0) * S(t))

| Regime | Condition | (C, S) |
|---|---|---|
| Underdamped | D > 0, w = sqrt(D) | (cos wt, sin(wt) / w), with `sin(wt)/w = t * sinc(wt / pi)` |
| Critically damped | D = 0 | (1, t) |
| Overdamped | D < 0, s = sqrt(-D) | see below |

## Overdamped branch without overflow

The textbook form uses `cosh(st)` and `sinh(st)`. For strong damping and late times these overflow while `exp(-alpha t)` underflows, and the product is NaN. The implementation uses the equivalent form with the slow root `r1 = -alpha + s`:

    x(t) = exp(r1 t) * (x0 + (v0 - r1 x0) * g(t)),   g(t) = (1 - exp(-2 s t)) / (2 s)

and evaluates `g(t) = t * (-expm1(-2z)) / (2z)` with `z = s t`, taking the limit `g = t` at `z = 0`. Every exponential is at most 1, so nothing overflows, and `g` is continuous through critical damping, so near-critical cancellation does not lose accuracy. Errors are at float rounding (about 1e-15 relative), well inside the 1e-6 target, and no step-size control is needed.

## Test references

- **Overdamped regression** (`k = 1`, `c = 100`, `x0 = 1`, `v0 = 0`, `t = 20`): expected `0.8187962713581654`, from an independent Radau integration with `rtol = 1e-12`. Before the fix this case returned NaN.
- **Critical damping** (`k = 1`, `c = 2`, `x0 = 1`, `v0 = 0`, `t = 1`): `x = (1 + t) e^-t = 2 / e`.
- **Energy bound** (property test): energy `E = (k x^2 + v^2) / 2` never increases when `c >= 0`, so `|x| <= sqrt(x0^2 + v0^2 / k)` for every time.
- **Budget boundaries**: an experiment costs `1.0 + 0.1` per measurement; a float tolerance of `1e-9` keeps an exactly affordable experiment from being refused.
