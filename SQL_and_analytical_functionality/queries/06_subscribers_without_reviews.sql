-- Платили за подписку, но не оставили ни одного отзыва (NOT EXISTS)
SELECT
    u.user_id,
    u.user_name
FROM users u
WHERE EXISTS (
    SELECT 1
    FROM subscriptions s
    JOIN purchases p ON s.subscription_id = p.subscription_id
    WHERE s.user_id = u.user_id
)
AND NOT EXISTS (
    SELECT 1
    FROM reviews r
    WHERE r.user_id = u.user_id
)
ORDER BY u.user_id;
