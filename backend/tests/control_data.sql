-- Небольшой фиксированный набор для проверок с заранее известным ответом.

INSERT INTO users (
    user_name,
    user_email,
    password_hash,
    user_birthdate
)
VALUES
    ('anna', 'anna@mail.ru', 'temporary-hash', '1990-01-01'),
    ('boris', 'boris@mail.ru', 'temporary-hash', '1991-01-01'),
    ('kid', 'kid@mail.ru', 'temporary-hash', '2018-01-01');

INSERT INTO profiles (user_id, display_name)
VALUES
    (1, 'Анна'),
    (2, 'Борис'),
    (3, 'Ребёнок');

INSERT INTO movies (
    movie_title,
    release_year,
    movie_duration,
    age_restriction
)
VALUES
    ('A', 2000, 100, 0),
    ('B', 2001, 90, 0),
    ('C', 2002, 80, 18);

INSERT INTO movie_genres (movie_id, genre_id)
SELECT m.movie_id, g.genre_id
FROM movies m
JOIN genres g ON g.genre_name = CASE
    WHEN m.movie_title IN ('A', 'B') THEN 'Драма'
    ELSE 'Комедия'
END
WHERE m.movie_title IN ('A', 'B', 'C');

INSERT INTO history (user_id, movie_id, watched_at)
VALUES
    (1, 1, '2026-01-10 10:00:00+00'),
    (1, 2, '2026-01-11 10:00:00+00'),
    (2, 1, '2026-01-12 10:00:00+00');


UPDATE subscription_types
SET monthly_price = CASE type_id
    WHEN 1 THEN 100
    WHEN 2 THEN 200
    ELSE monthly_price
END
WHERE type_id IN (1, 2);

INSERT INTO subscriptions (
    user_id,
    type_id,
    sub_start,
    sub_end,
    sub_state
)
VALUES
    (1, 1, '2026-01-01', '2026-02-01', 'expired'),
    (2, 2, '2026-01-01', '2026-02-01', 'expired'),
    (1, 1, '2026-02-01', '2026-03-01', 'expired');

INSERT INTO purchases (subscription_id, payment_amount, purchased_at)
VALUES
    (1, 100, '2026-01-01 10:00:00+00'),
    (2, 200, '2026-01-05 10:00:00+00'),
    (3, 100, '2026-02-01 10:00:00+00');

ANALYZE;
REFRESH MATERIALIZED VIEW mv_monthly_revenue;
