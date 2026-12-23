-- Комплексный отчёт: выручка, доля тарифа, изменение и накопительный итог
WITH type_month AS (
    SELECT
        DATE_TRUNC('month', p.purchased_at)::DATE AS sale_month,
        st.type_name,
        COUNT(*) AS purchases_count,
        SUM(p.payment_amount) AS type_revenue
    FROM purchases p
    JOIN subscriptions s ON p.subscription_id = s.subscription_id
    JOIN subscription_types st ON s.type_id = st.type_id
    GROUP BY DATE_TRUNC('month', p.purchased_at)::DATE, st.type_name
),
month_total AS (
    SELECT sale_month, SUM(type_revenue) AS month_revenue
    FROM type_month
    GROUP BY sale_month
),
month_compare AS (
    SELECT
        sale_month,
        month_revenue,
        LAG(month_revenue) OVER (ORDER BY sale_month) AS previous_revenue,
        SUM(month_revenue) OVER (ORDER BY sale_month) AS total_revenue
    FROM month_total
)
SELECT
    tm.sale_month,
    tm.type_name,
    tm.purchases_count,
    tm.type_revenue,
    ROUND(100.0 * tm.type_revenue / mc.month_revenue, 2) AS type_percent,
    mc.month_revenue,
    mc.month_revenue - mc.previous_revenue AS month_change,
    mc.total_revenue
FROM type_month tm
JOIN month_compare mc ON tm.sale_month = mc.sale_month
ORDER BY tm.sale_month, tm.type_name;
