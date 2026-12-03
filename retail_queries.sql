CREATE DATABASE retail_db;
USE retail_db;
SELECT * FROM cleaned_retail_orders LIMIT 10;
#Top 10 products that give highest revenue
SELECT sub_category, ROUND(SUM(total_sales), 2) AS total_revenue
FROM cleaned_retail_orders
GROUP BY sub_category
ORDER BY total_revenue DESC
LIMIT 10;
#Top 5 highest-selling products by state
WITH cte AS (
    SELECT state, 
           sub_category, 
           ROUND(SUM(total_sales), 2) AS sales,
           ROW_NUMBER() OVER (PARTITION BY state ORDER BY SUM(total_sales) DESC) AS rn
    FROM cleaned_retail_orders
    GROUP BY state, sub_category
)
SELECT state, sub_category, sales
FROM cte
WHERE rn <= 5;
#Year-over-year (YoY) monthly sales comparison
WITH cte AS (
    SELECT YEAR(order_date) AS order_year,
           MONTH(order_date) AS order_month,
           SUM(total_sales) AS sales
    FROM cleaned_retail_orders
    GROUP BY YEAR(order_date), MONTH(order_date)
)
SELECT order_month,
       ROUND(SUM(CASE WHEN order_year = 2024 THEN sales ELSE 0 END), 2) AS sales_2022,
       ROUND(SUM(CASE WHEN order_year = 2025 THEN sales ELSE 0 END), 2) AS sales_2023
FROM cte
GROUP BY order_month
ORDER BY order_month;
#Highest-selling month by category
WITH cte AS (
    SELECT category,
           DATE_FORMAT(order_date, '%Y-%m') AS order_year_month,
           ROUND(SUM(total_sales), 2) AS sales,
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY SUM(total_sales) DESC) AS rn
    FROM cleaned_retail_orders
    GROUP BY category, DATE_FORMAT(order_date, '%Y-%m')
)
SELECT category, order_year_month, sales
FROM cte
WHERE rn = 1;
#Subcategories with year-over-year growth from 2024 to 2025
WITH cte AS (
    SELECT sub_category,
           YEAR(order_date) AS order_year,
           SUM(total_sales) AS sales
    FROM cleaned_retail_orders
    GROUP BY sub_category, YEAR(order_date)
),
cte2 AS (
    SELECT sub_category,
           SUM(CASE WHEN order_year = 2024 THEN sales ELSE 0 END) AS sales_2024,
           SUM(CASE WHEN order_year = 2025 THEN sales ELSE 0 END) AS sales_2025
    FROM cte
    GROUP BY sub_category
)
SELECT sub_category,
       ROUND(sales_2024, 2) AS sales_2024,
       ROUND(sales_2025, 2) AS sales_2025,
       ROUND(((sales_2025 - sales_2024) / NULLIF(sales_2024, 0)) * 100, 2) AS growth_percentage
FROM cte2
ORDER BY growth_percentage DESC
LIMIT 5;
#Total profit grouped by category and shipping mode
SELECT category, 
       ship_mode, 
       ROUND(SUM(profit), 2) AS total_profit
FROM cleaned_retail_orders
GROUP BY category, ship_mode
ORDER BY category, total_profit DESC;
#Total order count, average order value (AOV), and total profit grouped by customer segment
SELECT segment,
       COUNT(DISTINCT order_id) AS total_orders,
       ROUND(AVG(total_sales), 2) AS avg_order_value,
       ROUND(SUM(profit), 2) AS total_profit
FROM cleaned_retail_orders
GROUP BY segment
ORDER BY total_profit DESC;
USE retail_db;
SELECT * FROM cleaned_retail_orders;








