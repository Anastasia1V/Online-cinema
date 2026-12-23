-- Перерывы между просмотрами пользователя (LAG)
SELECT
    user_id,
    movie_title,
    watched_at,
    watched_at - LAG(watched_at) OVER (
        PARTITION BY user_id
        ORDER BY watched_at, history_id
    ) AS interval_from_previous
FROM v_watch_history
ORDER BY user_id, watched_at, history_id
LIMIT 100;
