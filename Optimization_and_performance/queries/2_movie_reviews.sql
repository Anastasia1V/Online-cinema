-- Отзывы и средняя оценка фильма (карточка фильма)
EXPLAIN (ANALYZE, BUFFERS)
SELECT COUNT(*) AS reviews_count, AVG(review_rating) AS avg_rating
FROM reviews
WHERE movie_id = 100;
