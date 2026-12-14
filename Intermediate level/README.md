# Olist E-commerce: Customer & Revenue Performance (Intermediate Level)
ShadowFox Data Analyst Internship | Tools: Python (Pandas), Excel / Google Sheets

## Business question
Where does Olist's revenue come from, how well does it keep customers, and what hurts customer satisfaction?

## Dataset
Olist Brazilian E-commerce (Kaggle), 9 CSV files: customers, orders, order items, payments, reviews, products, sellers, category translation, geolocation (not used).
Analysis window: Jan 2017 to Aug 2018 (97,905 orders, 94,703 unique customers, 3,029 sellers).

## Files
| File | Purpose |
|---|---|
| `olist_analysis.py` | Cleans and joins the 8 analysis tables, creates all summary tables. The geolocation CSV is included in the dataset but is not used in this analysis |
| `Olist_Intermediate_Dashboard.xlsx` | Dashboard (KPIs, insights, 12 charts), Analysis tables, Data_Notes |

Run (from this folder): `python olist_analysis.py Dataset summary`. The script creates the summary tables (and a clean order-level file) in a new `summary/` folder; they are not uploaded here to keep the repository light.

## Data preparation
1. Joined orders with customers, items, payments, reviews, products and sellers
2. Used `customer_unique_id` (real person), not `customer_id` (new ID for each order)
3. Removed canceled/unavailable orders and orders with no items
4. Kept full months only (Jan 2017 to Aug 2018)
5. Averaged multiple reviews per order; picked main payment type per order
6. Translated category names to English; flagged 610 products with no category as "unknown"

## Metrics
Revenue (item price, no freight), Orders, Unique customers, Avg order value, Avg review, On-time delivery %, Avg delivery days, Repeat customer %, Cohort retention, Customer segments, Revenue concentration.

## Key findings
1. Revenue for Jan-Aug 2018 was R$7.3M vs R$3.1M a year earlier (+138%).
2. Only 3.0% of customers ordered twice; about 0.5% of a new cohort returns in month 1. Repeat buyers give 5.6% of revenue.
3. Top 10% of customers give 41% of revenue; top 10% of sellers give 67%.
4. Late orders score 2.57 stars vs 4.30 for on-time orders; 22+ day deliveries average 3.0.
5. Late deliveries spiked in Nov 2017 (14.3%) and Mar 2018 (21.4%), against 8.1% average.
6. Sao Paulo (SP) is 38% of revenue; RJ, BA, CE, ES have the highest late rates.
7. 7-10 installment orders average R$301 vs R$100 for upfront payment (an association; it does not prove installments cause higher spending).

## Recommendations
- Win-back offers for high-value one-time buyers around day 28 after their first purchase (median gap between first and second purchases)
- Stabilise delivery: carrier capacity before Black Friday, investigate Feb-Mar 2018 delays, proactive delay messages
- Improve logistics in RJ, BA, CE, ES; reduce freight cost for far states
- Seller quality programme for 35 sellers below 3.5 stars (20+ orders); review low-rated categories, including office_furniture (the lowest-rated category among categories with at least 300 orders).
- Test installment-based promotions on high-ticket items to evaluate whether they improve conversion and average order value

## Limitations
Association is not proof of cause. The window covers only 20 months, so repeat purchase may be understated. Amounts are in BRL.

## Note
The raw Olist CSV files are in the `Dataset/` folder (the large geolocation file is zipped; it is not used in this analysis).
