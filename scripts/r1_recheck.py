"""Re-run fact-contradiction checking over saved R1 ledger snapshots (no re-extraction).

Validates checker fixes against already-extracted state: expects control FPs to drop
and the planted p01 rank contradiction to survive in the perturbed arm.
"""

import argparse
from pathlib import Path

from metanovel.artifacts.state import WorldStateLedger
from metanovel.checks.facts import check_fact_contradictions, triples_from_facts


def recheck(arm_dir: Path) -> None:
    ledgers = sorted(arm_dir.glob("ledger-*.json"))
    if not ledgers:
        print(f"{arm_dir}: no ledgers found")
        return
    final = ledgers[-1]
    ledger = WorldStateLedger.from_json_file(final)
    findings = check_fact_contradictions(
        ledger.facts, triples=triples_from_facts(ledger.facts)
    )
    print(f"{arm_dir.name} ({final.name}): {len(findings)} contradiction findings")
    for f in findings:
        print(f"  - {f.note[:220]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("arms", nargs="+")
    args = ap.parse_args()
    for arm in args.arms:
        recheck(Path(arm))
