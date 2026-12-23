# Bond price / yield check

Suppose a quote reports a 6% yield and a clean price of 95.73. Do both numbers describe the same regular-coupon bond under the same convention? This tool computes the price from the yield, solves yield back from the observed price, and shows the residual instead of silently accepting a discrepancy.

## Try it

Python 3.10+; standard library only. From the repository root:

```sh
python bond_price_yield_check.py example.json
```

The sample has face 100, coupon 5%, ten remaining semiannual payments and supplied yield 6%. Selected JSON results (rounded for readability):

| Calculation | Result |
|---|---:|
| Calculated price | 95.734899 |
| Implied annual yield | 6.001179% |
| Repriced from implied yield | 95.730000 |
| Supplied yield price error | +0.004899 |

The repricing residual is approximately `7.1e-14` price units.

## Conventions and limits

`annual_yield` is nominal annual yield as a decimal, compounded at `payments_per_year`. Discount coupon and final principal by `(1+y/f)^-i`. Bisection works here because the modeled cash flows are nonnegative and redemption is positive. Settlement is on a coupon date: no accrued interest, irregular coupon periods, options or market settlement calculations.

Background: [TreasuryDirect on pricing and interest rates](https://treasurydirect.gov/marketable-securities/understanding-pricing/).

## Develop

The script accepts a JSON filename or `-` for stdin and writes JSON to stdout. Its `run(data)` function accepts a loaded JSON object. Invalid CLI input exits with code 2.

```sh
python -m unittest discover -v
```

MIT license.
