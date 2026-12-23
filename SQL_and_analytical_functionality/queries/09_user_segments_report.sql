-- Комплексный отчёт: сегменты пользователей по активности и их вклад в выручку
WITH payments AS (
    SELECT s.user_id, SUM(p.payment_amount) AS paid
    FROM subscriptions s
    JOIN purchases p ON s.subscription_id = p.subscription_id
    GROUP BY s.user_id
),
views AS (
    SELECT user_id, COUNT(*) AS views_count
    FROM history
    GROUP BY user_id
),
user_data AS (
    SELECT
        u.user_id,
        COALESCE(p.paid, 0) AS paid,
        COALESCE(v.views_count, 0) AS views_count,
        CASE
            WHEN COALESCE(v.views_count, 0) = 0 THEN 'не смотрят'
            WHEN v.views_count <= 2 THEN 'смотрят редко'
            ELSE 'смотрят часто'
        END AS segment
    FROM users u
    LEFT JOIN payments p ON u.user_id = p.user_id
    LEFT JOIN views v ON u.user_id = v.user_id
),
segments AS (
    SELECT
        segment,
        COUNT(*) AS users_count,
        SUM(views_count) AS views_count,
        SUM(paid) AS revenue
    FROM user_data
    GROUP BY segment
)
SELECT
    segment,
    users_count,
    views_count,
    revenue,
    ROUND(100.0 * revenue / NULLIF(SUM(revenue) OVER (), 0), 2)
        AS revenue_percent,
    RANK() OVER (ORDER BY revenue DESC) AS revenue_rank
FROM segments
ORDER BY revenue_rank, segment;
