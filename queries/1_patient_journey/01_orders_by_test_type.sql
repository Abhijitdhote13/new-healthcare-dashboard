-- title: Orders by test type
-- chart: bar
-- x: test_type
-- y: orders
-- question: Example (already built)
-- takeaway: 

SELECT test_type, COUNT(*) AS orders
FROM orders
GROUP BY test_type
ORDER BY orders DESC;
