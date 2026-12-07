"""Deterministic sample dataset generator for the Power BI Profitability Dashboard.

Generates three related star-schema CSV tables inside ``data/``:
- ``Dim_Product.csv`` (ProductID, ProductName, Category, SubCategory, Brand)
- ``Dim_Region.csv``  (RegionID, RegionName, Country, SalesManager, RegionalTarget)
- ``Fact_Sales.csv``  (OrderID, OrderDate, ProductID, RegionID, Quantity, UnitPrice, UnitCost, Discount)
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 20261207
START_DATE = date(2025, 1, 1)
END_DATE = date(2026, 12, 5)
TOTAL_ORDERS = 720

PRODUCTS = [
    # (ProductID, ProductName, Category, SubCategory, Brand, UnitPrice, UnitCost)
    ("P001", "ProBook X14 Laptop", "Technology", "Laptops", "Vertex", 1250.00, 810.00),
    ("P002", "AeroPad 11 Tablet", "Technology", "Tablets", "Vertex", 640.00, 415.00),
    ("P003", "UltraView 27 4K Monitor", "Technology", "Monitors", "Lumina", 460.00, 290.00),
    ("P004", "SonicWave ANC Headset", "Technology", "Accessories", "Auralis", 185.00, 92.00),
    ("P005", "CloudDock USB-C Hub", "Technology", "Accessories", "Vertex", 110.00, 48.00),
    ("P006", "LaserJet Pro M420 Printer", "Technology", "Printers", "PrintCore", 390.00, 265.00),
    ("P007", "ErgoLift Standing Desk", "Furniture", "Desks", "FormaWork", 720.00, 495.00),
    ("P008", "AeroMesh Task Chair", "Furniture", "Chairs", "FormaWork", 440.00, 275.00),
    ("P009", "Executive Walnut Conference Table", "Furniture", "Tables", "NordicOak", 1180.00, 840.00),
    ("P010", "Modular Acoustic Partition", "Furniture", "Partitions", "FormaWork", 310.00, 205.00),
    ("P011", "SteelLock 4-Drawer Cabinet", "Furniture", "Storage", "IronClad", 280.00, 185.00),
    ("P012", "LED Architect Desk Lamp", "Furniture", "Lighting", "Lumina", 95.00, 46.00),
    ("P013", "A4 Premium Copy Paper (Case)", "Office Supplies", "Paper", "PureSheet", 48.00, 26.00),
    ("P014", "Archival Ring Binder Pack", "Office Supplies", "Binders", "Organix", 34.00, 16.00),
    ("P015", "FinePoint Gel Pen Box (24)", "Office Supplies", "Writing", "ScriptPro", 24.00, 10.50),
    ("P016", "Thermal Label Roll Bundle", "Office Supplies", "Labels", "PrintCore", 42.00, 19.00),
    ("P017", "High-Yield Toner Cartridge", "Office Supplies", "Consumables", "PrintCore", 145.00, 74.00),
    ("P018", "Heavy-Duty Cross-Cut Shredder", "Office Supplies", "Machines", "IronClad", 215.00, 138.00),
]

REGIONS = [
    # (RegionID, RegionName, Country, SalesManager, RegionalTarget)
    ("R01", "North America", "United States", "Elena Vance", 420000),
    ("R02", "North America", "Canada", "Elena Vance", 180000),
    ("R03", "Europe", "United Kingdom", "Marcus Sterling", 240000),
    ("R04", "Europe", "Germany", "Marcus Sterling", 260000),
    ("R05", "Asia Pacific", "Japan", "Kenji Takahashi", 230000),
    ("R06", "Asia Pacific", "Australia", "Kenji Takahashi", 170000),
    ("R07", "Latin America", "Brazil", "Camila Ortega", 150000),
    ("R08", "Latin America", "Mexico", "Camila Ortega", 140000),
]

REGION_WEIGHTS = [0.24, 0.11, 0.14, 0.15, 0.13, 0.09, 0.08, 0.06]
DISCOUNT_CHOICES = [0.00, 0.00, 0.00, 0.05, 0.05, 0.10, 0.15, 0.20]


def weighted_order_date(rng: random.Random) -> date:
    """Pick an order date between START_DATE and END_DATE with mild YoY growth & Q4 seasonality."""
    total_days = (END_DATE - START_DATE).days
    while True:
        offset = rng.randint(0, total_days)
        candidate = START_DATE + timedelta(days=offset)
        weight = 1.0
        if candidate.year == 2026:
            weight *= 1.18
        if candidate.month in (10, 11, 12):
            weight *= 1.25
        elif candidate.month in (1, 2):
            weight *= 0.85
        # Normalize against max weight (1.18 * 1.25 = 1.475)
        if rng.random() < (weight / 1.475):
            return candidate


def generate_datasets(output_dir: Path) -> None:
    """Write Dim_Product.csv, Dim_Region.csv, and Fact_Sales.csv into output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)

    # 1. Dim_Product.csv
    product_path = output_dir / "Dim_Product.csv"
    with product_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["ProductID", "ProductName", "Category", "SubCategory", "Brand"])
        for prod_id, name, cat, subcat, brand, _, _ in PRODUCTS:
            writer.writerow([prod_id, name, cat, subcat, brand])

    # 2. Dim_Region.csv
    region_path = output_dir / "Dim_Region.csv"
    with region_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["RegionID", "RegionName", "Country", "SalesManager", "RegionalTarget"])
        for reg_id, reg_name, country, manager, target in REGIONS:
            writer.writerow([reg_id, reg_name, country, manager, target])

    # 3. Fact_Sales.csv
    raw_orders = []
    for _ in range(TOTAL_ORDERS):
        order_dt = weighted_order_date(rng)
        product = rng.choice(PRODUCTS)
        region = rng.choices(REGIONS, weights=REGION_WEIGHTS, k=1)[0]

        prod_id, _, category, _, _, base_price, base_cost = product
        reg_id = region[0]

        if category == "Office Supplies":
            qty = rng.randint(2, 20)
        elif category == "Furniture":
            qty = rng.randint(1, 6)
        else:
            qty = rng.randint(1, 8)

        # Subtle price/cost variation (+/- 4%) to simulate contract pricing
        price_factor = rng.uniform(0.96, 1.04)
        cost_factor = rng.uniform(0.97, 1.03)
        unit_price = round(base_price * price_factor, 2)
        unit_cost = round(base_cost * cost_factor, 2)
        discount = rng.choice(DISCOUNT_CHOICES)

        raw_orders.append((order_dt, prod_id, reg_id, qty, unit_price, unit_cost, discount))

    raw_orders.sort(key=lambda row: row[0])

    sales_path = output_dir / "Fact_Sales.csv"
    with sales_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "OrderID",
            "OrderDate",
            "ProductID",
            "RegionID",
            "Quantity",
            "UnitPrice",
            "UnitCost",
            "Discount",
        ])
        for idx, (order_dt, prod_id, reg_id, qty, unit_price, unit_cost, discount) in enumerate(raw_orders, start=1001):
            order_id = f"ORD-{order_dt.year}-{idx:04d}"
            writer.writerow([
                order_id,
                order_dt.isoformat(),
                prod_id,
                reg_id,
                qty,
                f"{unit_price:.2f}",
                f"{unit_cost:.2f}",
                f"{discount:.2f}",
            ])


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    generate_datasets(project_root / "data")
    print(f"Generated CSV datasets in {project_root / 'data'}")
