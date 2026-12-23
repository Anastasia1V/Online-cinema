CREATE OR REPLACE VIEW v_watch_history AS
SELECT
    h.history_id,
    u.user_id,
    u.user_name,
    m.movie_id,
    m.movie_title,
    m.movie_duration,
    h.watched_at
FROM history h
JOIN users u ON u.user_id = h.user_id
JOIN movies m ON m.movie_id = h.movie_id;
