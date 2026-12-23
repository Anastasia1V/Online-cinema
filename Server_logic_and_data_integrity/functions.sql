-- Средняя оценка фильма. Для фильма без отзывов функция вернёт NULL.
CREATE OR REPLACE FUNCTION get_movie_rating(p_movie_id BIGINT)
RETURNS NUMERIC
LANGUAGE SQL
STABLE
AS $$
    SELECT ROUND(AVG(review_rating), 2)
    FROM reviews
    WHERE movie_id = p_movie_id;
$$;

-- Покупка - одна атомарная операция над subscriptions и purchases.
-- Блокировка строки пользователя сериализует одновременные покупки.
CREATE OR REPLACE FUNCTION buy_subscription(
    p_user_id BIGINT,
    p_type_id BIGINT,
    p_months INTEGER
)
RETURNS BIGINT
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, public, pg_temp
AS $$
DECLARE
    v_price NUMERIC(10, 2);
    v_start DATE;
    v_state VARCHAR(20);
    v_subscription_id BIGINT;
BEGIN
    IF p_months IS NULL OR p_months NOT BETWEEN 1 AND 12 THEN
        RAISE EXCEPTION 'Количество месяцев должно быть от 1 до 12'
            USING ERRCODE = '23514';
    END IF;

    PERFORM 1
    FROM users
    WHERE user_id = p_user_id
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Пользователь не найден'
            USING ERRCODE = '23503';
    END IF;

    SELECT monthly_price
    INTO v_price
    FROM subscription_types
    WHERE type_id = p_type_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Тип подписки не найден'
            USING ERRCODE = '23503';
    END IF;

    UPDATE subscriptions
    SET sub_state = 'expired'
    WHERE user_id = p_user_id
      AND sub_state = 'active'
      AND sub_end <= CURRENT_DATE;

    SELECT GREATEST(CURRENT_DATE, COALESCE(MAX(sub_end), CURRENT_DATE))
    INTO v_start
    FROM subscriptions
    WHERE user_id = p_user_id
      AND sub_state <> 'cancelled';

    IF v_start > CURRENT_DATE THEN
        v_state := 'future';
    ELSE
        v_state := 'active';
    END IF;

    INSERT INTO subscriptions (
        user_id, type_id, sub_start, sub_end, sub_state
    )
    VALUES (
        p_user_id,
        p_type_id,
        v_start,
        (v_start + make_interval(months => p_months))::DATE,
        v_state
    )
    RETURNING subscription_id INTO v_subscription_id;

    INSERT INTO purchases (subscription_id, payment_amount)
    VALUES (v_subscription_id, v_price * p_months);

    RETURN v_subscription_id;
END;
$$;

-- Отмена доступна только владельцу и только для active/future подписки.
CREATE OR REPLACE FUNCTION cancel_subscription(
    p_user_id BIGINT,
    p_subscription_id BIGINT,
    p_reason VARCHAR(200)
)
RETURNS VOID
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, public, pg_temp
AS $$
DECLARE
    v_state VARCHAR(20);
BEGIN
    IF p_reason IS NULL OR length(btrim(p_reason)) = 0 THEN
        RAISE EXCEPTION 'Укажите причину отмены'
            USING ERRCODE = '23514';
    END IF;

    SELECT sub_state
    INTO v_state
    FROM subscriptions
    WHERE subscription_id = p_subscription_id
      AND user_id = p_user_id
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Подписка не найдена'
            USING ERRCODE = '23503';
    END IF;

    IF v_state NOT IN ('active', 'future') THEN
        RAISE EXCEPTION 'Эту подписку нельзя отменить'
            USING ERRCODE = '23514';
    END IF;

    UPDATE subscriptions
    SET sub_state = 'cancelled',
        cancel_reason = p_reason
    WHERE subscription_id = p_subscription_id;
END;
$$;

-- Регистрация просмотра. Ограничения FK и триггер проверяют входные данные.
CREATE OR REPLACE FUNCTION record_watch(
    p_user_id BIGINT,
    p_movie_id BIGINT,
    p_watched_at TIMESTAMPTZ DEFAULT NOW()
)
RETURNS BIGINT
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, public, pg_temp
AS $$
DECLARE
    v_history_id BIGINT;
BEGIN
    INSERT INTO history (user_id, movie_id, watched_at)
    VALUES (p_user_id, p_movie_id, COALESCE(p_watched_at, NOW()))
    RETURNING history_id INTO v_history_id;

    RETURN v_history_id;
END;
$$;

-- Плановое обновление состояний по датам.
CREATE OR REPLACE PROCEDURE update_sub_states()
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, public, pg_temp
AS $$
BEGIN
    UPDATE subscriptions
    SET sub_state = 'expired'
    WHERE sub_state = 'active'
      AND sub_end <= CURRENT_DATE;

    UPDATE subscriptions
    SET sub_state = 'active'
    WHERE sub_state = 'future'
      AND sub_start <= CURRENT_DATE
      AND sub_end > CURRENT_DATE;
END;
$$;

-- Функция обновления материализованного отчёта объявлена в SQL-файле VIEW.


-- Функции записи не должны быть доступны роли PUBLIC.
REVOKE ALL ON FUNCTION buy_subscription(BIGINT, BIGINT, INTEGER) FROM PUBLIC;
REVOKE ALL ON FUNCTION cancel_subscription(BIGINT, BIGINT, VARCHAR) FROM PUBLIC;
REVOKE ALL ON FUNCTION record_watch(BIGINT, BIGINT, TIMESTAMPTZ) FROM PUBLIC;
REVOKE ALL ON PROCEDURE update_sub_states() FROM PUBLIC;
