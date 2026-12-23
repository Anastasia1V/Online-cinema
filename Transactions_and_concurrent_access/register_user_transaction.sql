-- Удаляем только тестовые строки предыдущего запуска сценария.
DELETE FROM users WHERE user_name LIKE 'tx_demo_%';

-- Успешная атомарная регистрация: INSERT пользователя и профиля.
-- Запрос выполняется одной транзакцией и возвращает id нового пользователя.
BEGIN;

WITH new_user AS (
    INSERT INTO users (
        user_name,
        user_email,
        password_hash,
        user_birthdate
    )
    VALUES (
        'tx_demo_success',
        'tx_demo_success@example.test',
        'демо-хеш-не-для-входа',
        DATE '1995-01-01'
    )
    RETURNING user_id
)
INSERT INTO profiles (user_id, display_name, user_description)
SELECT user_id, 'Транзакционный пользователь', 'Демо атомарной регистрации'
FROM new_user;

COMMIT;

-- Пример полного отката при ошибке создания профиля.
-- Вложенный блок EXCEPTION создаёт под-транзакцию: обе вставки откатываются.
DO $$
DECLARE
    v_user_id BIGINT;
BEGIN
    BEGIN
        INSERT INTO users (
            user_name,
            user_email,
            password_hash,
            user_birthdate
        )
        VALUES (
            'tx_demo_rollback',
            'tx_demo_rollback@example.test',
            'демо-хеш-не-для-входа',
            DATE '1995-01-01'
        )
        RETURNING user_id INTO v_user_id;

        INSERT INTO profiles (user_id, display_name)
        VALUES (v_user_id, '');
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'Ошибка профиля: пользователь также откачен';
    END;
END;
$$;

SELECT COUNT(*) AS rollback_user_count
FROM users
WHERE user_name = 'tx_demo_rollback';
