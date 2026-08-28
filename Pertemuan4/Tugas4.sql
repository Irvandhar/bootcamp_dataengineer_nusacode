-- 1. show product category_name ,total_order, dan total_revenue
select dp.product_category_name,count(distinct(fo.order_id))as total_order ,round(sum(foi.price),2) as total_revenue from fact_order fo 
left join fact_order_item foi on foi.order_id = fo.order_id
inner join dim_product dp on dp.product_id = foi.product_id
left join fact_order_payment fop on fop.order_id = fo.order_id
where fo.order_status not in('unavailable','canceled')
group by dp.product_category_name
order by sum(foi.price) desc;

-- 2. show product category_name, total_order, avg_rating, dan total_revenue
select
	dp.product_category_name,
	count(DISTINCT(fo.order_id))as total_order,
	round(avg(a.review_score), 1) as avg_rating,
	round(sum(foi.price), 2) as total_revenue
from
	fact_order fo
left join fact_order_item foi on
	foi.order_id = fo.order_id
inner join dim_product dp on
	dp.product_id = foi.product_id
left join (
	select
		t.order_id,
		avg(t.review_score) as review_score
	from
		fact_order_review t
	GROUP BY
		t.order_id)a on
	a.order_id = fo.order_id
where
	fo.order_status not in('unavailable', 'canceled')
group by
	dp.product_category_name
order by
	sum(foi.price) desc;

-- 3. show product category_name, total_order, dan total_revenue
select dp.product_category_name,count(distinct(fo.order_id))as total_order ,round(sum(foi.price),2) as total_revenue from fact_order fo 
left join fact_order_item foi on foi.order_id = fo.order_id
inner join dim_product dp on dp.product_id = foi.product_id
left join fact_order_payment fop on fop.order_id = fo.order_id
where fo.order_status not in('unavailable','canceled')
group by dp.product_category_name
order by total_revenue desc limit 10;