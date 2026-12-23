"""Compare bar-start timestamps with explicitly supplied exchange sessions and report missing ranges."""

import argparse
import json
import sys
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from collections import defaultdict, Counter
from bisect import bisect_right
import re

def number(value):
    if isinstance(value, bool) or value is None:
        raise ValueError("expected finite number")
    try:
        n = Decimal(str(value))
    except (InvalidOperation, TypeError):
        raise ValueError(f"invalid number: {value!r}") from None
    if not n.is_finite():
        raise ValueError("non-finite number")
    return n

def positive(value):
    x = number(value)
    if x <= 0:
        raise ValueError("expected positive number")
    return x

def stamp(value):
    try:
        t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        raise ValueError(f"invalid timestamp: {value!r}") from None
    if t.tzinfo is None or t.utcoffset() is None:
        raise ValueError("timestamps must include a UTC offset")
    return t.astimezone(timezone.utc)

def day(value):
    return date.fromisoformat(value)

def fmt(value):
    return format(value, "f")


def audit(data):
    step=data["interval_seconds"]
    if type(step)!=int or step<=0: raise ValueError("interval must be positive integer")
    sessions=sorted((stamp(s["open"]),stamp(s["close"])) for s in data["sessions"])
    expected=set(); last_end=None
    for start,end in sessions:
        if end<=start or (last_end and start<last_end): raise ValueError("non-positive or overlapping session")
        last_end=end
        count=int(((end-start)-timedelta(microseconds=1))//timedelta(seconds=step))+1
        if count+len(expected)>1_000_000: raise ValueError("expected-bar limit exceeded")
        expected.update(start+timedelta(seconds=i*step) for i in range(count))
    counts=Counter(stamp(b) for b in data["bars"])
    issues=[]
    missing=sorted(expected-set(counts))
    for t in missing:
        issues.append({"type":"missing_bar","at":t.isoformat()})
    for t,n in sorted(counts.items()):
        if t not in expected: issues.append({"type":"outside_expected_grid","at":t.isoformat()})
        if n>1: issues.append({"type":"duplicate_bar","at":t.isoformat(),"count":n})
    return {"expected":len(expected),"observed":len(counts),"missing":len(missing),"issues":issues}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="JSON input file or - for stdin")
    args = p.parse_args()
    try:
        if args.input == "-":
            data = json.load(sys.stdin)
        else:
            with open(args.input, encoding="utf-8") as source:
                data = json.load(source)
        result = audit(data)
        print(json.dumps(result, indent=2, sort_keys=True))
        return int(bool(result.get("issues")))
    except (ValueError, TypeError, KeyError, InvalidOperation, OSError, OverflowError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
