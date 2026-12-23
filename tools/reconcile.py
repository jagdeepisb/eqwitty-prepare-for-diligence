"""Reconstruct one dated cash scenario, using only local JSON and integer money."""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

MAX_BYTES = 2 * 1024 * 1024
MAX_AMOUNT = 10**30 - 1

FIELDS = {"kind", "entity", "currency", "unit", "as_of", "opening_total",
          "unavailable", "floor", "source", "events"}


def record(value, fields, where):
    if not isinstance(value, dict) or set(value) != fields:
        raise ValueError(f"{where}: expected fields {', '.join(sorted(fields))}")


def label(value, where):
    if not isinstance(value, str) or not value.strip() or value != value.strip() or not value.isprintable():
        raise ValueError(f"{where}: expected nonempty printable trimmed text")
    return value


def day(value):
    label(value, "date")
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Use YYYY-MM-DD dates")
    return value


def money(value, where):
    if type(value) is not int:
        raise ValueError(f"{where}: express amounts in declared integer units")
    if abs(value) > MAX_AMOUNT:
        raise ValueError("Amount exceeds 30 integer digits")
    return value


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field")
        result[key] = value
    return result


def dated_bridge(data):
    record(data, FIELDS, "cash bridge")
    if data["kind"] != "cash":
        raise ValueError("Only a cash bridge is supported")
    for name in ("entity", "currency", "source"):
        label(data[name], name)
    currency = data["currency"]
    if len(currency) != 3 or not currency.isascii() or not currency.isalpha() or not currency.isupper():
        raise ValueError("Use one three-letter uppercase currency code")
    if data["unit"] not in ("whole currency units", "minor currency units"):
        raise ValueError("Declare whole currency units or minor currency units")
    as_of = day(data["as_of"])
    total = money(data["opening_total"], "opening_total")
    unavailable = money(data["unavailable"], "unavailable")
    floor = money(data["floor"], "floor")
    if not 0 <= unavailable <= total or floor < 0:
        raise ValueError("Opening cash, included restrictions or floor out of range")
    if not isinstance(data["events"], list):
        raise ValueError("events must be a dated list, possibly empty")

    opening = total - unavailable
    balance = minimum = opening
    first_breach = as_of if opening < floor else None
    first_breach_index = 0 if first_breach else None
    first_negative = as_of if opening < 0 else None
    first_negative_index = 0 if first_negative else None
    previous = as_of
    steps = []
    for index, event in enumerate(data["events"], start=1):
        record(event, {"date", "amount", "basis", "source"}, "cash event")
        when = day(event["date"])
        if when <= as_of or when < previous:
            raise ValueError("Events must follow opening close in settlement order")
        amount = money(event["amount"], "amount")
        if event["basis"] not in ("actual", "scheduled", "forecast"):
            raise ValueError("Unknown event basis")
        label(event["source"], "event source")
        balance += amount
        minimum = min(minimum, balance)
        if first_breach is None and balance < floor:
            first_breach = when
            first_breach_index = index
        if first_negative is None and balance < 0:
            first_negative = when
            first_negative_index = index
        steps.append({**event, "available_after": balance, "headroom": balance - floor})
        previous = when
    return {"entity": data["entity"], "currency": data["currency"], "unit": data["unit"],
            "as_of": as_of, "opening_available": opening, "floor": floor,
            "opening_source": data["source"], "events": steps, "ending_available": balance,
            "minimum_available": minimum, "first_breach": first_breach,
            "gap": max(0, floor - minimum), "first_breach_event_index": first_breach_index,
            "first_negative_cash": first_negative, "first_negative_event_index": first_negative_index,
            "payment_gap": max(0, -minimum)}



def reconcile(data):
    if not isinstance(data, dict) or data.get("kind") != "cash-with-overlap":
        return dated_bridge(data)
    record(data, (FIELDS - {"unavailable"}) | {"restrictions"}, "two-restriction bridge")
    total = money(data["opening_total"], "opening_total")
    restrictions = data["restrictions"]
    if not isinstance(restrictions, list) or len(restrictions) != 2:
        raise ValueError("Expected exactly two included restrictions on this opening balance")
    amounts = []
    names = []
    for item in restrictions:
        record(item, {"id", "amount", "source"}, "restriction")
        names.append(label(item["id"], "restriction id").strip())
        label(item["source"], "restriction source")
        amount = money(item["amount"], "restriction amount")
        if not 0 <= amount <= total:
            raise ValueError("Each restriction must be included in opening cash")
        amounts.append(amount)
    if names[0] == names[1]:
        raise ValueError("Restriction identifiers must be distinct")
    combined = sum(amounts)
    least_overlap = max(0, combined - total)
    most_overlap = min(amounts)
    scenario = {k: v for k, v in data.items() if k != "restrictions"}
    scenario["kind"] = "cash"
    low = dated_bridge({**scenario, "unavailable": combined - least_overlap})
    high = dated_bridge({**scenario, "unavailable": combined - most_overlap})
    # Each extra unit of overlap raises every dated balance by exactly one.
    required = least_overlap + low["gap"]
    if low["gap"] == 0:
        floor_result = "met throughout the range"
    elif high["gap"] > 0:
        floor_result = "breached throughout the range"
    else:
        floor_result = "depends on overlap"
    return {"kind": data["kind"], "restrictions": restrictions,
            "overlap_min": least_overlap, "overlap_max": most_overlap,
            "minimum_feasible_overlap_for_floor": required if required <= most_overlap else None,
            "floor_result": floor_result, "least_available_path": low,
            "most_available_path": high}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        with args.input.open("rb") as stream:
            payload = stream.read(MAX_BYTES + 1)
        if len(payload) > MAX_BYTES:
            raise ValueError("Input exceeds worksheet limit")
        data = json.loads(payload.decode("utf-8"), object_pairs_hook=unique_fields)
        output = reconcile(data)
    except (OSError, ValueError, RecursionError):
        print("Invalid bridge. Check shape, dates, currency, integer units, size and unique fields.", file=sys.stderr)
        return 2
    print(json.dumps(output, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
