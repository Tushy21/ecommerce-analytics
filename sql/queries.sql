-- ================================================================
-- sql/queries.sql — Business Queries for E-Commerce Analytics
-- Dataset: Olist Brazilian E-Commerce
-- Run via: python sql/run_queries.py
-- ================================================================


-- ────────────────────────────────────────────────────────────────
-- Q1: Top 10 Revenue Categories
-- Business Use: Identify which categories drive the most revenue
--               to prioritize assortment and promotion budgets.
-- ────────────────────────────────────────────────────────────────
-- Q1_TOP_REVENUE_CATEGORIES
SELECT
    category,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(AVG(price), 2) AS avg_price,
    ROUND(SUM(revenue) * 100.0 / (SELECT SUM(revenue) FROM ecommerce), 2) AS revenue_share_pct
FROM ecommerce
GROUP BY category
ORDER BY total_revenue DESC
LIMIT 10;


-- ────────────────────────────────────────────────────────────────
-- Q2: Monthly Revenue Trend
-- Business Use: Track MoM growth to identify seasonality and
--               measure impact of campaigns.
-- ────────────────────────────────────────────────────────────────
-- Q2_MONTHLY_REVENUE_TREND
SELECT
    order_month,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_unique_id) AS unique_customers,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(AVG(price), 2) AS avg_order_value
FROM ecommerce
GROUP BY order_month
ORDER BY order_month;


-- ────────────────────────────────────────────────────────────────
-- Q3: AOV (Average Order Value) by Category
-- Business Use: Determine which categories have premium pricing
--               potential vs volume-driven value.
-- ────────────────────────────────────────────────────────────────
-- Q3_AOV_BY_CATEGORY
SELECT
    category,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(AVG(price), 2) AS avg_order_value,
    ROUND(MIN(price), 2) AS min_price,
    ROUND(MAX(price), 2) AS max_price,
    ROUND(AVG(review_score), 2) AS avg_review_score
FROM ecommerce
GROUP BY category
HAVING total_orders >= 50
ORDER BY avg_order_value DESC
LIMIT 15;


-- ────────────────────────────────────────────────────────────────
-- Q4: Repeat Purchase Rate
-- Business Use: Measure customer retention — how many customers
--               came back? Critical metric at Myntra scale.
-- ────────────────────────────────────────────────────────────────
-- Q4_REPEAT_PURCHASE_RATE
SELECT
    CASE
        WHEN order_count = 1 THEN 'One-time Buyer'
        WHEN order_count = 2 THEN 'Repeat Buyer (2x)'
        WHEN order_count >= 3 THEN 'Loyal Buyer (3x+)'
    END AS buyer_segment,
    COUNT(*) AS customer_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(DISTINCT customer_unique_id) FROM ecommerce), 2) AS pct_of_total
FROM (
    SELECT
        customer_unique_id,
        COUNT(DISTINCT order_id) AS order_count
    FROM ecommerce
    GROUP BY customer_unique_id
) subq
GROUP BY buyer_segment
ORDER BY customer_count DESC;


-- ────────────────────────────────────────────────────────────────
-- Q5: Hourly Demand Pattern
-- Business Use: Identify peak shopping hours to optimize
--               ad spend timing and flash sale scheduling.
-- ────────────────────────────────────────────────────────────────
-- Q5_HOURLY_DEMAND_PATTERN
SELECT
    order_hour,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(AVG(price), 2) AS avg_price
FROM ecommerce
GROUP BY order_hour
ORDER BY order_hour;


-- ────────────────────────────────────────────────────────────────
-- Q6: Price Bucket Performance
-- Business Use: Which price ranges convert best? Helps pricing
--               team set optimal MRPs and discount strategies.
-- ────────────────────────────────────────────────────────────────
-- Q6_PRICE_BUCKET_PERFORMANCE
SELECT
    price_bucket,
    COUNT(*) AS total_items,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(AVG(review_score), 2) AS avg_satisfaction,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days
FROM ecommerce
GROUP BY price_bucket
ORDER BY
    CASE price_bucket
        WHEN '$0-25' THEN 1
        WHEN '$25-50' THEN 2
        WHEN '$50-100' THEN 3
        WHEN '$100-200' THEN 4
        WHEN '$200-500' THEN 5
        WHEN '$500+' THEN 6
    END;


-- ────────────────────────────────────────────────────────────────
-- Q7: Top 10 Customer States by Revenue (Regional Performance)
-- Business Use: Geographic demand mapping — where should
--               Myntra/Olist invest in logistics and marketing?
-- ────────────────────────────────────────────────────────────────
-- Q7_REGIONAL_PERFORMANCE
SELECT
    customer_state,
    customer_region,
    COUNT(DISTINCT customer_unique_id) AS unique_customers,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(AVG(price), 2) AS avg_order_value,
    ROUND(AVG(review_score), 2) AS avg_review_score,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days
FROM ecommerce
GROUP BY customer_state, customer_region
ORDER BY total_revenue DESC
LIMIT 10;


-- ────────────────────────────────────────────────────────────────
-- Q8: Customer Satisfaction vs Delivery Speed
-- Business Use: Quantify the impact of delivery delays on
--               customer satisfaction — key for ops decisions.
-- ────────────────────────────────────────────────────────────────
-- Q8_DELIVERY_VS_SATISFACTION
SELECT
    CASE
        WHEN delivery_days <= 7 THEN '1-7 days'
        WHEN delivery_days <= 14 THEN '8-14 days'
        WHEN delivery_days <= 21 THEN '15-21 days'
        WHEN delivery_days <= 30 THEN '22-30 days'
        ELSE '30+ days'
    END AS delivery_bucket,
    COUNT(*) AS order_count,
    ROUND(AVG(review_score), 2) AS avg_review_score,
    ROUND(AVG(price), 2) AS avg_price,
    ROUND(SUM(revenue), 2) AS total_revenue
FROM ecommerce
WHERE delivery_days IS NOT NULL
GROUP BY delivery_bucket
ORDER BY
    CASE delivery_bucket
        WHEN '1-7 days' THEN 1
        WHEN '8-14 days' THEN 2
        WHEN '15-21 days' THEN 3
        WHEN '22-30 days' THEN 4
        ELSE 5
    END;
