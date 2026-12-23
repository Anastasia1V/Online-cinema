-- История просмотров одного пользователя (личный кабинет)
EXPLAIN (ANALYZE, BUFFERS)
SELECT history_id, movie_id, watched_at
FROM history
WHERE user_id = (SELECT MAX(user_id) FROM history)
ORDER BY watched_at DESC;
