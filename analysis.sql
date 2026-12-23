USE air_quality;
-- Daily average PM2.5 per city (IST)
SELECT city, DATE(time + INTERVAL '5:30' HOUR_MINUTE) AS day, ROUND(AVG(pm2_5), 1) AS avg_pm2_5
FROM readings GROUP BY city, day ORDER BY day, avg_pm2_5 DESC;

-- Worst three hours for each city (MySQL 8)
SELECT city, time AS time_utc, pm2_5 FROM (
  SELECT city, time, pm2_5,
         ROW_NUMBER() OVER (PARTITION BY city ORDER BY pm2_5 DESC) AS rn
  FROM readings WHERE pm2_5 IS NOT NULL
) ranked WHERE rn <= 3;
