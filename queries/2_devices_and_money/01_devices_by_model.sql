-- title: Devices by model
-- chart: bar
-- x: device_model
-- y: devices
-- question: Example (already built)
-- takeaway: 

SELECT device_model, COUNT(*) AS devices
FROM devices
GROUP BY device_model
ORDER BY devices DESC;
