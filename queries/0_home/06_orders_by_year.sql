-- title: Orders by year
-- chart: bar
-- x: year
-- y: orders
-- question: Example (already built)
-- takeaway: 

-- tip: CAST the year to text so each year gets its own bar
SELECT CAST(YEAR(order_date) AS CHAR) AS year,
       COUNT(*) AS orders
FROM orders
GROUP BY year
ORDER BY year;
