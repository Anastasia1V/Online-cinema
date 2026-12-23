-- Активные подписчики с избранным: кому слать подборки (EXISTS)
SELECT
    u.user_id,
    u.user_name,
    u.user_email
FROM users u
WHERE EXISTS (
    SELECT 1
    FROM subscriptions s
    WHERE s.user_id = u.user_id
        AND s.sub_state = 'active'
)
AND EXISTS (
    SELECT 1
    FROM favorites f
    WHERE f.user_id = u.user_id
)
ORDER BY u.user_id;
