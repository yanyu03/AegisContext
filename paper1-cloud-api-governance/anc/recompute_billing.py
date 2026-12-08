"""Recompute the reported billing comparisons from grouped data."""
import csv
from argparse import ArgumentParser
from decimal import Decimal
from pathlib import Path

PHASES = ("before", "transition", "after")


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def summarize(path):
    data = {}
    for row in read_csv(path):
        key = (row["view"], row["stage"], row["group"])
        assert key not in data
        data[key] = (
            int(row["requests"]), Decimal(row["charge_usd"]),
            int(row["output_tokens"]), int(row["reasoning_tokens"]),
        )

    def sum_view(view, stage, omitted=None):
        records = [
            totals for (kind, phase, group), totals in data.items()
            if kind == view and phase == stage and group != omitted
        ]
        return tuple(sum(column) for column in zip(*records))

    def unit(totals, additional_charge=Decimal(0)):
        return 1000 * (totals[1] + additional_charge) / totals[2]

    def drop(before_rate, after_rate):
        return 100 * (1 - after_rate / before_rate)

    for stage in PHASES:
        assert sum_view("eligible_by_day", stage) == sum_view("eligible_by_depth", stage)
    before, after = [sum_view("eligible_by_day", stage) for stage in ("before", "after")]
    before_rate, after_rate = unit(before), unit(after)
    base_drop = drop(before_rate, after_rate)
    per_request_drop = drop(before[1] / before[0], after[1] / after[0])
    days = sorted(group for view, stage, group in data if view == "eligible_by_day" and stage == "before")
    discarded_days = [
        (day, sum_view("eligible_by_day", "before", day)) for day in days
    ]
    sensitivity = [drop(unit(subset), after_rate) for _, subset in discarded_days]
    excluded_before, excluded_after = [sum_view("excluded_charge", stage) for stage in ("before", "after")]
    all_charges_before = unit(before, excluded_before[1])
    all_charges_after = unit(after, excluded_after[1])
    all_charges_drop = drop(all_charges_before, all_charges_after)
    s3_before, s3_after = [data["eligible_s3_by_depth", stage, "300-450K"] for stage in ("before", "after")]
    s3_drop = drop(unit(s3_before), unit(s3_after))
    macros = {
        "AuditMinDrop": f"{min(sensitivity):.1f}",
        "AuditMaxDrop": f"{max(sensitivity):.1f}",
        "AuditDfourDrop": f"{sensitivity[days.index('D4')]:.1f}",
        "AuditAllChargesDrop": f"{all_charges_drop:.1f}",
        "AuditBeforeReasoningRatio": f"{Decimal(100) * before[3] / before[2]:.1f}",
        "AuditAfterReasoningRatio": f"{Decimal(100) * after[3] / after[2]:.1f}",
        "AuditBeforeExcluded": str(excluded_before[0]),
        "AuditAfterExcluded": str(excluded_after[0]),
    }
    comparisons = [("Eligible requests", before[0], before_rate, after_rate, base_drop)]
    comparisons += [
        (f"Omit {day} from before", subset[0], unit(subset), after_rate, reduction)
        for (day, subset), reduction in zip(discarded_days, sensitivity)
    ]
    comparisons.append(
        ("Add excluded-request charges", before[0], all_charges_before, all_charges_after, all_charges_drop)
    )
    print("Analysis,eligible_before,eligible_after,before_usd_per_1000,after_usd_per_1000,reduction_pct")
    for label, count, first, second, difference in comparisons:
        print(f"{label},{count},{after[0]},{first:.8f},{second:.8f},{difference:.2f}")
    print(f"S3 (300K-450K): {s3_before[0]} / {s3_after[0]} requests, reduction {s3_drop:.2f}%")
    print(f"Mean eligible-request charge: reduction {per_request_drop:.2f}%")
    print(f"Gateway reasoning/output ratio: {macros['AuditBeforeReasoningRatio']}% / {macros['AuditAfterReasoningRatio']}%")


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    summarize(parser.parse_args().csv)
