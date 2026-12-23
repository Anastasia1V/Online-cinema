-- Оформляет подписку и покупку одной функцией в одной транзакции.
BEGIN;

SELECT buy_subscription(
    (SELECT user_id FROM users WHERE user_name = 'admin'),
    (SELECT type_id FROM subscription_types ORDER BY type_id LIMIT 1),
    1
) AS new_subscription_id;

COMMIT;

-- Проверка: у новой подписки должна быть одна запись в purchases.
SELECT
    s.subscription_id,
    s.sub_state,
    s.sub_start,
    s.sub_end,
    p.payment_amount,
    p.purchased_at
FROM subscriptions s
JOIN purchases p ON p.subscription_id = s.subscription_id
WHERE s.user_id = (
    SELECT user_id FROM users WHERE user_name = 'admin'
)
ORDER BY s.subscription_id DESC
LIMIT 1;
