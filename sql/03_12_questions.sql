SELECT COUNT(*) AS q1_delivered_orders_16w FROM cleaned_orders WHERE status = 'delivered';

SELECT city_clean, SUM(gmv - COALESCE(refund_amount, 0)) AS net_gmv
FROM cleaned_orders WHERE since_launch AND status = 'delivered'
GROUP BY 1 ORDER BY net_gmv DESC;

SELECT 100.0 * AVG(CASE WHEN daypart = 'Night' THEN 1.0 ELSE 0.0 END) AS night_share_pct
FROM cleaned_orders WHERE since_launch AND status = 'delivered';

SELECT daypart, AVG(gmv) AS aov_gmv
FROM cleaned_orders WHERE since_launch AND status = 'delivered' GROUP BY 1;

SELECT daypart, 100.0 * AVG(CASE WHEN delivery_mins <= promised_mins THEN 1.0 ELSE 0.0 END) AS on_time_pct
FROM cleaned_orders WHERE since_launch AND status = 'delivered' GROUP BY 1;
