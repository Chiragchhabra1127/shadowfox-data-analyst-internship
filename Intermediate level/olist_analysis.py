"""
Olist Brazilian E-commerce: Intermediate level analysis (ShadowFox Data Analyst Internship)
Run:  python olist_analysis.py   (put the 9 Olist CSV files in the folder given by DATA_DIR)
Output: summary CSV tables in OUT_DIR, used by the Excel dashboard.
"""
import os, sys
import numpy as np, pandas as pd

DATA_DIR = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT_DIR = sys.argv[2] if len(sys.argv) > 2 else './summary'
os.makedirs(OUT_DIR, exist_ok=True)
rd = lambda f, **k: pd.read_csv(os.path.join(DATA_DIR, f), **k)

# ---------- 1. LOAD ----------
ts = ['order_purchase_timestamp', 'order_approved_at', 'order_delivered_carrier_date',
      'order_delivered_customer_date', 'order_estimated_delivery_date']
orders = rd('olist_orders_dataset.csv', parse_dates=ts)
cust = rd('olist_customers_dataset.csv')
items = rd('olist_order_items_dataset.csv')
pay = rd('olist_order_payments_dataset.csv')
rev = rd('olist_order_reviews_dataset.csv')
prod = rd('olist_products_dataset.csv')
sell = rd('olist_sellers_dataset.csv')
trans = rd('product_category_name_translation.csv')

# ---------- 2. CLEAN & JOIN ----------
# customer_id is per order; customer_unique_id identifies the real person -> use it for repeat analysis
orders = orders.merge(cust[['customer_id', 'customer_unique_id', 'customer_state', 'customer_city']], on='customer_id', how='left')
# keep only orders that were really sold: drop canceled / unavailable and orders with no items
orders = orders[~orders.order_status.isin(['canceled', 'unavailable'])]
order_items = items.groupby('order_id').agg(revenue=('price', 'sum'), freight=('freight_value', 'sum'), n_items=('order_item_id', 'count'))
orders = orders.join(order_items, on='order_id', how='inner')
# one review score per order (547 orders have more than one review -> average)
orders = orders.join(rev.groupby('order_id').review_score.mean().rename('review'), on='order_id')
# payment info per order
pay_o = pay.groupby('order_id').agg(pay_value=('payment_value', 'sum'), installments=('payment_installments', 'max'))
main_type = pay.sort_values('payment_value', ascending=False).drop_duplicates('order_id').set_index('order_id').payment_type.rename('pay_type')
orders = orders.join(pay_o, on='order_id').join(main_type, on='order_id')
# analysis window: only full months (2016 and Sep-Oct 2018 have tiny, incomplete data)
orders['month'] = orders.order_purchase_timestamp.dt.to_period('M')
orders = orders[(orders.month >= '2017-01') & (orders.month <= '2018-08')].copy()
# delivery metrics (delivered orders only)
d = orders.order_status.eq('delivered') & orders.order_delivered_customer_date.notna()
orders['delivery_days'] = np.where(d, (orders.order_delivered_customer_date - orders.order_purchase_timestamp).dt.days, np.nan)
orders['late'] = np.where(d, (orders.order_delivered_customer_date > orders.order_estimated_delivery_date).astype(float), np.nan)
orders['ym'] = orders.month.astype(str)

# product / category per item line
prod = prod.merge(trans, on='product_category_name', how='left')
prod['category'] = prod.product_category_name_english.fillna(prod.product_category_name).fillna('unknown')
lines = items[items.order_id.isin(orders.order_id)].merge(prod[['product_id', 'category']], on='product_id', how='left') \
    .merge(sell[['seller_id', 'seller_state']], on='seller_id', how='left')
lines = lines.join(orders.set_index('order_id')[['review', 'customer_state', 'late']], on='order_id')

T = {}
# ---------- 3. KPIs ----------
cust_orders = orders.groupby('customer_unique_id').order_id.nunique()
kpi = {
    'Total Revenue (BRL)': orders.revenue.sum(), 'Total Orders': len(orders), 'Unique Customers': cust_orders.size,
    'Avg Order Value (BRL)': orders.revenue.mean(), 'Avg Review Score': orders.review.mean(),
    'On-time Delivery %': 1 - orders.late.mean(), 'Avg Delivery Days': orders.delivery_days.mean(),
    'Repeat Customer %': (cust_orders > 1).mean(), 'Avg Freight % of Price': orders.freight.sum() / orders.revenue.sum(),
    'Active Sellers': lines.seller_id.nunique(), 'Product Categories': lines.category.nunique()}
T['kpi'] = pd.DataFrame({'Metric': kpi.keys(), 'Value': kpi.values()})

# ---------- 4. MONTHLY TREND ----------
m = orders.groupby('ym').agg(orders=('order_id', 'count'), revenue=('revenue', 'sum'), aov=('revenue', 'mean'),
                             customers=('customer_unique_id', 'nunique'), review=('review', 'mean')).reset_index()
m['revenue_mom'] = m.revenue.pct_change()
T['monthly'] = m

# ---------- 5. CUSTOMERS: repeat, RFM-style segments, concentration ----------
snap = orders.order_purchase_timestamp.max() + pd.Timedelta(days=1)
c = orders.groupby('customer_unique_id').agg(frequency=('order_id', 'nunique'), monetary=('revenue', 'sum'),
                                             last=('order_purchase_timestamp', 'max'), first=('order_purchase_timestamp', 'min'))
c['recency'] = (snap - c['last']).dt.days
hv = c.monetary.quantile(0.8)
def seg(r):
    if r.frequency >= 2: return 'Repeat customers'
    if r.monetary >= hv: return 'High-value one-time'
    if r.recency <= 90: return 'Recent one-time'
    return 'Lapsed one-time'
c['segment'] = c.apply(seg, axis=1)
sg = c.groupby('segment').agg(customers=('monetary', 'size'), revenue=('monetary', 'sum'), avg_spend=('monetary', 'mean'),
                              avg_recency_days=('recency', 'mean')).reset_index()
sg['customer_share'] = sg.customers / sg.customers.sum(); sg['revenue_share'] = sg.revenue / sg.revenue.sum()
T['segments'] = sg.sort_values('revenue', ascending=False)
T['orders_per_customer'] = c.frequency.clip(upper=4).map({1: '1 order', 2: '2 orders', 3: '3 orders', 4: '4+ orders'}).value_counts() \
    .rename_axis('orders').reset_index(name='customers')
# revenue concentration: share of revenue from top x% customers
cs = c.monetary.sort_values(ascending=False).reset_index(drop=True); cum = cs.cumsum() / cs.sum()
T['concentration'] = pd.DataFrame({'Top % of customers': [1, 5, 10, 20, 50],
                                   'Share of revenue': [cum.iloc[int(len(cs) * p / 100) - 1] for p in [1, 5, 10, 20, 50]]})
# cohort retention (by first purchase month), % of cohort that orders again in month k
od = orders[['customer_unique_id', 'order_id', 'order_purchase_timestamp']].copy()
od['m'] = od.order_purchase_timestamp.dt.to_period('M')
first = od.groupby('customer_unique_id').m.min().rename('cohort'); od = od.join(first, on='customer_unique_id')
od['k'] = (od.m - od.cohort).apply(lambda x: x.n)
coh = od.groupby(['cohort', 'k']).customer_unique_id.nunique().unstack(fill_value=0)
size = coh[0]; ret = coh.div(size, axis=0)
ret = ret[[k for k in range(0, 7) if k in ret.columns]]
ret = ret.loc['2017-01':'2018-02']  # cohorts with at least 6 months of follow-up
ret.insert(0, 'cohort_size', size.loc[ret.index]); ret.index = ret.index.astype(str)
T['cohort'] = ret.reset_index().rename(columns={'cohort': 'Cohort', **{k: f'Month {k}' for k in range(0, 7)}})
# average repeat time
rep = od.sort_values('order_purchase_timestamp').groupby('customer_unique_id').order_purchase_timestamp.apply(
    lambda s: (s.iloc[1] - s.iloc[0]).days if len(s) > 1 else np.nan).dropna()
T['repeat_gap'] = pd.DataFrame({'Metric': ['Median days between 1st and 2nd order', 'Repeat customers'], 'Value': [rep.median(), len(rep)]})

# ---------- 6. PRODUCT CATEGORIES ----------
cat = lines.groupby('category').agg(revenue=('price', 'sum'), orders=('order_id', 'nunique'), units=('order_item_id', 'count'),
                                    avg_price=('price', 'mean'), late=('late', 'mean')).reset_index()
# review is per ORDER: count each order once per category (an order with 3 items of one category must not count 3 times)
category_reviews = (lines[['order_id', 'category', 'review']].dropna(subset=['review']).drop_duplicates(['order_id', 'category']))
category_avg_review = category_reviews.groupby('category')['review'].mean().rename('review')
cat = cat.merge(category_avg_review, on='category', how='left')
cat['revenue_share'] = cat.revenue / cat.revenue.sum()
cat = cat.sort_values('revenue', ascending=False); cat['cum_share'] = cat.revenue_share.cumsum()
T['category'] = cat
T['category_review'] = cat[cat.orders >= 300].sort_values('review')[['category', 'orders', 'review', 'revenue']]

# ---------- 7. GEOGRAPHY ----------
st = orders.groupby('customer_state').agg(orders=('order_id', 'count'), revenue=('revenue', 'sum'), aov=('revenue', 'mean'),
                                          freight=('freight', 'sum'), delivery_days=('delivery_days', 'mean'),
                                          late=('late', 'mean'), review=('review', 'mean')).reset_index()
st['freight_pct'] = st.freight / st.revenue; st['revenue_share'] = st.revenue / st.revenue.sum()
T['state'] = st.sort_values('revenue', ascending=False)

# ---------- 8. DELIVERY vs SATISFACTION ----------
dd = orders[orders.delivery_days.notna() & orders.review.notna()].copy()
T['review_dist'] = orders.review.round().value_counts().sort_index().rename_axis('score').reset_index(name='orders')
dd['late_flag'] = np.where(dd.late == 1, 'Late', 'On time')
T['late_review'] = dd.groupby('late_flag').agg(orders=('order_id', 'count'), avg_review=('review', 'mean'),
                                              avg_days=('delivery_days', 'mean')).reset_index()
dd['bucket'] = pd.cut(dd.delivery_days, [-1, 7, 14, 21, 1000], labels=['0-7 days', '8-14 days', '15-21 days', '22+ days'])
T['days_review'] = dd.groupby('bucket', observed=True).agg(orders=('order_id', 'count'), avg_review=('review', 'mean')).reset_index()
T['late_by_month'] = orders.groupby('ym').late.mean().rename('late_pct').reset_index()

# ---------- 9. PAYMENTS ----------
pt = orders.groupby('pay_type').agg(orders=('order_id', 'count'), revenue=('revenue', 'sum'), aov=('revenue', 'mean')).reset_index()
pt['order_share'] = pt.orders / pt.orders.sum(); T['payment_type'] = pt.sort_values('orders', ascending=False)
orders['inst_band'] = pd.cut(orders.installments.fillna(1), [0, 1, 3, 6, 10, 100], labels=['1 (upfront)', '2-3', '4-6', '7-10', '11+'])
T['installments'] = orders.groupby('inst_band', observed=True).agg(orders=('order_id', 'count'), aov=('revenue', 'mean')).reset_index()

# ---------- 10. SELLERS ----------
sl = lines.groupby('seller_id').agg(revenue=('price', 'sum'), orders=('order_id', 'nunique'))
# review is per ORDER: count each order once per seller
seller_reviews = (lines[['order_id', 'seller_id', 'review']].dropna(subset=['review']).drop_duplicates(['order_id', 'seller_id']))
seller_avg_review = seller_reviews.groupby('seller_id')['review'].mean().rename('review')
sl = sl.join(seller_avg_review)
sl = sl.sort_values('revenue', ascending=False)
sl['cum'] = sl.revenue.cumsum() / sl.revenue.sum()
n = len(sl)
T['seller_conc'] = pd.DataFrame({'Top % of sellers': [1, 5, 10, 20], 'Share of revenue': [sl.cum.iloc[int(n * p / 100) - 1] for p in [1, 5, 10, 20]]})
T['seller_summary'] = pd.DataFrame({'Metric': ['Active sellers', 'Sellers with 1-5 orders', 'Median orders per seller', 'Sellers with avg review < 3.5 (min 20 orders)'],
                                    'Value': [n, (sl.orders <= 5).sum(), sl.orders.median(), ((sl.review < 3.5) & (sl.orders >= 20)).sum()]})

for k, v in T.items():
    v.to_csv(os.path.join(OUT_DIR, f'{k}.csv'), index=False)
if __name__ == '__main__':
    pd.set_option('display.width', 200, 'display.max_columns', 20)
    for k, v in T.items():
        print('\n==', k); print(v.head(12).round(4).to_string(index=False))

# ---------- 11. EXPORT CLEAN ORDER-LEVEL TABLE (for the repo) ----------
if __name__ == '__main__':
    cols = ['order_id', 'customer_unique_id', 'customer_state', 'order_status', 'order_purchase_timestamp', 'order_delivered_customer_date',
            'order_estimated_delivery_date', 'revenue', 'freight', 'n_items', 'review', 'pay_type', 'installments', 'delivery_days', 'late']
    orders[cols].round(2).to_csv(os.path.join(OUT_DIR, 'orders_clean.csv'), index=False)
    print('orders_clean rows:', len(orders))
