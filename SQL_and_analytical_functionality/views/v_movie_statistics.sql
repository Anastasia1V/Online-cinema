-- Просмотры и отзывы агрегируются отдельно, чтобы JOIN не размножал строки.
CREATE OR REPLACE VIEW v_movie_statistics AS
WITH views AS (
    SELECT movie_id, COUNT(*) AS views_count
    FROM history
    GROUP BY movie_id
),
ratings AS (
    SELECT
        movie_id,
        COUNT(*) AS reviews_count,
        ROUND(AVG(review_rating), 2) AS avg_rating
    FROM reviews
    GROUP BY movie_id
)
SELECT
    m.movie_id,
    m.movie_title,
    COALESCE(v.views_count, 0) AS views_count,
    COALESCE(r.reviews_count, 0) AS reviews_count,
    r.avg_rating
FROM movies m
LEFT JOIN views v ON v.movie_id = m.movie_id
LEFT JOIN ratings r ON r.movie_id = m.movie_id;
