-- Цена индекса при записи: выполнить до и после create_indexes.sql
BEGIN;
EXPLAIN (ANALYZE, BUFFERS)
INSERT INTO history (user_id, movie_id, watched_at)
SELECT h.user_id, h.movie_id, h.watched_at
FROM history h
LIMIT 10000;
ROLLBACK;
