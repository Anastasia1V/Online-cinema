BEGIN;

-- Базовая схема Online-cinema. Изменения уже созданной схемы
-- выполняются через Alembic, а не повторным выполнением этого файла.

CREATE TABLE users (
    user_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_name VARCHAR(50) NOT NULL UNIQUE,
    user_email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    user_birthdate DATE NOT NULL,
    is_admin BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_user_name_not_empty
        CHECK (length(btrim(user_name)) > 0),
    CONSTRAINT chk_user_email_not_empty
        CHECK (length(btrim(user_email)) > 0)
);

CREATE TABLE profiles (
    user_id BIGINT PRIMARY KEY
        REFERENCES users(user_id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    display_name VARCHAR(100) NOT NULL,
    user_description TEXT,
    CONSTRAINT chk_display_name_not_empty
        CHECK (length(btrim(display_name)) > 0)
);

CREATE TABLE movies (
    movie_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    movie_title VARCHAR(150) NOT NULL,
    release_year INTEGER NOT NULL
        CHECK (release_year BETWEEN 1888 AND 2100),
    movie_duration INTEGER NOT NULL CHECK (movie_duration > 0),
    age_restriction INTEGER NOT NULL
        CHECK (age_restriction IN (0, 6, 12, 16, 18)),
    movie_description TEXT,
    CONSTRAINT chk_movie_title_not_empty
        CHECK (length(btrim(movie_title)) > 0)
);

CREATE TABLE genres (
    genre_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    genre_name VARCHAR(60) NOT NULL UNIQUE,
    genre_description TEXT,
    CONSTRAINT chk_genre_name_not_empty
        CHECK (length(btrim(genre_name)) > 0)
);

CREATE TABLE movie_genres (
    movie_id BIGINT NOT NULL
        REFERENCES movies(movie_id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    genre_id BIGINT NOT NULL
        REFERENCES genres(genre_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    PRIMARY KEY (movie_id, genre_id)
);

CREATE TABLE history (
    history_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL
        REFERENCES users(user_id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    movie_id BIGINT NOT NULL
        REFERENCES movies(movie_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    watched_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE favorites (
    user_id BIGINT NOT NULL
        REFERENCES users(user_id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    movie_id BIGINT NOT NULL
        REFERENCES movies(movie_id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    added_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, movie_id)
);

CREATE TABLE reviews (
    review_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL
        REFERENCES users(user_id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    movie_id BIGINT NOT NULL
        REFERENCES movies(movie_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    review_rating INTEGER NOT NULL
        CHECK (review_rating BETWEEN 1 AND 10),
    review_title VARCHAR(120) NOT NULL,
    review_text TEXT,
    reviewed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_review_user_movie UNIQUE (user_id, movie_id),
    CONSTRAINT chk_review_title_not_empty
        CHECK (length(btrim(review_title)) > 0)
);

CREATE TABLE subscription_types (
    type_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    type_name VARCHAR(60) NOT NULL UNIQUE,
    monthly_price NUMERIC(10, 2) NOT NULL CHECK (monthly_price >= 0),
    type_description TEXT,
    CONSTRAINT chk_subscription_type_name_not_empty
        CHECK (length(btrim(type_name)) > 0)
);

CREATE TABLE subscriptions (
    subscription_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL
        REFERENCES users(user_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    type_id BIGINT NOT NULL
        REFERENCES subscription_types(type_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    sub_start DATE NOT NULL,
    sub_end DATE NOT NULL,
    sub_state VARCHAR(20) NOT NULL
        CHECK (sub_state IN ('active', 'expired', 'future', 'cancelled')),
    CONSTRAINT chk_subscription_period CHECK (sub_end > sub_start)
);

CREATE INDEX idx_subscriptions_user
    ON subscriptions (user_id);

CREATE TABLE purchases (
    purchase_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    subscription_id BIGINT NOT NULL UNIQUE
        REFERENCES subscriptions(subscription_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    payment_amount NUMERIC(10, 2) NOT NULL
        CHECK (payment_amount >= 0),
    purchased_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMIT;
