from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
CLEAN_CSV = ROOT / "data" / "clean" / "ecommerce_cleaned_csv"
DASHBOARD_JSON = OUTPUTS / "dashboard_data.json"
SAMPLE_CSV = OUTPUTS / "cleaned_sample_1500.csv"
SAMPLE_SIZE = 1500


def read_summary() -> dict[str, float | int]:
    summary: dict[str, float | int] = {}
    for line in (OUTPUTS / "run_summary.txt").read_text(encoding="utf-8").splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        number = float(value)
        summary[key.strip()] = int(number) if number.is_integer() else number
    return summary


def read_result_csv(name: str) -> list[dict[str, str]]:
    path = OUTPUTS / name
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def clean_record(row: dict[str, str]) -> dict[str, str | float | int]:
    def as_float(key: str) -> float:
        try:
            return round(float(row.get(key, 0) or 0), 2)
        except ValueError:
            return 0.0

    def as_int(key: str) -> int:
        try:
            return int(float(row.get(key, 0) or 0))
        except ValueError:
            return 0

    return {
        "order_id": row.get("order_id", ""),
        "item": as_int("order_item_id"),
        "state": row.get("customer_state", "") or "NA",
        "city": row.get("customer_city", "") or "unknown",
        "category": row.get("category", "") or "unknown",
        "month": row.get("order_month", "") or "unknown",
        "quarter": row.get("order_quarter", "") or "unknown",
        "payment": row.get("primary_payment_type", "") or "unknown",
        "price": as_float("price"),
        "freight": as_float("freight_value"),
        "revenue": as_float("item_revenue"),
        "delivery_days": as_int("delivery_days"),
    }


def read_sample() -> list[dict[str, str | float | int]]:
    rows: list[dict[str, str | float | int]] = []
    csv_parts = sorted(CLEAN_CSV.glob("part-*.csv"))
    for part in csv_parts:
        with part.open(newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                rows.append(clean_record(row))
                if len(rows) >= SAMPLE_SIZE:
                    return rows
    return rows


def aggregate_sample(rows: list[dict[str, str | float | int]]) -> dict[str, list[dict[str, float | int | str]]]:
    category_revenue: defaultdict[str, float] = defaultdict(float)
    state_delivery: defaultdict[str, list[int]] = defaultdict(list)
    payment_counts: Counter[str] = Counter()
    month_revenue: defaultdict[str, float] = defaultdict(float)

    for row in rows:
        category_revenue[str(row["category"])] += float(row["revenue"])
        state_delivery[str(row["state"])].append(int(row["delivery_days"]))
        payment_counts[str(row["payment"])] += 1
        month_revenue[str(row["month"])] += float(row["revenue"])

    return {
        "sample_top_categories": [
            {"category": key, "revenue": round(value, 2)}
            for key, value in sorted(category_revenue.items(), key=lambda item: item[1], reverse=True)[:8]
        ],
        "sample_state_delivery": [
            {"state": key, "avg_delivery_days": round(sum(values) / len(values), 2), "rows": len(values)}
            for key, values in sorted(state_delivery.items(), key=lambda item: sum(item[1]) / len(item[1]), reverse=True)[:8]
        ],
        "sample_payment_mix": [
            {"payment": key, "rows": value}
            for key, value in payment_counts.most_common()
        ],
        "sample_month_revenue": [
            {"month": key, "revenue": round(value, 2)}
            for key, value in sorted(month_revenue.items())[:18]
        ],
    }


def write_sample_csv(rows: list[dict[str, str | float | int]]) -> None:
    if not rows:
        return
    with SAMPLE_CSV.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    OUTPUTS.mkdir(exist_ok=True)
    rows = read_sample()
    write_sample_csv(rows)
    payload = {
        "summary": read_summary(),
        "records": rows,
        "record_count": len(rows),
        "monthly_trends": read_result_csv("monthly_trends.csv"),
        "top_categories": read_result_csv("top_categories.csv"),
        "state_delivery": read_result_csv("state_delivery.csv"),
        "seasonal_comparison": read_result_csv("seasonal_comparison.csv"),
        "payment_mix": read_result_csv("payment_mix.csv"),
        "null_percentages": read_result_csv("null_percentages.csv"),
        "anomalies": read_result_csv("high_value_anomalies.csv"),
        **aggregate_sample(rows),
    }
    DASHBOARD_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Dashboard data created: {DASHBOARD_JSON}")
    print(f"Sample rows exported: {len(rows)}")


if __name__ == "__main__":
    main()
