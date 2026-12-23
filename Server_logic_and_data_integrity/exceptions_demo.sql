-- Обработка типовых бизнес-ошибок и просмотр результата аудита.

-- Дубликат логина перехватывается как unique_violation.
DO $$
BEGIN
    BEGIN
        INSERT INTO users (
            user_name, user_email, password_hash, user_birthdate
        )
        SELECT
            user_name,
            'duplicate@example.test',
            'demo-hash',
            DATE '1990-01-01'
        FROM users
        ORDER BY user_id
        LIMIT 1;
    EXCEPTION WHEN unique_violation THEN
        RAISE NOTICE 'Пользователь с таким логином уже существует';
    END;
END;
$$;

-- Несуществующий тариф вызывает контролируемую ошибку функции.
DO $$
DECLARE
    v_user_id BIGINT;
BEGIN
    SELECT user_id INTO v_user_id
    FROM users
    ORDER BY user_id
    LIMIT 1;

    BEGIN
        PERFORM buy_subscription(v_user_id, -1, 1);
    EXCEPTION WHEN foreign_key_violation THEN
        RAISE NOTICE 'Тип подписки не найден';
    END;
END;
$$;

CALL update_sub_states();

SELECT table_name, operation_type, changed_at, old_data, new_data
FROM audit_log
ORDER BY audit_id DESC
LIMIT 10;
