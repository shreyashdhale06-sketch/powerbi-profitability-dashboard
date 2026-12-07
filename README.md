# Interactive Profitability Dashboard with Advanced Data Modeling in Power BI

A complete, reproducible Power BI analytics project featuring clean star-schema data modeling, Power Query ETL transformations, DAX profitability and Year-over-Year (YoY) time-intelligence measures, Row-Level Security (RLS) governance, and a 5-visual executive dashboard blueprint.

---

## Repository Structure

```text
powerbi-profitability-dashboard/
├── README.md                              # Project overview, Power BI build checklist, and Git workflow
├── .gitignore                             # OS, editor, Python cache, and temp file exclusions
├── data/
│   ├── Fact_Sales.csv                     # 720 transactional order lines (2025-01-02 to 2026-12-05)
│   ├── Dim_Product.csv                    # 18 products across Technology, Furniture, and Office Supplies
│   └── Dim_Region.csv                     # 8 country territories rolled into 4 sales regions & targets
├── scripts/
│   └── generate_data.py                   # Deterministic Python generator for reproducible sample CSVs
├── docs/
│   └── power-query-and-modeling.md        # Power Query M cleaning steps & Star Schema specification
├── dax/
│   ├── dim_date.dax                       # Contiguous Dim_Date calculated table for time intelligence
│   └── profitability_measures.dax         # Revenue, Cost, Gross Profit, Margin %, and YoY DAX measures
├── security/
│   └── rls-roles.md                       # Regional Manager RLS role definitions & "View as" test steps
└── report-guide/
    └── dashboard-blueprint.md             # 5-visual wireframe, cross-filtering rules, and visual hygiene
```

---

## Dataset Summary

- **`Fact_Sales.csv`:** 720 simulated order records spanning **January 2025 – December 2026** (`OrderID`, `OrderDate`, `ProductID`, `RegionID`, `Quantity`, `UnitPrice`, `UnitCost`, `Discount`).
- **`Dim_Product.csv`:** 18 products (`ProductID`, `ProductName`, `Category`, `SubCategory`, `Brand`).
- **`Dim_Region.csv`:** 8 countries grouped under 4 regions (`North America`, `Europe`, `Asia Pacific`, `Latin America`) with `SalesManager` and `RegionalTarget`.
- **`Dim_Date`:** Generated inside Power BI Desktop using [`dax/dim_date.dax`](dax/dim_date.dax) covering full calendar years `2025–2026`.

*(To regenerate or scale the sample CSVs, run `python scripts/generate_data.py`.)*

---

## Power BI Desktop Build Checklist

Because `.pbix` binaries are authored interactively inside Power BI Desktop, follow this checklist in order to assemble the dashboard:

- [ ] **1. Load & Clean Data:** Import `data/Fact_Sales.csv`, `data/Dim_Product.csv`, and `data/Dim_Region.csv` in Power BI Desktop and apply the Power Query steps in [`docs/power-query-and-modeling.md`](docs/power-query-and-modeling.md).
- [ ] **2. Disable Auto Date/Time:** Go to **File -> Options and settings -> Options -> Current File -> Data Load** and uncheck **Auto date/time**.
- [ ] **3. Create `Dim_Date`:** Use **Modeling -> New table** with [`dax/dim_date.dax`](dax/dim_date.dax), mark it as a **Date table** on `[Date]`, and configure **Sort by column** for month/weekday labels.
- [ ] **4. Build the Star Schema:** Connect `Fact_Sales[ProductID] -> Dim_Product[ProductID]`, `Fact_Sales[RegionID] -> Dim_Region[RegionID]`, and `Fact_Sales[OrderDate] -> Dim_Date[Date]` as **Many-to-One (`*:1`)** with **Single** cross-filter direction; hide foreign keys in Report view.
- [ ] **5. Add DAX Measures:** Create a `_Measures` table and paste the measures from [`dax/profitability_measures.dax`](dax/profitability_measures.dax) (`Total Revenue`, `Total Cost`, `Gross Profit`, `Profit Margin %`, `Prior Year Gross Profit`, `YoY Growth %`, and supporting KPIs), applying Currency (`$#,##0`) and Percentage (`0.0%`) formats.
- [ ] **6. Configure & Test RLS:** Create the Regional Manager roles from [`security/rls-roles.md`](security/rls-roles.md) in **Modeling -> Manage roles**, then validate each role with **Modeling -> View as**.
- [ ] **7. Assemble Dashboard Visuals:** Build the KPI cards, Monthly YoY Line Chart, Product/Region Matrix, Country Map, and Slicers following [`report-guide/dashboard-blueprint.md`](report-guide/dashboard-blueprint.md), and set cross-filtering interactions.
- [ ] **8. Save & Optional Commit:** Save the finished workbook (e.g., `Profitability_Dashboard.pbix`) and commit it if desired.

---

## Git Commands to Push to GitHub

Run these commands from the repository root (`powerbi-profitability-dashboard/`) to initialize, commit, and push to `main`:

```bash
git init -b main
git add .
git commit -m "Initialize Power BI Profitability Dashboard project with data, DAX, RLS, and docs"
git remote add origin https://github.com/shreyashdhale06-sketch/powerbi-profitability-dashboard.git
git push -u origin main
```
