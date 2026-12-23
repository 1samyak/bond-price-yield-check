"""Price regular fixed-coupon bonds and independently solve yield from a supplied clean price."""
import argparse
import json
import sys
from pathlib import Path
import math


def number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{name} must be numeric")
    try:
        result = float(value)
    except (ValueError, OverflowError):
        raise ValueError(f"{name} must be numeric") from None
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result

def whole(value, name, low=1, high=1200):
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{name} must be an integer from {low} to {high}")
    return value

def price(face, coupon, n, freq, y):
    base = 1 + y/freq
    if base <= 0:
        raise ValueError('yield must exceed negative payments_per_year')
    # Stable at zero yield and asymptotically large positive yields.
    log_discount = math.log(base)
    return math.fsum((coupon + (face if i == n else 0))*math.exp(-i*log_discount) for i in range(1,n+1))


def run(data):
    face=number(data['face'], 'face')
    rate=number(data['coupon_rate'], 'coupon_rate')
    freq=whole(data.get('payments_per_year',2),'payments_per_year',1,12)
    n=whole(data['remaining_payments'],'remaining_payments')
    if face <= 0 or rate < 0:
        raise ValueError('positive face and nonnegative coupon required')
    coupon=face*rate/freq
    if not math.isfinite(coupon): raise ValueError('coupon exceeds numeric range')
    has_price='observed_price' in data
    has_yield='annual_yield' in data
    if not (has_price or has_yield): raise ValueError('provide annual_yield and/or observed_price')
    out={}
    if has_yield:
        y=number(data['annual_yield'],'annual_yield')
        p=price(face,coupon,n,freq,y)
        if not math.isfinite(p): raise ValueError('price exceeds numeric range')
        out.update(calculated_price=p,input_yield=y)
    if has_price:
        target=number(data['observed_price'],'observed_price')
        if target <= 0: raise ValueError('price must be positive')
        # Monotone regular positive cash flows. Infinite low-bound price is acceptable only for bracketing.
        low=-freq*(1-1e-12); high=max(1.0,rate)
        def safe_price(y):
            try: return price(face,coupon,n,freq,y)
            except OverflowError: return math.inf
        if safe_price(low)<target: raise ValueError('price outside supported numeric bracket')
        while safe_price(high)>target:
            high*=2
            if high>1e12: raise ValueError('yield outside supported bracket')
        for _ in range(160):
            mid=(low+high)/2
            if safe_price(mid)>target: low=mid
            else: high=mid
        implied=(low+high)/2
        check=price(face,coupon,n,freq,implied)
        out.update(implied_yield=implied,repriced=check,price_residual=check-target)
        if has_yield: out['supplied_yield_price_error']=out['calculated_price']-target
    return out

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='JSON file, or - for stdin')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == '-' else Path(args.input).read_text(encoding='utf-8')
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError('input must be a JSON object')
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
