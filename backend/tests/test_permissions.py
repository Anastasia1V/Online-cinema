"""Проверяет разделение прав приложения и внутренних SQL-функций."""


def test_application_role_cannot_write_subscription_tables(db):
    row = db.execute(
        """
        SELECT
            has_table_privilege(
                'cinema_app', 'public.subscriptions', 'INSERT'
            ),
            has_table_privilege(
                'cinema_app', 'public.subscriptions', 'UPDATE'
            ),
            has_table_privilege(
                'cinema_app', 'public.purchases', 'INSERT'
            ),
            has_table_privilege(
                'cinema_app', 'public.history', 'INSERT'
            ),
            has_column_privilege(
                'cinema_app', 'public.users', 'is_admin', 'INSERT'
            )
        """
    ).fetchone()

    assert row == (False, False, False, False, False)


def test_internal_logic_role_has_only_required_write_access(db):
    row = db.execute(
        """
        SELECT
            has_table_privilege(
                'cinema_logic', 'public.subscriptions', 'INSERT'
            ),
            has_table_privilege(
                'cinema_logic', 'public.subscriptions', 'UPDATE'
            ),
            has_table_privilege(
                'cinema_logic', 'public.purchases', 'INSERT'
            ),
            has_table_privilege(
                'cinema_logic', 'public.history', 'INSERT'
            ),
            has_table_privilege(
                'cinema_logic', 'public.audit_log', 'INSERT'
            ),
            has_column_privilege(
                'cinema_logic', 'public.users', 'user_id', 'UPDATE'
            ),
            has_column_privilege(
                'cinema_logic', 'public.users', 'is_admin', 'UPDATE'
            )
        """
    ).fetchone()

    assert row == (True, True, True, True, True, True, False)


def test_logic_role_cannot_login_and_owns_business_functions(db):
    row = db.execute(
        """
        SELECT
            role.rolcanlogin,
            role.rolsuper,
            role.rolcreatedb,
            role.rolcreaterole,
            pg_get_userbyid(function.proowner)
        FROM pg_roles AS role
        CROSS JOIN pg_proc AS function
        WHERE role.rolname = 'cinema_logic'
          AND function.oid =
              'public.buy_subscription(bigint,bigint,integer)'::regprocedure
        """
    ).fetchone()

    assert row == (False, False, False, False, 'cinema_logic')
