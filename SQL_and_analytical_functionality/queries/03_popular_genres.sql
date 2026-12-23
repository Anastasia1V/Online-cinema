-- Популярность жанров (GROUP BY, HAVING)
SELECT
    g.genre_name,
    COUNT(h.history_id) AS views_count,
    COUNT(DISTINCT h.user_id) AS viewers_count,
    SUM(m.movie_duration) AS total_minutes
FROM genres g
JOIN movie_genres mg ON g.genre_id = mg.genre_id
JOIN movies m ON mg.movie_id = m.movie_id
JOIN history h ON m.movie_id = h.movie_id
GROUP BY g.genre_id, g.genre_name
HAVING COUNT(h.history_id) >= 2
ORDER BY views_count DESC, g.genre_name;
