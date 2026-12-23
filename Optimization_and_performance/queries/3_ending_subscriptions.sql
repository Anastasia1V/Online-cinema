-- Активные подписки, которые закончатся за 7 дней (напоминания)
EXPLAIN (ANALYZE, BUFFERS)
SELECT subscription_id, user_id, sub_end
FROM subscriptions
WHERE sub_state = 'active'
    AND sub_end <= CURRENT_DATE + 7
ORDER BY sub_end;
