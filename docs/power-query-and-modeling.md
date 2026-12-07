# Power Query Transformations & Star Schema Data Modeling Guide

This document defines the repeatable **Extract, Transform, Load (ETL)** steps in **Power Query Editor** and the **Star Schema** data model used in Power BI Desktop.

---

## 1. Power Query Data Cleaning & Transformation Steps

Load the three source files from `data/` using **Home -> Get data -> Text/CSV**. Before clicking **Close & Apply**, click **Transform Data** and apply the rules below for each table.

### 1.1 `Fact_Sales` (`data/Fact_Sales.csv`)

1. **Promote Headers:** Verify `OrderID`, `OrderDate`, `ProductID`, `RegionID`, `Quantity`, `UnitPrice`, `UnitCost`, and `Discount` are promoted as column headers (`Table.PromoteHeaders`).
2. **Trim & Clean Key Columns:** Apply `Text.Trim` and `Text.Upper` to `OrderID`, `ProductID`, and `RegionID` to prevent join mismatches caused by trailing whitespace or inconsistent casing.
3. **Remove Nulls & Invalid Records:**
   - Filter out any rows where `OrderID`, `OrderDate`, `ProductID`, or `RegionID` is `null` or empty (`""`).
   - Filter `Quantity > 0`, `UnitPrice >= 0`, `UnitCost >= 0`.
4. **Deduplicate Transactions:** Select `OrderID` and apply **Remove Duplicates** (`Table.Distinct(Source, {"OrderID"})`) to guarantee one row per order line.
5. **Enforce Explicit Data Types:**
   - `OrderID`, `ProductID`, `RegionID` -> **Text** (`type text`)
   - `OrderDate` -> **Date** (`type date`)
   - `Quantity` -> **Whole Number** (`Int64.Type`)
   - `UnitPrice`, `UnitCost` -> **Fixed Decimal Number / Currency** (`Currency.Type`)
   - `Discount` -> **Decimal Number** (`type number`)
6. **Handle Discounts & Costs Safely:**
   - Replace `null` values in `Discount` with `0` (`Table.ReplaceValue(..., null, 0, Replacer.ReplaceValue, {"Discount"})`).
   - Clamp/verify `Discount` is stored as a decimal proportion (`0.00` to `0.20`, i.e., `0%` to `20%`), not whole integers (`20`). If upstream data ever delivers percentages as `0–100`, divide by `100`.
   - Keep `UnitPrice`, `UnitCost`, and `Discount` atomic in `Fact_Sales` so revenue and cost are calculated dynamically via DAX (`SUMX`), avoiding static calculated-column bloat while preserving filter-context accuracy.

#### Sample Power Query M Script (`Fact_Sales`)

```powerquery
let
    Source = Csv.Document(File.Contents("data/Fact_Sales.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"OrderID", type text},
        {"OrderDate", type date},
        {"ProductID", type text},
        {"RegionID", type text},
        {"Quantity", Int64.Type},
        {"UnitPrice", Currency.Type},
        {"UnitCost", Currency.Type},
        {"Discount", type number}
    }),
    TrimmedKeys = Table.TransformColumns(ChangedTypes, {
        {"OrderID", each Text.Upper(Text.Trim(_)), type text},
        {"ProductID", each Text.Upper(Text.Trim(_)), type text},
        {"RegionID", each Text.Upper(Text.Trim(_)), type text}
    }),
    ReplacedNullDiscount = Table.ReplaceValue(TrimmedKeys, null, 0, Replacer.ReplaceValue, {"Discount"}),
    FilteredValidRows = Table.SelectRows(ReplacedNullDiscount, each
        [OrderID] <> null and [OrderID] <> "" and
        [OrderDate] <> null and
        [ProductID] <> null and [RegionID] <> null and
        [Quantity] > 0 and [UnitPrice] >= 0 and [UnitCost] >= 0
    ),
    RemovedDuplicates = Table.Distinct(FilteredValidRows, {"OrderID"})
in
    RemovedDuplicates
```

---

### 1.2 `Dim_Product` (`data/Dim_Product.csv`)

1. **Promote Headers** and set all five columns (`ProductID`, `ProductName`, `Category`, `SubCategory`, `Brand`) to **Text**.
2. **Trim Text Attributes:** Run `Text.Trim` and `Text.Clean` across all text columns to eliminate stray whitespace or non-printable characters that fragment slicer values.
3. **Standardize Key & Remove Nulls/Duplicates:** Uppercase `ProductID`, remove rows with `null` `ProductID`, and apply `Table.Distinct(..., {"ProductID"})` so the `1`-side of the relationship is guaranteed unique.

---

### 1.3 `Dim_Region` (`data/Dim_Region.csv`)

1. **Promote Headers** and set data types:
   - `RegionID`, `RegionName`, `Country`, `SalesManager` -> **Text**
   - `RegionalTarget` -> **Fixed Decimal Number / Currency** (`Currency.Type`)
2. **Trim & Deduplicate:** Trim all text fields, remove null `RegionID` rows, and deduplicate on `RegionID`.
3. **Geographic Data Categorization (in Model / Data View):**
   - Select `Dim_Region[Country]` -> **Column tools -> Data category -> Country**.
   - Select `Dim_Region[RegionName]` -> **Column tools -> Data category -> Continent** (or leave uncategorized if mixing subregions such as `Latin America` with `Europe`, using `Country` as the primary geocoded field on the Map visual).

---

## 2. Date Dimension (`Dim_Date`) Setup

Time-intelligence functions (`SAMEPERIODLASTYEAR`, `TOTALYTD`) require a **contiguous date table** spanning complete calendar years (`2025-01-01` through `2026-12-31`) with zero missing dates.

- **Recommended Option (DAX):** Use [`dax/dim_date.dax`](../dax/dim_date.dax) via **Modeling -> New table**.
- **Post-Creation Steps:**
  1. Right-click `Dim_Date` -> **Mark as date table** -> choose `Dim_Date[Date]`.
  2. Configure **Sort by column** for `MonthName` (`MonthNumber`), `MonthShort` (`MonthNumber`), `YearMonth` (`YearMonthSort`), and `DayOfWeekName` (`DayOfWeekNumber`).
  3. Disable **Auto date/time** under **File -> Options and settings -> Options -> Current File -> Data Load** to prevent hidden local date tables from bloating the model.

---

## 3. Star Schema Design Specification

The model follows a classic **Star Schema**: a central transactional fact table (`Fact_Sales`) surrounded by three descriptive dimension tables (`Dim_Product`, `Dim_Region`, `Dim_Date`).

```mermaid
erDiagram
    Dim_Product ||--o{ Fact_Sales : "ProductID (1:*)"
    Dim_Region ||--o{ Fact_Sales : "RegionID (1:*)"
    Dim_Date ||--o{ Fact_Sales : "Date -> OrderDate (1:*)"

    Fact_Sales {
        string OrderID PK
        date OrderDate FK
        string ProductID FK
        string RegionID FK
        int Quantity
        currency UnitPrice
        currency UnitCost
        decimal Discount
    }

    Dim_Product {
        string ProductID PK
        string ProductName
        string Category
        string SubCategory
        string Brand
    }

    Dim_Region {
        string RegionID PK
        string RegionName
        string Country
        string SalesManager
        currency RegionalTarget
    }

    Dim_Date {
        date Date PK
        int Year
        string Quarter
        string YearQuarter
        int MonthNumber
        string MonthName
        string YearMonth
    }
```

### Relationship Matrix

| From Table (Many Side) | Column | To Table (One Side) | Column | Cardinality | Cross-Filter Direction | Active |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `Fact_Sales` | `ProductID` | `Dim_Product` | `ProductID` | **Many-to-One (`*:1`)** | **Single (`Dim_Product -> Fact_Sales`)** | Yes |
| `Fact_Sales` | `RegionID` | `Dim_Region` | `RegionID` | **Many-to-One (`*:1`)** | **Single (`Dim_Region -> Fact_Sales`)** | Yes |
| `Fact_Sales` | `OrderDate` | `Dim_Date` | `Date` | **Many-to-One (`*:1`)** | **Single (`Dim_Date -> Fact_Sales`)** | Yes |

### Why Single-Direction Cross-Filtering?

- Prevents ambiguous filter paths and circular-dependency errors as additional fact tables (e.g., `Fact_Returns` or `Fact_Targets`) are added later.
- Ensures Row-Level Security (RLS) filters placed on `Dim_Region` propagate cleanly downstream into `Fact_Sales` without needing bi-directional filters.
- Keeps DAX engine query plans fast and deterministic.

### Hide Foreign Keys in Report View

In **Model view**, hide `Fact_Sales[ProductID]`, `Fact_Sales[RegionID]`, and `Fact_Sales[OrderDate]` from Report view so report authors always slice and group using the clean attributes in `Dim_Product`, `Dim_Region`, and `Dim_Date`.
