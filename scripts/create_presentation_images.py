from __future__ import annotations

import csv
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
CHARTS = ROOT / "charts"
OUTPUTS = ROOT / "outputs"
SLIDE_DIR = REPORTS / "presentation_slides"

W, H = 1280, 720
PAPER = "#f6f1e8"
PANEL = "#fffdf8"
INK = "#18212f"
MUTED = "#667085"
TEAL = "#0f766e"
GOLD = "#b7791f"
CORAL = "#b84f3d"
BLUE = "#315f8c"
LINE = "#ded6c8"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def read_summary() -> dict[str, str]:
    data = {}
    for line in (OUTPUTS / "run_summary.txt").read_text(encoding="utf-8").splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
    return data


def read_csv(name: str) -> list[dict[str, str]]:
    with (OUTPUTS / name).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def read_dashboard() -> dict:
    path = OUTPUTS / "dashboard_data.json"
    if not path.exists():
        return {"records": [], "record_count": 0}
    return json.loads(path.read_text(encoding="utf-8"))


def wrap(draw: ImageDraw.ImageDraw, text: str, font_obj, max_width: int) -> list[str]:
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textbbox((0, 0), trial, font=font_obj)[2] <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def base(kicker: str, title: str, dark: bool = False) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    bg = INK if dark else PAPER
    image = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, W, 16), fill=TEAL if not dark else GOLD)
    draw.text((62, 42), kicker.upper(), fill=GOLD if dark else TEAL, font=font(16, True))
    draw.text((62, 74), title, fill="#fffdf8" if dark else INK, font=font(40, True))
    draw.line((62, 138, 1218, 138), fill="#384252" if dark else LINE, width=2)
    return image, draw


def text_block(draw, xy: tuple[int, int], text: str, width: int, size: int = 24, color: str = INK, leading: int = 8) -> int:
    x, y = xy
    f = font(size)
    for line in wrap(draw, text, f, width):
        draw.text((x, y), line, fill=color, font=f)
        y += size + leading
    return y


def bullet(draw, x: int, y: int, text: str, width: int = 900, size: int = 23, color: str = INK) -> int:
    draw.ellipse((x, y + 10, x + 10, y + 20), fill=TEAL)
    return text_block(draw, (x + 24, y), text, width, size, color, 8) + 10


def metric(draw, box, value: str, label: str, accent: str = TEAL, dark: bool = False) -> None:
    x1, y1, x2, y2 = box
    fill = "#243043" if dark else PANEL
    outline = "#3b4759" if dark else LINE
    draw.rounded_rectangle(box, radius=16, fill=fill, outline=outline, width=2)
    draw.text((x1 + 22, y1 + 20), value, fill=accent, font=font(33, True))
    text_block(draw, (x1 + 22, y1 + 72), label, x2 - x1 - 44, 16, "#d5deea" if dark else MUTED, 5)


def paste_chart(image: Image.Image, path: Path, box: tuple[int, int, int, int]) -> None:
    chart = Image.open(path).convert("RGB")
    chart.thumbnail((box[2] - box[0], box[3] - box[1]))
    x = box[0] + ((box[2] - box[0]) - chart.width) // 2
    y = box[1] + ((box[3] - box[1]) - chart.height) // 2
    image.paste(chart, (x, y))


def save(image: Image.Image, number: int) -> None:
    SLIDE_DIR.mkdir(parents=True, exist_ok=True)
    image.save(SLIDE_DIR / f"slide-{number:02d}.png", quality=95)


def table(draw, x: int, y: int, rows: list[list[str]], widths: list[int], row_h: int = 42) -> None:
    for r, row in enumerate(rows):
        cx = x
        fill = "#efe5d7" if r == 0 else "#fffdf8"
        for c, value in enumerate(row):
            draw.rectangle((cx, y + r * row_h, cx + widths[c], y + (r + 1) * row_h), fill=fill, outline=LINE)
            draw.text((cx + 10, y + r * row_h + 12), value[:34], fill=INK, font=font(14, r == 0))
            cx += widths[c]


def main() -> None:
    SLIDE_DIR.mkdir(parents=True, exist_ok=True)
    for old in SLIDE_DIR.glob("slide-*.png"):
        old.unlink()

    summary = read_summary()
    dashboard = read_dashboard()
    records = dashboard.get("records", [])
    top_categories = read_csv("top_categories.csv")
    nulls = read_csv("null_percentages.csv")
    anomalies = read_csv("high_value_anomalies.csv")
    monthly = read_csv("monthly_trends.csv")

    image, draw = base("Website Story", "Olist Big Data Intelligence Hub", True)
    text_block(draw, (62, 178), "A content-rich analytics website and PPTX deck built on a real 100k+ record Kaggle e-commerce dataset. The demo combines PySpark execution, Hive/Pig deliverables, charts, data quality monitoring, and a 1,500-row cleaned dataset explorer.", 790, 28, "#f8fafc", 10)
    metric(draw, (62, 430, 338, 565), summary["raw_item_rows"], "raw order-item records", GOLD, True)
    metric(draw, (368, 430, 644, 565), summary["clean_rows"], "clean joined rows", GOLD, True)
    metric(draw, (674, 430, 950, 565), str(dashboard.get("record_count", "1500")), "rows loaded into website table", GOLD, True)
    metric(draw, (980, 430, 1216, 565), summary["total_revenue"], "total revenue", GOLD, True)
    save(image, 1)

    image, draw = base("Product Experience", "The website is now an analytics product, not a static page")
    features = [
        ("Executive KPI header", "Raw rows, clean rows, delivered orders, revenue, delivery days, and website sample size."),
        ("Pipeline narrative", "Clear Pig, Hive, PySpark, report, and presentation implementation story for viva."),
        ("Interactive data explorer", "1,500 cleaned rows with search, state filter, and category filter."),
        ("Evidence sections", "Business findings, generated charts, null quality checks, and ranked revenue categories."),
    ]
    for idx, (name, desc) in enumerate(features):
        col, row = idx % 2, idx // 2
        x, y = 72 + col * 570, 190 + row * 190
        draw.rounded_rectangle((x, y, x + 510, y + 140), radius=16, fill=PANEL, outline=LINE, width=2)
        draw.text((x + 24, y + 24), name, fill=TEAL, font=font(26, True))
        text_block(draw, (x + 24, y + 66), desc, 450, 20, MUTED, 6)
    save(image, 2)

    image, draw = base("Dataset Scale", "The analysis uses far more than 1,000 records")
    metric(draw, (72, 185, 342, 318), summary["raw_item_rows"], "raw order-item rows")
    metric(draw, (372, 185, 642, 318), summary["clean_rows"], "clean rows after Spark joins")
    metric(draw, (672, 185, 942, 318), summary["delivered_orders"], "delivered orders")
    metric(draw, (972, 185, 1216, 318), str(dashboard.get("record_count", "1500")), "website table rows")
    y = 390
    for item in [
        "The full clean dataset contains 110,189 integrated rows, satisfying the 100,000+ record requirement.",
        "The website intentionally exposes 1,500 cleaned transaction rows for inspection so the interface stays fast in the browser.",
        "Outputs include monthly trends, top categories, delivery states, null percentages, seasonal comparison, payment mix, and anomalies.",
    ]:
        y = bullet(draw, 92, y, item, 1030)
    save(image, 3)

    image, draw = base("Implementation Architecture", "Pig, Hive, and PySpark each have a defined role")
    stages = [
        ("Kaggle", "Raw CSV retail tables"),
        ("Pig", "Deduplicate and filter invalid item records"),
        ("Hive", "Warehouse schema and SQL aggregation"),
        ("PySpark", "Joins, transformations, trends, anomalies"),
        ("Website", "Executive dashboard and data explorer"),
    ]
    x = 66
    for i, (name, desc) in enumerate(stages):
        draw.rounded_rectangle((x, 250, x + 200, 430), radius=16, fill=PANEL, outline=LINE, width=2)
        draw.text((x + 20, 282), f"0{i + 1}", fill=GOLD, font=font(20, True))
        draw.text((x + 20, 320), name, fill=INK, font=font(27, True))
        text_block(draw, (x + 20, 364), desc, 160, 16, MUTED, 4)
        if i < len(stages) - 1:
            draw.line((x + 212, 340, x + 244, 340), fill=TEAL, width=4)
            draw.polygon([(x + 244, 340), (x + 231, 332), (x + 231, 348)], fill=TEAL)
        x += 238
    save(image, 4)

    image, draw = base("Revenue Trends", "Monthly performance reveals time-based sales behavior")
    paste_chart(image, CHARTS / "monthly_revenue.png", (62, 170, 760, 615))
    latest_month = monthly[-1] if monthly else {}
    metric(draw, (800, 210, 1180, 345), latest_month.get("revenue", "-"), "latest period revenue in monthly output")
    y = 390
    for item in [
        "Monthly aggregation supports planning and demand trend discussion.",
        "The chart is generated from Spark output, then embedded into the website and PPT.",
        "This maps to problem statement 1: revenue and order trend analysis.",
    ]:
        y = bullet(draw, 820, y, item, 340, 20)
    save(image, 5)

    image, draw = base("Category Intelligence", "Revenue concentration appears across product categories")
    paste_chart(image, CHARTS / "top_categories.png", (610, 170, 1210, 615))
    rows = [["Rank", "Category", "Revenue"]]
    for i, row in enumerate(top_categories[:7], start=1):
        rows.append([str(i), row.get("category", ""), row.get("revenue", "")])
    table(draw, 70, 190, rows, [70, 330, 170], 48)
    save(image, 6)

    image, draw = base("Delivery Operations", "Regional delivery variation is visible and reportable")
    paste_chart(image, CHARTS / "delivery_by_state.png", (72, 175, 610, 610))
    paste_chart(image, CHARTS / "seasonal_revenue.png", (665, 175, 1210, 610))
    save(image, 7)

    image, draw = base("Data Quality", "Null checks protect the analytics story")
    rows = [["Column", "Null Count", "Null %"]]
    for row in nulls:
        rows.append([row.get("column_name", ""), row.get("null_count", ""), row.get("null_percentage", "")])
    table(draw, 72, 190, rows, [350, 180, 160], 50)
    y = 205
    for item in [
        "Spark computes null counts for important fields.",
        "The website visualizes the same quality outputs.",
        "This makes cleaning and validation easy to explain in viva.",
    ]:
        y = bullet(draw, 800, y, item, 360, 22)
    save(image, 8)

    image, draw = base("Anomaly Detection", "High-value orders are separated for review")
    metric(draw, (72, 190, 360, 320), summary["anomaly_count"], "orders above anomaly threshold")
    metric(draw, (390, 190, 680, 320), summary["anomaly_threshold"], "simple statistical threshold")
    rows = [["Order ID", "Revenue", "State"]]
    for row in anomalies[:8]:
        rows.append([row.get("order_id", "")[:12], row.get("order_revenue", ""), row.get("customer_state", "")])
    table(draw, 72, 370, rows, [220, 150, 100], 42)
    text_block(draw, (760, 205), "The anomaly step uses order-level revenue and flags values above a mean-plus-three-standard-deviation threshold. It is simple enough for academic defense, but still shows predictive/anomaly thinking beyond grouped summaries.", 420, 25, MUTED, 9)
    save(image, 9)

    image, draw = base("Website Dataset Explorer", "1,500 cleaned rows make the site inspectable")
    rows = [["Order", "State", "Category", "Revenue", "Days"]]
    for row in records[:9]:
        rows.append([
            str(row.get("order_id", ""))[:10],
            str(row.get("state", "")),
            str(row.get("category", ""))[:24],
            str(row.get("revenue", "")),
            str(row.get("delivery_days", "")),
        ])
    table(draw, 64, 178, rows, [160, 75, 350, 120, 90], 44)
    y = 205
    for item in [
        "Search by order ID, city, category, or payment type.",
        "Filter by customer state and product category.",
        "Download the generated 1,500-row sample CSV.",
    ]:
        y = bullet(draw, 880, y, item, 330, 22)
    save(image, 10)

    image, draw = base("Deliverables", "The project is ready to run, present, and defend")
    deliverables = [
        "Advanced website dashboard: dashboard.html",
        "Website-only launcher: START_WEBSITE.bat",
        "Full rebuild launcher: RUN_PROJECT.bat",
        "PySpark analytics pipeline: scripts/run_pipeline.py",
        "Pig ingestion flow: pig/clean_orders.pig",
        "Hive warehouse queries: hive/ecommerce_hive.sql",
        "Report PDF and enhanced PPTX in reports/",
        "1,500-row sample plus analytical CSVs in outputs/",
    ]
    y = 180
    for item in deliverables:
        y = bullet(draw, 86, y, item, 1040, 22)
    save(image, 11)

    image, draw = base("Viva Close", "The website proves implementation, not just theory", True)
    text_block(draw, (72, 185), "This project demonstrates an end-to-end big data workflow: data ingestion, cleaning, warehousing logic, Spark analytics, generated reports, an advanced dashboard, and a presentation deck. The visible website shows both executive insights and row-level evidence from the dataset.", 980, 31, "#f8fafc", 12)
    metric(draw, (74, 470, 364, 600), "6", "problem statements answered", GOLD, True)
    metric(draw, (404, 470, 694, 600), "1,500", "website-visible cleaned rows", GOLD, True)
    metric(draw, (734, 470, 1044, 600), "100k+", "records processed by Spark", GOLD, True)
    save(image, 12)

    print(f"Created 12 presentation slides in {SLIDE_DIR}")


if __name__ == "__main__":
    main()
