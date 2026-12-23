-- Триггер 1. Контролирует даты и пересечение периодов подписок.
-- FOR UPDATE сериализует изменения подписок одного пользователя.
CREATE OR REPLACE FUNCTION check_subscription()
RETURNS TRIGGER
LANGUAGE plpgsql
SET search_path = pg_catalog, public, pg_temp
AS $$
BEGIN
    PERFORM 1
    FROM users
    WHERE user_id = NEW.user_id
    FOR UPDATE;

    IF NEW.sub_state = 'active' THEN
        IF NEW.sub_start > CURRENT_DATE OR NEW.sub_end <= CURRENT_DATE THEN
            RAISE EXCEPTION 'Даты не соответствуют активной подписке'
                USING ERRCODE = '23514';
        END IF;
    ELSIF NEW.sub_state = 'future' THEN
        IF NEW.sub_start <= CURRENT_DATE THEN
            RAISE EXCEPTION 'Будущая подписка должна начинаться позже сегодня'
                USING ERRCODE = '23514';
        END IF;
    ELSIF NEW.sub_state = 'expired' THEN
        IF NEW.sub_end > CURRENT_DATE THEN
            RAISE EXCEPTION 'Завершённая подписка должна иметь дату окончания в прошлом'
                USING ERRCODE = '23514';
        END IF;
    END IF;

    IF NEW.sub_state <> 'cancelled' AND EXISTS (
        SELECT 1
        FROM subscriptions s
        WHERE s.user_id = NEW.user_id
          AND s.subscription_id <> COALESCE(NEW.subscription_id, -1)
          AND s.sub_state <> 'cancelled'
          AND s.sub_start < NEW.sub_end
          AND s.sub_end > NEW.sub_start
    ) THEN
        RAISE EXCEPTION 'Периоды подписок пользователя пересекаются'
            USING ERRCODE = '23514';
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS tr_check_subscription ON subscriptions;
CREATE TRIGGER tr_check_subscription
BEFORE INSERT OR UPDATE OF user_id, sub_start, sub_end, sub_state
ON subscriptions
FOR EACH ROW
EXECUTE FUNCTION check_subscription();

-- Триггер 2. Запрещает только некорректное время просмотра.
-- Возрастной рейтинг не блокирует запись истории просмотров.
CREATE OR REPLACE FUNCTION check_history_time()
RETURNS TRIGGER
LANGUAGE plpgsql
SET search_path = pg_catalog, public, pg_temp
AS $$
BEGIN
    IF NEW.watched_at > NOW() THEN
        RAISE EXCEPTION 'Время просмотра не может быть в будущем'
            USING ERRCODE = '23514';
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS tr_check_history_time ON history;
CREATE TRIGGER tr_check_history_time
BEFORE INSERT OR UPDATE OF watched_at
ON history
FOR EACH ROW
EXECUTE FUNCTION check_history_time();

-- Триггер 3. Сохраняет сумму оплаты на момент покупки.
CREATE OR REPLACE FUNCTION fill_purchase_amount()
RETURNS TRIGGER
LANGUAGE plpgsql
SET search_path = pg_catalog, public, pg_temp
AS $$
DECLARE
    v_price NUMERIC(10, 2);
BEGIN
    IF NEW.payment_amount IS NOT NULL THEN
        RETURN NEW;
    END IF;

    SELECT st.monthly_price
    INTO v_price
    FROM subscriptions s
    JOIN subscription_types st ON st.type_id = s.type_id
    WHERE s.subscription_id = NEW.subscription_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Для покупки не найдена подписка'
            USING ERRCODE = '23503';
    END IF;

    NEW.payment_amount := v_price;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS tr_fill_purchase_amount ON purchases;
CREATE TRIGGER tr_fill_purchase_amount
BEFORE INSERT ON purchases
FOR EACH ROW
EXECUTE FUNCTION fill_purchase_amount();

-- Журнал хранит тип операции, время и старые/новые значения.
CREATE TABLE IF NOT EXISTS audit_log (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    table_name VARCHAR(80) NOT NULL,
    operation_type VARCHAR(10) NOT NULL
        CHECK (operation_type IN ('INSERT', 'UPDATE', 'DELETE')),
    changed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    old_data JSONB,
    new_data JSONB
);

-- SECURITY DEFINER ограничен записью в audit_log.
-- Фиксированный search_path защищает от подмены объектов.
CREATE OR REPLACE FUNCTION write_audit_record()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, public, pg_temp
AS $$
DECLARE
    v_old JSONB;
    v_new JSONB;
BEGIN
    IF TG_OP <> 'INSERT' THEN
        v_old := TO_JSONB(OLD);
    END IF;

    IF TG_OP <> 'DELETE' THEN
        v_new := TO_JSONB(NEW);
    END IF;

    IF TG_TABLE_NAME = 'users' THEN
        v_old := v_old - 'password_hash';
        v_new := v_new - 'password_hash';
    END IF;

    INSERT INTO public.audit_log (
        table_name,
        operation_type,
        old_data,
        new_data
    )
    VALUES (TG_TABLE_NAME, TG_OP, v_old, v_new);

    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;
    RETURN NEW;
END;
$$;

REVOKE ALL ON FUNCTION write_audit_record() FROM PUBLIC;

DROP TRIGGER IF EXISTS tr_audit_users ON users;
CREATE TRIGGER tr_audit_users
AFTER INSERT OR UPDATE OR DELETE ON users
FOR EACH ROW EXECUTE FUNCTION write_audit_record();

DROP TRIGGER IF EXISTS tr_audit_movies ON movies;
CREATE TRIGGER tr_audit_movies
AFTER INSERT OR UPDATE OR DELETE ON movies
FOR EACH ROW EXECUTE FUNCTION write_audit_record();

DROP TRIGGER IF EXISTS tr_audit_subscriptions ON subscriptions;
CREATE TRIGGER tr_audit_subscriptions
AFTER INSERT OR UPDATE OR DELETE ON subscriptions
FOR EACH ROW EXECUTE FUNCTION write_audit_record();

DROP TRIGGER IF EXISTS tr_audit_reviews ON reviews;
CREATE TRIGGER tr_audit_reviews
AFTER INSERT OR UPDATE OR DELETE ON reviews
FOR EACH ROW EXECUTE FUNCTION write_audit_record();
