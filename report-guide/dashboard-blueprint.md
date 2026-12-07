# Interactive Profitability Dashboard — Report Layout & Design Blueprint

This blueprint defines the canvas layout, visual specifications, cross-filtering rules, and visual hygiene standards for the Power BI Desktop report (`16:9` widescreen canvas, `1280 x 720` px).

---

## 1. Wireframe Layout (`1280 x 720` Canvas)

```text
+---------------------------------------------------------------------------------------------------+
| TITLE BAR: Executive Profitability & Margin Analysis           [Year] [Quarter] [Region] [Category]|
+-------------------+-------------------+-------------------+-------------------+-------------------+
| KPI 1             | KPI 2             | KPI 3             | KPI 4             | KPI 5             |
| Total Revenue     | Total Cost        | Gross Profit      | Profit Margin %   | YoY Growth %      |
+-------------------+-------------------+-------------------+-------------------+-------------------+
|                                                           |                                       |
| VISUAL 2: Line Chart                                      | VISUAL 4: Map Visual                  |
| Monthly Gross Profit vs. Prior Year                       | Regional & Country Profitability      |
| (X: YearMonth | Y: Gross Profit, Prior Year Gross Profit) | (Location: Country | Size: Gross Profit)|
|                                                           |                                       |
+-----------------------------------------------------------+---------------------------------------+
|                                                                                                   |
| VISUAL 3: Matrix Visual                                                                           |
| Product & Regional Profitability Breakdown                                                        |
| Rows: Category > SubCategory > ProductName | Cols: RegionName                                     |
| Values: Total Revenue | Gross Profit | Profit Margin % (Conditional Formatting)                   |
|                                                                                                   |
+---------------------------------------------------------------------------------------------------+
```

---

## 2. Five Linked Visual Specifications

### Visual 1: Executive KPI Cards (Top Row)
- **Visual Type:** Card (or New Card Visual with accent bars and reference labels)
- **Fields / Measures:**
  1. `Total Revenue` (with callout label: Net Sales)
  2. `Total Cost` (Direct COGS)
  3. `Gross Profit` (with reference label: `Prior Year Gross Profit`)
  4. `Profit Margin %` (formatted `0.0%`)
  5. `YoY Growth %` (formatted `+0.0%;-0.0%;0.0%` with conditional font color: green `> 0`, red `< 0`)

### Visual 2: Profitability Trend & YoY Comparison (Middle-Left)
- **Visual Type:** Line Chart
- **X-Axis:** `Dim_Date[YearMonth]` (sorted ascending by `YearMonthSort`, continuous/categorical cleanly labeled)
- **Y-Axis:** `[Gross Profit]` (solid primary blue `#1D4ED8`) and `[Prior Year Gross Profit]` (dashed slate `#64748B`)
- **Tooltips:** Add `[Total Revenue]`, `[Profit Margin %]`, and `[YoY Growth %]` so hovering any month displays full context.
- **Note on Year Slicer Interaction:** When a user filters to `Year = 2026`, `SAMEPERIODLASTYEAR` inside `[Prior Year Gross Profit]` automatically shifts to 2025 so both lines plot side-by-side.

### Visual 3: Category, Product & Region Profitability Matrix (Bottom Full-Width)
- **Visual Type:** Matrix
- **Rows (Drillable Hierarchy):** `Dim_Product[Category]` -> `Dim_Product[SubCategory]` -> `Dim_Product[ProductName]`
- **Columns:** `Dim_Region[RegionName]` (optional toggle or keep `RegionName` on Columns and Measures on Values)
- **Values:** `[Total Revenue]`, `[Gross Profit]`, `[Profit Margin %]`, `[Target Attainment %]`
- **Conditional Formatting:**
  - `Profit Margin %`: Background color scale or data bars (`< 25%` amber/red warning, `>= 35%` teal/green highlight) to surface margin compression immediately.
  - Enable **+/- icons** on row headers for intuitive drill-down.

### Visual 4: Geographic Profitability Map (Middle-Right)
- **Visual Type:** Map (Bubble Map) or Filled Map
- **Location:** `Dim_Region[Country]` (ensure Data Category = `Country` in Column tools)
- **Legend:** `Dim_Region[RegionName]`
- **Bubble Size:** `[Gross Profit]`
- **Tooltips:** `[SalesManager]`, `[Total Revenue]`, `[Profit Margin %]`, `[Regional Target]`, `[Target Attainment %]`

### Visual 5: Global Slicer Bar & Reset Button (Header / Right Strip)
- **Visual Type:** Slicer (Dropdown or Tile style to conserve canvas space)
- **Fields:**
  - `Dim_Date[Year]` (Tile buttons: `2025`, `2026` — default to `2026` or multi-select)
  - `Dim_Date[Quarter]` (Dropdown)
  - `Dim_Region[RegionName]` (Dropdown)
  - `Dim_Product[Category]` (Dropdown)
- **Reset Filters Action:** Add a **Clear All Slicers** button (**Insert -> Buttons -> Clear all slicers**) in the top-right corner.

---

## 3. Cross-Filtering & Interaction Rules (`Format -> Edit interactions`)

Default Power BI interactions often default to *Highlight* on bar/column charts, which makes small slices hard to read. Configure explicit interactions:

| Source Visual | -> KPI Cards | -> Line Chart | -> Matrix | -> Map Visual |
| :--- | :---: | :---: | :---: | :---: |
| **Slicers** | Filter | Filter | Filter | Filter |
| **Line Chart (Month)** | Filter | — | Filter | Filter |
| **Matrix (Product/Category)** | Filter | Filter | — | Filter |
| **Map Visual (Country/Region)** | Filter | Filter | Filter | — |

- Set **Cross-filter** (funnel icon) instead of **Highlight** (pie-slice icon) between the Map, Matrix, and Line Chart so clicking *Germany* or *Furniture* dynamically recalculates the monthly trend line and KPI cards cleanly.

---

## 4. Visual Hygiene & Accessibility Checklist

1. **Colorblind-Safe Palette:** Use high-contrast navy/blue (`#1E3A8A`, `#2563EB`) for current performance, neutral slate (`#64748B`) for prior-year baselines, and teal/amber instead of pure red/green alone for status indicators.
2. **Consistent Card Framing:** Apply uniform `8px` corner radius, `#FFFFFF` card background against a `#F8FAFC` canvas background, subtle `1px` `#E2E8F0` border, and `12px` inner padding.
3. **Typography & Formatting:**
   - Titles: 12–13 pt Semibold, plain business language (e.g., *"Monthly Gross Profit vs. Prior Year"*, not *"Sum of GP by YearMonth"*).
   - Values: Always format currency (`$#,##0`) and percentages (`0.0%`); suppress unnecessary decimals on large KPI cards using auto display units (`$1.20M` or exact `$380,469`).
4. **Zero Chart Junk:** Disable redundant Y-axis titles when the chart title states the unit, keep gridlines light dashed gray, and turn off visual header icons users do not need.
