WITH deduped AS (
  SELECT DISTINCT *
  FROM raw_orders
  WHERE COALESCE(is_test_order, FALSE) = FALSE
),
normalized AS (
  SELECT
    *,
    CASE
      WHEN UPPER(TRIM(tz_flag)) = 'UTC'
        THEN (order_ts AT TIME ZONE 'UTC') AT TIME ZONE 'Asia/Kolkata'
      ELSE order_ts
    END AS order_ts_ist,
    CASE LOWER(TRIM(city))
      WHEN 'bangalore' THEN 'Bengaluru'
      WHEN 'blr' THEN 'Bengaluru'
      WHEN 'hyd' THEN 'Hyderabad'
      ELSE INITCAP(TRIM(city))
    END AS city_clean
  FROM deduped
)
SELECT
  *,
  CASE
    WHEN EXTRACT(HOUR FROM order_ts_ist) BETWEEN 0 AND 3 THEN 'Night'
    ELSE 'Day'
  END AS daypart,
  (order_ts_ist >= TIMESTAMP '2026-09-28 00:00:00') AS since_launch
FROM normalized
WHERE LOWER(TRIM(status)) = 'delivered';
