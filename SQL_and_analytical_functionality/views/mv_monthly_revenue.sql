CREATE MATERIALIZED VIEW IF NOT EXISTS mv_monthly_revenue AS
SELECT
    DATE_TRUNC('month', p.purchased_at)::DATE AS sale_month,
    st.type_id,
    st.type_name,
    COUNT(*) AS purchases_count,
    SUM(p.payment_amount) AS revenue
FROM purchases p
JOIN subscriptions s ON s.subscription_id = p.subscription_id
JOIN subscription_types st ON st.type_id = s.type_id
GROUP BY
    DATE_TRUNC('month', p.purchased_at)::DATE,
    st.type_id,
    st.type_name;

CREATE UNIQUE INDEX IF NOT EXISTS mv_monthly_revenue_uq
ON mv_monthly_revenue (sale_month, type_id);

-- Обычный REFRESH выполняется внутри транзакции и доступен API.
CREATE OR REPLACE FUNCTION refresh_monthly_revenue()
RETURNS VOID
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, public, pg_temp
AS $$
BEGIN
    REFRESH MATERIALIZED VIEW public.mv_monthly_revenue;
END;
$$;

REVOKE ALL ON FUNCTION refresh_monthly_revenue() FROM PUBLIC;
