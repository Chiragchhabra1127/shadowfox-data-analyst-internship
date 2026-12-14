# Superstore Sales Dashboard (Beginner Level) | ShadowFox Data Analyst Internship

## Overview
A spreadsheet dashboard built in Google Sheets / Excel on the Superstore orders dataset
(51,290 order lines, Jan 2011 to Dec 2014, 7 markets, 3 categories, 17 sub-categories).

## Files
| File | Purpose |
|---|---|
| `SuperStoreOrders.csv` | Raw dataset |
| `SuperStore_Sales_Dashboard.xlsx` | Final workbook (Dashboard, Analysis, Clean_Data, Data_Notes) |
| `README.md` | This documentation |

## Workbook structure
- **Dashboard**: 6 KPI cards (year selector), 5 key insights, 10 charts
- **Analysis**: 11 summary tables built with SUMIFS / COUNTIFS / AVERAGEIFS
- **Clean_Data**: cleaned dataset with helper columns
- **Data_Notes**: cleaning log, definitions, assumptions

## Data cleaning
1. Removed hidden BOM character from the first column header
2. Converted Sales from text ("1,648") to numbers (2,630 rows)
3. Fixed mixed date formats (d/m/yyyy and dd-mm-yyyy) into real dates
4. Renamed headers; checked duplicates (0) and blanks (0)
5. Added Month_Num, Ship_Days and Order_Flag (distinct order count)
6. Kept 12,543 negative-profit lines (real losses, not errors)

## Key metrics
Total Sales, Total Profit, Profit Margin (Profit / Sales), Total Orders (distinct Order_ID),
Average Order Value (Sales / Orders), Units Sold.

## Main findings
1. Sales grew from $2.26M (2011) to $4.30M (2014), about +90%; overall margin 11.6%.
2. Technology is the top category by profit; Furniture has the lowest margin (7.0%).
3. Discounts above 20% make losses: margin is -17% (20-40%) and -74% (above 40%), versus +25% with no discount.
4. Tables is the only loss-making sub-category (-$64K).
5. APAC has the highest sales; Nov and Dec are the strongest months.

## Recommendations
- Cap discounts at 20% and review approval for deeper discounts
- Reprice or review suppliers for Tables and loss-making products (3D printers, some phones)
- Build stock and marketing plans ahead of Sep to Dec peak
- Look into EMEA's low margin (5.4%)

## Tools
Google Sheets / Excel (formulas, data validation, charts).
