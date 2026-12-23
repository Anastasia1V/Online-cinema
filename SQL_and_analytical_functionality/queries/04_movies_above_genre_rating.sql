-- Фильмы с оценкой выше средней по своему жанру (коррелированный подзапрос)
SELECT
    g.genre_name,
    m.movie_title,
    get_movie_rating(m.movie_id) AS movie_rating
FROM movies m
JOIN movie_genres mg ON m.movie_id = mg.movie_id
JOIN genres g ON mg.genre_id = g.genre_id
WHERE (
    SELECT AVG(r.review_rating)
    FROM reviews r
    WHERE r.movie_id = m.movie_id
) > (
    SELECT AVG(r2.review_rating)
    FROM reviews r2
    JOIN movie_genres mg2 ON r2.movie_id = mg2.movie_id
    WHERE mg2.genre_id = g.genre_id
)
ORDER BY g.genre_name, movie_rating DESC, m.movie_id;
