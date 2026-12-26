WITH store_night_alloc AS (
  SELECT
    city_clean,
    night_date,
    SUM(night_store_cost) / NULLIF(COUNT(DISTINCT store_id), 0) AS cost_per_store_night
  FROM store_nights
  GROUP BY 1, 2
),
order_margins AS (
  SELECT
    o.order_id,
    o.city_clean,
    o.daypart,
    o.since_launch,
    COALESCE(o.gmv, 0) - COALESCE(o.refund_amount, 0) - COALESCE(o.discount_amount, 0) AS net_revenue,
    COALESCE(o.rider_cost, 0) + COALESCE(o.packaging_cost, 0)
      + CASE WHEN o.daypart = 'Night' THEN COALESCE(s.cost_per_store_night, 0) ELSE 0 END AS total_cost
  FROM cleaned_orders o
  LEFT JOIN store_night_alloc s
    ON o.city_clean = s.city_clean
   AND CAST(o.order_ts_ist AS DATE) = s.night_date
)
SELECT
  city_clean,
  daypart,
  COUNT(*) AS orders,
  AVG(net_revenue - total_cost) AS contribution_margin_per_order
FROM order_margins
WHERE since_launch
GROUP BY 1, 2;
