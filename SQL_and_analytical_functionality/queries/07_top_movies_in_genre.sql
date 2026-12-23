-- ТОП-3 фильмов каждого жанра по просмотрам (RANK, ROW_NUMBER)
WITH movie_views AS (
    SELECT
        g.genre_name,
        m.movie_id,
        m.movie_title,
        COUNT(h.history_id) AS views_count
    FROM genres g
    JOIN movie_genres mg ON g.genre_id = mg.genre_id
    JOIN movies m ON mg.movie_id = m.movie_id
    LEFT JOIN history h ON m.movie_id = h.movie_id
    GROUP BY g.genre_id, g.genre_name, m.movie_id, m.movie_title
),
ranked AS (
    SELECT
        genre_name,
        movie_id,
        movie_title,
        views_count,
        RANK() OVER (
            PARTITION BY genre_name
            ORDER BY views_count DESC
        ) AS rank_position,
        ROW_NUMBER() OVER (
            PARTITION BY genre_name
            ORDER BY views_count DESC, movie_id
        ) AS row_position
    FROM movie_views
)
SELECT genre_name, movie_title, views_count, rank_position
FROM ranked
WHERE row_position <= 3
ORDER BY genre_name, row_position;
