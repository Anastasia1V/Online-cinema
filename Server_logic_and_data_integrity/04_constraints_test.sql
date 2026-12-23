-- Демонстрация ограничений. Команды, помеченные INVALID, должны завершиться
-- ошибкой PostgreSQL; выполняйте их по отдельности.

-- INVALID: UNIQUE по user_name.
INSERT INTO users (user_name, user_email, password_hash, user_birthdate)
SELECT user_name, 'duplicate@example.test', 'hash', DATE '1999-09-09'
FROM users
ORDER BY user_id
LIMIT 1;

-- INVALID: год вне диапазона предметной области.
INSERT INTO movies (movie_title, release_year, movie_duration, age_restriction)
VALUES ('Некорректный год', 1800, 90, 0);

-- INVALID: длительность должна быть положительной.
INSERT INTO movies (movie_title, release_year, movie_duration, age_restriction)
VALUES ('Некорректная длительность', 2020, -1, 0);

-- INVALID: возрастной рейтинг - одно из фиксированных значений.
INSERT INTO movies (movie_title, release_year, movie_duration, age_restriction)
VALUES ('Некорректный рейтинг', 2020, 80, 8);

-- INVALID: оценка от 1 до 10.
INSERT INTO reviews (user_id, movie_id, review_rating, review_title)
VALUES (1, 1, 11, 'Некорректная оценка');

-- INVALID: цена тарифа не может быть отрицательной.
INSERT INTO subscription_types (type_name, monthly_price)
VALUES ('Отрицательный тариф', -10);

-- INVALID: конец подписки должен быть позже начала.
INSERT INTO subscriptions (user_id, type_id, sub_start, sub_end, sub_state)
VALUES (1, 1, DATE '2026-02-01', DATE '2026-01-01', 'expired');

-- INVALID: состояние должно быть одним из разрешённых.
INSERT INTO subscriptions (user_id, type_id, sub_start, sub_end, sub_state)
VALUES (1, 1, DATE '2020-01-01', DATE '2020-02-01', 'paused');

-- INVALID: сумма покупки не может быть отрицательной.
INSERT INTO purchases (subscription_id, payment_amount)
VALUES (1, -10);

-- INVALID: внешний ключ на пользователя.
INSERT INTO favorites (user_id, movie_id) VALUES (-1, 1);

-- INVALID: используемый жанр защищён ON DELETE RESTRICT.
DELETE FROM genres
WHERE genre_id = (SELECT genre_id FROM movie_genres LIMIT 1);

-- INVALID: повторный отзыв пользователя на тот же фильм.
INSERT INTO reviews (user_id, movie_id, review_rating, review_title)
VALUES (1, 1, 8, 'Повторный отзыв');

-- INVALID: просмотр не может находиться в будущем.
INSERT INTO history (user_id, movie_id, watched_at)
VALUES (1, 1, NOW() + INTERVAL '1 day');

-- Важно: возрастной рейтинг не запрещает запись просмотра в history.
INSERT INTO history (user_id, movie_id, watched_at)
SELECT 1, movie_id, NOW()
FROM movies
WHERE age_restriction = 18
LIMIT 1;
