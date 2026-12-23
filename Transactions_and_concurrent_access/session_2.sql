-- Сессия 2. Запустить после того, как сессия 1 выполнила FOR UPDATE.
BEGIN;

-- Вызов ждёт освобождения строки пользователя сессией 1.
SELECT buy_subscription(1, 1, 1);

-- После COMMIT сессии 1 функция создаст следующую подписку
-- с началом после предыдущего периода (состояние future).
COMMIT;

SELECT subscription_id, sub_state, sub_start, sub_end
FROM subscriptions
WHERE user_id = 1
ORDER BY subscription_id DESC
LIMIT 2;
