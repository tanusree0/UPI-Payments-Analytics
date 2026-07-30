# Power BI Dashboard Setup Guide — UPI Payments Analytics

This project is Power BI-ready. `.pbix` files can't be authored outside
Power BI Desktop, so instead this guide gives you the exact steps and
DAX measures to rebuild the dashboard in a few minutes.

## 1. Get the data in
1. Open **Power BI Desktop** → **Get Data** → **Text/CSV**
2. Load `data/upi_transactions.csv`
3. In Power Query Editor, set data types:
   - `timestamp` → Date/Time
   - `amount_inr` → Decimal Number
   - `response_time_ms` → Whole Number
   - everything else → Text
4. Add calculated columns in Power Query (or as DAX columns):
   - `Hour = HOUR([timestamp])`
   - `Month = FORMAT([timestamp], "YYYY-MM")`
   - `DayOfWeek = FORMAT([timestamp], "dddd")`
5. Click **Close & Apply**

## 2. Key DAX measures
```DAX
Total Transactions      = COUNTROWS(upi_transactions)

Successful Transactions = CALCULATE([Total Transactions], upi_transactions[status] = "SUCCESS")

Failed Transactions     = CALCULATE([Total Transactions], upi_transactions[status] = "FAILED")

Success Rate %          = DIVIDE([Successful Transactions], [Total Transactions], 0)

Failure Rate %          = DIVIDE([Failed Transactions], [Total Transactions], 0)

Total Value (INR)       = SUM(upi_transactions[amount_inr])

Avg Ticket Size         = AVERAGE(upi_transactions[amount_inr])

Avg Response Time (ms)  = AVERAGE(upi_transactions[response_time_ms])
```

## 3. Recommended report pages & visuals

**Page 1 — Executive Overview**
- KPI cards: Total Transactions, Total Value, Success Rate %, Avg Response Time
- Donut chart: Status distribution (Success / Failed / Pending)
- Line chart: Monthly transaction volume trend

**Page 2 — Success & Failure Analysis**
- Column chart: Transactions & Success Rate % by Hour (dual-axis)
- Bar chart: Failed transactions by `failure_reason`
- Line chart: Daily failure rate trend
- Table: Failure reason vs. sender bank (matrix visual)

**Page 3 — Bank Performance**
- Bar chart: Success Rate % by `sender_bank`
- Bar chart: Avg Response Time by `sender_bank`
- Table with conditional formatting (data bars) for total value per bank

**Page 4 — Geographic / State Adoption**
- Filled map or shape map of India using the `state` field
  (bind to transaction count or total value)
- Bar chart: Top 10 states by transaction volume
- Slicer: filter by state

**Page 5 — Payment Trends**
- Stacked column: P2P vs P2M split over time
- Bar chart: PSP app market share (PhonePe, GPay, Paytm, etc.)
- Bar chart: Volume by merchant category
- Column chart: Volume by day of week

## 4. Suggested slicers (add to every page)
- Date range slicer (`timestamp`)
- `sender_bank`
- `state`
- `psp_app`
- `status`

## 5. Import the pre-aggregated summary CSVs (optional, faster loading)
If you don't want Power BI recalculating everything from the raw
25,000-row file, you can instead load the pre-computed summary tables
from `outputs/` directly as separate tables:
- `summary_kpi_headline.csv`
- `summary_by_hour.csv`
- `summary_bank_performance.csv`
- `summary_state_adoption.csv`
- `summary_monthly_trend.csv`
- `summary_failure_reasons.csv`
- `summary_psp_market_share.csv`

These are already grouped and rounded, so cards/charts built on them
need no further DAX.
