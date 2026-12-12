"""Recheck the published synthetic MEH/ECHO cases against fixed expectations."""

import json
from pathlib import Path

from meh_echo_check import check


def main():
    root = Path(__file__).resolve().parent
    rows = json.loads((root / "fixtures/cases.json").read_text())
    expected = json.loads((root / "evidence/expected.json").read_text())
    by_id = {item["id"]: item for item in expected}
    assert len(by_id) == len(expected) == len(rows)
    passed = 0
    for row in rows:
        actual = check(row)
        reference = by_id[row["id"]]
        matched = (actual["class"] == reference["class"]
                   and actual["public_fee_usd"] == reference["public_fee_usd"])
        passed += matched
        print(row["id"], "PASS" if matched else "FAIL", actual["class"], actual["public_fee_usd"])
    print(f"{passed}/{len(rows)} cases matched expectations")
    return passed != len(rows)


if __name__ == "__main__":
    raise SystemExit(main())
