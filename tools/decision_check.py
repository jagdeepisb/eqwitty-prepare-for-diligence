"""Paid-account retention from two complete windows of settled payment rows.

Rows carry a unique payment ID, canonical account ID and net amount in integer
minor units after matched reversals. Reconcile ambiguous identities upstream.
Controls are (account count, net receipts) from a separately verified record.
The caller must establish independence and equal window coverage from evidence.
"""

from fractions import Fraction
from unicodedata import normalize


def identifier(raw):
    if not isinstance(raw, str):
        return None
    key = normalize("NFKC", raw).strip().casefold()
    compact = "".join(c for c in key if c.isalnum())
    if compact in {"", "0", "na", "none", "null", "unknown", "pending", "tba",
                   "tbd", "placeholder", "missing", "undefined", "notavailable"}:
        return None
    return key


def retention(base, later, controls, *, independent, complete_equal_windows,
              identities_reconciled, expected_rows):
    if any(x is not True for x in (independent, complete_equal_windows, identities_reconciled)):
        return None
    if not isinstance(base, (list, tuple)) or not isinstance(later, (list, tuple)):
        return None
    if not isinstance(expected_rows, tuple) or any(type(n) is not int for n in expected_rows):
        return None
    if expected_rows != (len(base), len(later)):
        return None
    if not isinstance(controls, tuple) or len(controls) != 2 or any(type(x) is not int for x in controls):
        return None
    seen = set()
    cohorts = []
    for rows in (base, later):
        paying = set()
        total = 0
        for row in rows:
            if not isinstance(row, (list, tuple)) or len(row) != 3:
                return None
            payment, account, amount = row
            payment, account = identifier(payment), identifier(account)
            if not payment or payment in seen or not account or type(amount) is not int or amount < 0:
                return None
            seen.add(payment)
            total += amount
            if amount:
                paying.add(account)
        cohorts.append(paying)
    original, current = cohorts
    if not original or controls != (len(current), total):
        return None
    return Fraction(len(original & current), len(original))
