SELECT user_name, movie_title, watched_at
FROM v_watch_history
WHERE user_id = 1
ORDER BY watched_at;

SELECT movie_title, views_count, reviews_count, avg_rating
FROM v_movie_statistics
WHERE reviews_count >= 2
ORDER BY avg_rating DESC, movie_id
LIMIT 10;

SELECT refresh_monthly_revenue();

SELECT sale_month, type_name, purchases_count, revenue
FROM mv_monthly_revenue
ORDER BY sale_month, type_id;

-- Конкурентное обновление выполняется отдельной командой, не внутри
-- транзакционного блока. У materialized view есть уникальный индекс.
REFRESH MATERIALIZED VIEW CONCURRENTLY mv_monthly_revenue;
