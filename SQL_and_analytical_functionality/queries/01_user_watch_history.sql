-- Последние просмотры с именами из профиля (JOIN 4 таблиц)
SELECT
    u.user_name,
    p.display_name,
    m.movie_title,
    h.watched_at
FROM history h
JOIN users u ON h.user_id = u.user_id
JOIN profiles p ON u.user_id = p.user_id
JOIN movies m ON h.movie_id = m.movie_id
ORDER BY h.watched_at DESC, h.history_id DESC
LIMIT 50;
