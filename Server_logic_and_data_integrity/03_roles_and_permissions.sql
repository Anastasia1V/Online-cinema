-- Роль приложения не владеет таблицами и получает только права API.
-- SECURITY DEFINER-функции принадлежат отдельной роли без LOGIN.
-- Создание БД, схемы и миграций выполняется административным подключением.

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles WHERE rolname = 'cinema_logic'
    ) THEN
        EXECUTE 'CREATE ROLE cinema_logic NOLOGIN';
    END IF;
END;
$$;

ALTER ROLE cinema_logic
    NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
    NOINHERIT NOREPLICATION NOBYPASSRLS;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO cinema_app, cinema_logic;

DO $$
BEGIN
    EXECUTE format(
        'GRANT CONNECT ON DATABASE %I TO cinema_app',
        current_database()
    );
END;
$$;

REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA public FROM cinema_app;
REVOKE ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public FROM cinema_app;
REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA public FROM cinema_logic;
REVOKE ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public FROM cinema_logic;

-- Публичное чтение каталога и справочников.
GRANT SELECT ON movies, genres, movie_genres, subscription_types
TO cinema_app;
GRANT SELECT ON v_watch_history, v_movie_statistics, mv_monthly_revenue
TO cinema_app;
GRANT SELECT ON users, subscriptions, purchases, audit_log
TO cinema_app;

-- Обычные пользовательские операции.
GRANT SELECT, INSERT ON profiles TO cinema_app;
GRANT UPDATE (display_name, user_description) ON profiles TO cinema_app;
GRANT SELECT ON history TO cinema_app;
GRANT SELECT, INSERT, DELETE ON favorites TO cinema_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON reviews TO cinema_app;

-- Регистрация не может назначить права администратора: is_admin не входит
-- в список вставляемых столбцов, а его значение по умолчанию FALSE.
GRANT INSERT (user_name, user_email, password_hash, user_birthdate)
ON users TO cinema_app;
GRANT UPDATE (user_name, user_email, password_hash, user_birthdate)
ON users TO cinema_app;

-- Административный CRUD каталога и справочников выполняется через API.
GRANT INSERT, UPDATE, DELETE
ON movies, genres, movie_genres, subscription_types
TO cinema_app;

-- Изменение истории подписок и оплат доступно только бизнес-функциям.
REVOKE INSERT, UPDATE, DELETE ON subscriptions, purchases, history
FROM cinema_app;

GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO cinema_app;

-- Внутренняя роль нужна только бизнес-функциям и триггерам.
-- Она может блокировать строку пользователя, но не менять данные аккаунта.
GRANT SELECT ON users, subscription_types, subscriptions, purchases
TO cinema_logic;
GRANT UPDATE (user_id) ON users TO cinema_logic;
GRANT INSERT, UPDATE ON subscriptions TO cinema_logic;
GRANT INSERT ON purchases, history, audit_log TO cinema_logic;
GRANT SELECT (history_id) ON history TO cinema_logic;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO cinema_logic;

-- Владелец SECURITY DEFINER имеет только необходимые права, а не права
-- суперпользователя. Для передачи владения временно нужен CREATE в схеме.
GRANT CREATE ON SCHEMA public TO cinema_logic;
ALTER MATERIALIZED VIEW public.mv_monthly_revenue OWNER TO cinema_logic;
ALTER FUNCTION public.buy_subscription(BIGINT, BIGINT, INTEGER)
    OWNER TO cinema_logic;
ALTER FUNCTION public.cancel_subscription(BIGINT, BIGINT, VARCHAR)
    OWNER TO cinema_logic;
ALTER FUNCTION public.record_watch(BIGINT, BIGINT, TIMESTAMPTZ)
    OWNER TO cinema_logic;
ALTER PROCEDURE public.update_sub_states() OWNER TO cinema_logic;
ALTER FUNCTION public.refresh_monthly_revenue() OWNER TO cinema_logic;
ALTER FUNCTION public.write_audit_record() OWNER TO cinema_logic;
REVOKE CREATE ON SCHEMA public FROM cinema_logic;

REVOKE ALL ON FUNCTION get_movie_rating(BIGINT) FROM PUBLIC;
REVOKE ALL ON FUNCTION buy_subscription(BIGINT, BIGINT, INTEGER) FROM PUBLIC;
REVOKE ALL ON FUNCTION cancel_subscription(BIGINT, BIGINT, VARCHAR) FROM PUBLIC;
REVOKE ALL ON FUNCTION record_watch(BIGINT, BIGINT, TIMESTAMPTZ) FROM PUBLIC;
REVOKE ALL ON PROCEDURE update_sub_states() FROM PUBLIC;
REVOKE ALL ON FUNCTION refresh_monthly_revenue() FROM PUBLIC;

GRANT EXECUTE ON FUNCTION get_movie_rating(BIGINT) TO cinema_app;
GRANT EXECUTE ON FUNCTION buy_subscription(BIGINT, BIGINT, INTEGER)
TO cinema_app;
GRANT EXECUTE ON FUNCTION cancel_subscription(BIGINT, BIGINT, VARCHAR)
TO cinema_app;
GRANT EXECUTE ON FUNCTION record_watch(BIGINT, BIGINT, TIMESTAMPTZ)
TO cinema_app;
GRANT EXECUTE ON PROCEDURE update_sub_states() TO cinema_app;
GRANT EXECUTE ON FUNCTION refresh_monthly_revenue() TO cinema_app;

-- Новые функции владельца БД не получают EXECUTE для PUBLIC автоматически.
ALTER DEFAULT PRIVILEGES IN SCHEMA public
REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
