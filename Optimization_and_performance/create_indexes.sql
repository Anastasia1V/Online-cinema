-- Составной индекс: фильтр по пользователю + готовый порядок по дате
CREATE INDEX IF NOT EXISTS idx_history_user_watched
ON history (user_id, watched_at DESC);

-- UNIQUE (user_id, movie_id) не помогает искать только по movie_id
CREATE INDEX IF NOT EXISTS idx_reviews_movie
ON reviews (movie_id);

-- Частичный индекс: только активные подписки
CREATE INDEX IF NOT EXISTS idx_subscriptions_active_end
ON subscriptions (sub_end)
WHERE sub_state = 'active';

-- Индекс по выражению
CREATE INDEX IF NOT EXISTS idx_movies_lower_title
ON movies (LOWER(movie_title));
