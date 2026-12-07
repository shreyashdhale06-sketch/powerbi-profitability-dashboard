# Row-Level Security (RLS) Specification & Testing Guide

Row-Level Security (RLS) restricts data visibility at the semantic model layer so regional sales managers only see revenue, cost, and profitability figures for their assigned territory. Because `Dim_Region` filters `Fact_Sales` via a **One-to-Many (`1:*`) single-direction relationship** on `RegionID`, any RLS rule placed on `Dim_Region` automatically restricts all sales transactions and DAX measures.

---

## 1. Static Regional Manager Role Definitions

Create these roles in Power BI Desktop via **Modeling -> Manage roles -> + New**.

| Role Name | Target Table | DAX Filter Expression | Assigned Manager (Sample Data) | Countries Visible |
| :--- | :--- | :--- | :--- | :--- |
| **North America Manager** | `Dim_Region` | `[RegionName] = "North America"` | Elena Vance | United States, Canada |
| **Europe Manager** | `Dim_Region` | `[RegionName] = "Europe"` | Marcus Sterling | United Kingdom, Germany |
| **Asia Pacific Manager** | `Dim_Region` | `[RegionName] = "Asia Pacific"` | Kenji Takahashi | Japan, Australia |
| **Latin America Manager** | `Dim_Region` | `[RegionName] = "Latin America"` | Camila Ortega | Brazil, Mexico |
| **Executive Leadership** | *(None)* | *(No DAX filter — unrestricted view)* | VP / CFO / BI Admin | All 4 regions (8 countries) |

### DAX Filter Syntax (Copy/Paste into Power BI Desktop)

**North America Manager (`Dim_Region`):**
```dax
[RegionName] = "North America"
```

**Europe Manager (`Dim_Region`):**
```dax
[RegionName] = "Europe"
```

**Asia Pacific Manager (`Dim_Region`):**
```dax
[RegionName] = "Asia Pacific"
```

**Latin America Manager (`Dim_Region`):**
```dax
[RegionName] = "Latin America"
```

---

## 2. Optional Scale-Out Pattern: Dynamic RLS (`USERPRINCIPALNAME()`)

If managing many territories in production, avoid maintaining separate static roles per manager. Instead:

1. Add a `ManagerEmail` column to `Dim_Region` (or a `Security_ManagerAccess` bridge table mapping `UserEmail` -> `RegionID`).
2. Create a single role named **Dynamic Regional Access** on `Dim_Region` with the DAX expression:

```dax
[ManagerEmail] = USERPRINCIPALNAME()
```

3. When published to Power BI Service, map a single Entra ID security group (e.g., `All-Regional-Managers`) to **Dynamic Regional Access**.

---

## 3. Step-by-Step Testing with "View as" in Power BI Desktop

Always verify every role locally before publishing to Power BI Service:

1. Open your `.pbix` file in **Power BI Desktop**.
2. Go to the **Modeling** tab on the ribbon and click **View as**.
3. In the **View as roles** dialog:
   - Check **North America Manager** and click **OK**.
   - A yellow banner appears above the report canvas: *"Now viewing as: North America Manager"*.
4. **Verify Visual & Measure Integrity:**
   - **Region Slicer / Map Visual:** Confirm only **United States** and **Canada** appear; all other countries disappear.
   - **KPI Cards:** Confirm `Total Revenue`, `Total Cost`, and `Gross Profit` drop to reflect only North America transactions.
   - **Profitability Matrix:** Confirm all category rows recalculate margins and `Regional Target` totals only `$600,000` (`$420,000` US + `$180,000` Canada).
   - **YoY Trend Chart:** Confirm `Prior Year Gross Profit` and `YoY Growth %` remain accurate for North America without blanking out or leaking global totals.
5. Repeat steps 2–4 for **Europe Manager**, **Asia Pacific Manager**, and **Latin America Manager**.
6. *(If testing Dynamic RLS)* In **View as roles**, check **Other user**, enter the manager's UPN (e.g., `elena.vance@company.com`), select **Dynamic Regional Access**, and click **OK**.
7. Click **Stop viewing** on the yellow banner when validation is complete.

---

## 4. Power BI Service Deployment Notes

1. Publish the `.pbix` to a Power BI Workspace.
2. Open the semantic model's **... (More options) -> Security** page.
3. Add individual users or Entra ID security groups to each role (`North America Manager`, `Europe Manager`, etc.) and click **Save**.
4. **Critical Workspace Permission Rule:** Users must hold the **Viewer** role in the workspace (or access the report via a Power BI App). Users with **Admin**, **Member**, or **Contributor** workspace roles **bypass RLS**.
5. Use **Test as role** inside the Power BI Service Security screen to verify production behavior after publishing.
