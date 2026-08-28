import pandas as pd

# Load data CSV 
fo = pd.read_csv('./Pertemuan3/archive/olist_orders_dataset.csv')
foi = pd.read_csv('./Pertemuan3/archive/olist_order_items_dataset.csv')
dp = pd.read_csv('./Pertemuan3/archive/olist_products_dataset.csv')
fop = pd.read_csv('./Pertemuan3/archive/olist_order_payments_dataset.csv')

filtered_fo = fo[~fo['order_status'].isin(['unavailable', 'canceled'])]

merged_df = filtered_fo.merge(foi, on='order_id', how='left')
merged_df = merged_df.merge(dp, on='product_id', how='inner')
merged_df = merged_df.merge(fop, on='order_id', how='left')

result = merged_df.groupby('product_category_name').agg(
    total_order=('order_id', 'nunique'),
    total_revenue=('price', 'sum')
).reset_index()
result['total_revenue'] = result['total_revenue'].round(2)
result = result.sort_values(by='total_revenue', ascending=False)
print(result)
