"""Dated public-condition review aid for MEH/ECHO transfer fees.

Inputs labelled verified are supplied reviewer conclusions, not verification
performed by this program. Outputs are conditional public-fee calculations.
"""

import argparse
import json
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path


SOURCES = {
    "MEH->ECHO": "https://www.oneok.com/customers/rpco/crude-oil/hou-futures",
    "ECHO->MEH": "https://www.enterpriseproducts.com/media-library/epd/501fa12f-9ce6-4c8e-90e4-5cfda6c7399b.pdf",
}
WAIVER_SOURCE = "https://s2.q4cdn.com/154085107/files/doc_news/Enterprise-and-ONEOK-Extend-Terminal-Transfer-Fee-Waiver-for-ICE-Midland-WTI-HOU-Crude-Deliveries-to-the-End-of-2028-2025.pdf"


def check(row):
    result = {"id": row.get("id"), "class": "unverified", "rate_usd_per_bbl": None,
              "public_fee_usd": None, "invoice_difference_usd": None,
              "source_checked_on": "2026-12-11", "issues": [],
              "scope": "Conditional public-fee calculation; reviewer evidence and contract terms govern."}
    try:
        barrels = Decimal(str(row["barrels"]))
        moved = date.fromisoformat(row["transfer_date"])
        delivery_month = row["hou_delivery_month"]
        date.fromisoformat(delivery_month + "-01")
        if len(delivery_month) != 7 or not barrels.is_finite() or barrels <= 0:
            raise ValueError("Require a positive finite barrel quantity and YYYY-MM delivery month.")
        billed = None
        if row.get("invoice_fee_usd") is not None:
            billed = Decimal(str(row["invoice_fee_usd"]))
            if not billed.is_finite() or billed < 0:
                raise ValueError("Invoice fee must be finite and nonnegative.")
    except (KeyError, ValueError, InvalidOperation) as error:
        result["issues"].append("invalid_input: " + str(error))
        return result

    direction = row.get("direction")
    result["source"] = SOURCES.get(direction)
    if direction not in SOURCES:
        result["issues"].append("Unsupported direction.")
    if moved > date(2028, 12, 31):
        result["class"] = "expired_source"
        result["issues"].append("Recheck rates after the published validity end.")
        return result
    if moved < date(2025, 1, 29):
        result["issues"].append("Historical date precedes this card's source coverage.")
    for key in ("quality_and_transfer_eligibility", "applicable_terms"):
        evidence = row.get(key, {})
        if evidence.get("status") != "verified" or not evidence.get("reference"):
            result["issues"].append(key + " requires reviewer verification and a record reference.")
    if result["issues"]:
        return result

    route = row.get("delivery_route")
    mismatch = row.get("mismatched_buyer", {})
    if route not in {"HOU", "EFP", "ADP", "GENERAL"}:
        result["issues"].append("Unknown delivery route.")
        return result
    if mismatch.get("status") != "verified" or not mismatch.get("reference") or type(mismatch.get("value")) is not bool:
        result["issues"].append("Mismatched-buyer classification requires reviewer evidence.")
        return result

    waived = mismatch["value"] and moved.strftime("%Y-%m") == delivery_month
    if waived and route == "GENERAL":
        result["issues"].append("Claimed HOU mismatch conflicts with GENERAL delivery route.")
        return result
    if waived and route in {"EFP", "ADP"}:
        acceptance = row.get("waiver_proof_accepted", {})
        result["additional_source"] = WAIVER_SOURCE
        if acceptance.get("status") != "verified" or not acceptance.get("reference"):
            result["issues"].append("EFP/ADP waiver proof acceptance requires reviewer evidence.")
            return result

    rate = Decimal("0.00") if waived else Decimal("0.10")
    amount = (barrels * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    result.update({"class": "waived" if waived else "general", "rate_usd_per_bbl": str(rate),
                   "public_fee_usd": str(amount)})
    if billed is not None:
        result["invoice_difference_usd"] = str((billed - amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("json_file", type=Path)
    args = parser.parse_args()
    rows = json.loads(args.json_file.read_text())
    print(json.dumps([check(row) for row in rows], indent=2))
