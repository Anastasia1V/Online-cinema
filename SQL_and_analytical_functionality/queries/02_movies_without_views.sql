-- Фильмы, которые никто не смотрел (LEFT JOIN): кандидаты в подборки
SELECT
    m.movie_id,
    m.movie_title,
    STRING_AGG(g.genre_name, ', ' ORDER BY g.genre_name) AS genres
FROM movies m
LEFT JOIN history h ON m.movie_id = h.movie_id
LEFT JOIN movie_genres mg ON m.movie_id = mg.movie_id
LEFT JOIN genres g ON mg.genre_id = g.genre_id
WHERE h.history_id IS NULL
GROUP BY m.movie_id, m.movie_title
ORDER BY m.movie_id;
