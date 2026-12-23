-- Поиск фильма по названию без учёта регистра
EXPLAIN (ANALYZE, BUFFERS)
SELECT movie_id, movie_title, release_year
FROM movies
WHERE LOWER(movie_title) = (
    SELECT LOWER(movie_title) FROM movies WHERE movie_id = 100
);
