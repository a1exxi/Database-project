-- ============================================================
-- Кинотеатр: схема базы данных (PostgreSQL 14+)
-- Домены, таблицы в 3НФ, ограничения целостности, индексы
-- ============================================================

CREATE SCHEMA IF NOT EXISTS public;
SET search_path TO public;

DROP VIEW IF EXISTS v_eais_export;
DROP VIEW IF EXISTS v_session_occupancy;

DROP TABLE IF EXISTS audit_log CASCADE;
DROP TABLE IF EXISTS payments CASCADE;
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS bar_products CASCADE;
DROP TABLE IF EXISTS tickets CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS sessions CASCADE;
DROP TABLE IF EXISTS seats CASCADE;
DROP TABLE IF EXISTS seat_categories CASCADE;
DROP TABLE IF EXISTS halls CASCADE;
DROP TABLE IF EXISTS formats CASCADE;
DROP TABLE IF EXISTS movie_genres CASCADE;
DROP TABLE IF EXISTS movies CASCADE;
DROP TABLE IF EXISTS genres CASCADE;
DROP TABLE IF EXISTS clients CASCADE;
DROP TABLE IF EXISTS discount_categories CASCADE;
DROP TABLE IF EXISTS employees CASCADE;
DROP TABLE IF EXISTS positions CASCADE;

DROP DOMAIN IF EXISTS domain_money CASCADE;
DROP DOMAIN IF EXISTS domain_positive_money CASCADE;
DROP DOMAIN IF EXISTS domain_discount_percent CASCADE;
DROP DOMAIN IF EXISTS domain_price_coefficient CASCADE;
DROP DOMAIN IF EXISTS domain_age_rating CASCADE;
DROP DOMAIN IF EXISTS domain_phone_ru CASCADE;
DROP DOMAIN IF EXISTS domain_email CASCADE;

CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- ---------------- ДОМЕНЫ ----------------
CREATE DOMAIN domain_money AS NUMERIC(12, 2)
    CHECK (VALUE >= 0);

CREATE DOMAIN domain_positive_money AS NUMERIC(12, 2)
    CHECK (VALUE > 0);

CREATE DOMAIN domain_discount_percent AS NUMERIC(5, 2)
    CHECK (VALUE BETWEEN 0 AND 100);

CREATE DOMAIN domain_price_coefficient AS NUMERIC(6, 3)
    CHECK (VALUE > 0);

CREATE DOMAIN domain_age_rating AS VARCHAR(4)
    CHECK (VALUE IN ('0+', '6+', '12+', '16+', '18+'));

CREATE DOMAIN domain_phone_ru AS VARCHAR(20)
    CHECK (VALUE ~ '^\+7 ?\d{3}[ -]?\d{3}-\d{2}-\d{2}$');

CREATE DOMAIN domain_email AS VARCHAR(255)
    CHECK (VALUE ~* '^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$');

-- ---------------- СПРАВОЧНИКИ ----------------
CREATE TABLE positions (
    id      SERIAL PRIMARY KEY,
    name    VARCHAR(100) NOT NULL UNIQUE,
    salary  domain_money NOT NULL
);

CREATE TABLE discount_categories (
    id                  SERIAL PRIMARY KEY,
    name                VARCHAR(100) NOT NULL UNIQUE,
    percent             domain_discount_percent NOT NULL,
    requires_document   BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE employees (
    id              SERIAL PRIMARY KEY,
    last_name       VARCHAR(60) NOT NULL,
    first_name      VARCHAR(60) NOT NULL,
    middle_name     VARCHAR(60),
    birth_date      DATE NOT NULL,
    phone           domain_phone_ru NOT NULL,
    hired_on        DATE NOT NULL,
    position_id     INTEGER NOT NULL REFERENCES positions(id) ON DELETE RESTRICT,
    login           VARCHAR(50) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'активен'
                    CHECK (status IN ('активен', 'заблокирован', 'уволен')),
    CONSTRAINT employee_adult_at_hire CHECK (hired_on >= (birth_date + INTERVAL '16 years')::date)
);

CREATE TABLE clients (
    id                      SERIAL PRIMARY KEY,
    last_name               VARCHAR(60) NOT NULL,
    first_name              VARCHAR(60) NOT NULL,
    middle_name             VARCHAR(60),
    birth_date              DATE NOT NULL,
    phone                   domain_phone_ru NOT NULL UNIQUE,
    email                   domain_email UNIQUE,
    loyalty_card            VARCHAR(30) UNIQUE,
    password_hash           VARCHAR(255) NOT NULL,
    registered_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
    discount_category_id    INTEGER REFERENCES discount_categories(id) ON DELETE RESTRICT,
    discount_status         VARCHAR(20) NOT NULL DEFAULT 'нет'
                            CHECK (discount_status IN ('нет', 'на проверке', 'подтверждена', 'истекла')),
    document_type           VARCHAR(60),
    document_number         VARCHAR(60),
    discount_valid_until    DATE,
    CONSTRAINT client_birth_not_future CHECK (birth_date <= CURRENT_DATE),
    CONSTRAINT client_discount_validity_check CHECK (
        discount_status <> 'подтверждена' OR discount_valid_until IS NOT NULL
    )
);

CREATE TABLE genres (
    id      SERIAL PRIMARY KEY,
    name    VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE movies (
    id                  SERIAL PRIMARY KEY,
    title               VARCHAR(200) NOT NULL,
    original_title      VARCHAR(200),
    release_year        SMALLINT NOT NULL CHECK (release_year BETWEEN 1888 AND 2100),
    country             VARCHAR(100) NOT NULL,
    director            VARCHAR(150) NOT NULL,
    duration_min        SMALLINT NOT NULL CHECK (duration_min > 0),
    age_rating          domain_age_rating NOT NULL,
    description         TEXT,
    poster_url          VARCHAR(500),
    rental_certificate  VARCHAR(40) NOT NULL UNIQUE,
    rental_start        DATE NOT NULL,
    rental_end          DATE NOT NULL,
    CONSTRAINT rental_period_valid CHECK (rental_end >= rental_start)
);

CREATE TABLE movie_genres (
    movie_id    INTEGER NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    genre_id    INTEGER NOT NULL REFERENCES genres(id) ON DELETE RESTRICT,
    PRIMARY KEY (movie_id, genre_id)
);

CREATE TABLE formats (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(30) NOT NULL UNIQUE,
    price_surcharge domain_money NOT NULL DEFAULT 0
);

CREATE TABLE halls (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    capacity    INTEGER NOT NULL CHECK (capacity > 0),
    status      VARCHAR(30) NOT NULL DEFAULT 'работает'
                CHECK (status IN ('работает', 'закрыт на обслуживание'))
);

CREATE TABLE seat_categories (
    id                  SERIAL PRIMARY KEY,
    name                VARCHAR(60) NOT NULL UNIQUE,
    price_coefficient   domain_price_coefficient NOT NULL
);

CREATE TABLE seats (
    id              SERIAL PRIMARY KEY,
    hall_id         INTEGER NOT NULL REFERENCES halls(id) ON DELETE RESTRICT,
    row_number      SMALLINT NOT NULL CHECK (row_number > 0),
    seat_number     SMALLINT NOT NULL CHECK (seat_number > 0),
    category_id     INTEGER NOT NULL REFERENCES seat_categories(id) ON DELETE RESTRICT,
    CONSTRAINT seat_unique_in_hall UNIQUE (hall_id, row_number, seat_number)
);

-- ---------------- РЕПЕРТУАР ----------------
CREATE TABLE sessions (
    id              SERIAL PRIMARY KEY,
    movie_id        INTEGER NOT NULL REFERENCES movies(id) ON DELETE RESTRICT,
    hall_id         INTEGER NOT NULL REFERENCES halls(id) ON DELETE RESTRICT,
    format_id       INTEGER NOT NULL REFERENCES formats(id) ON DELETE RESTRICT,
    session_date    DATE NOT NULL,
    start_time      TIME NOT NULL,
    end_time        TIME NOT NULL,
    base_price      domain_money NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'запланирован'
                    CHECK (status IN ('запланирован', 'идёт', 'завершён', 'отменён')),
    CONSTRAINT session_time_valid CHECK (end_time > start_time)
);

-- ---------------- ПРОДАЖИ ----------------
CREATE TABLE orders (
    id              SERIAL PRIMARY KEY,
    order_number    VARCHAR(30) NOT NULL UNIQUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    channel         VARCHAR(20) NOT NULL
                    CHECK (channel IN ('касса', 'сайт', 'приложение')),
    status          VARCHAR(20) NOT NULL DEFAULT 'создан'
                    CHECK (status IN ('создан', 'оплачен', 'выполнен', 'отменён', 'возвращён')),
    total_gross     domain_money NOT NULL DEFAULT 0,
    total_discount  domain_money NOT NULL DEFAULT 0,
    total_net       domain_money NOT NULL DEFAULT 0,
    client_id       INTEGER REFERENCES clients(id) ON DELETE RESTRICT,
    employee_id     INTEGER REFERENCES employees(id) ON DELETE RESTRICT,
    hold_expires_at TIMESTAMPTZ,
    CONSTRAINT order_sums_consistent CHECK (
        total_net = total_gross - total_discount AND total_discount <= total_gross
    )
);

CREATE TABLE tickets (
    id              SERIAL PRIMARY KEY,
    ticket_code     VARCHAR(64) NOT NULL UNIQUE,
    order_id        INTEGER NOT NULL REFERENCES orders(id) ON DELETE RESTRICT,
    session_id      INTEGER NOT NULL REFERENCES sessions(id) ON DELETE RESTRICT,
    seat_id         INTEGER NOT NULL REFERENCES seats(id) ON DELETE RESTRICT,
    price_gross     domain_money NOT NULL,
    discount_amount domain_money NOT NULL DEFAULT 0,
    status          VARCHAR(20) NOT NULL DEFAULT 'удержан'
                    CHECK (status IN ('удержан', 'продан', 'использован', 'истёк', 'возвращён')),
    entered_at      TIMESTAMPTZ,
    eais_sent_at    TIMESTAMPTZ,
    CONSTRAINT ticket_discount_valid CHECK (discount_amount <= price_gross)
);

CREATE TABLE bar_products (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(150) NOT NULL UNIQUE,
    category    VARCHAR(60) NOT NULL,
    price       domain_money NOT NULL,
    stock       INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    is_active   BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE order_items (
    id          SERIAL PRIMARY KEY,
    order_id    INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id  INTEGER NOT NULL REFERENCES bar_products(id) ON DELETE RESTRICT,
    quantity    INTEGER NOT NULL CHECK (quantity >= 1),
    unit_price  domain_money NOT NULL,
    CONSTRAINT order_item_unique_product UNIQUE (order_id, product_id)
);

CREATE TABLE payments (
    id          SERIAL PRIMARY KEY,
    order_id    INTEGER NOT NULL REFERENCES orders(id) ON DELETE RESTRICT,
    paid_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    amount      domain_positive_money NOT NULL,
    method      VARCHAR(20) NOT NULL CHECK (method IN ('карта', 'наличные', 'СБП')),
    operation   VARCHAR(20) NOT NULL CHECK (operation IN ('оплата', 'возврат')),
    status      VARCHAR(20) NOT NULL DEFAULT 'успешно'
                CHECK (status IN ('успешно', 'в обработке', 'отклонён')),
    card_mask   VARCHAR(19)
                CHECK (card_mask IS NULL OR card_mask ~ '^[0-9*]{4} [0-9*]{4} [0-9*]{4} [0-9]{4}$')
);

CREATE TABLE audit_log (
    id          BIGSERIAL PRIMARY KEY,
    table_name  VARCHAR(64) NOT NULL,
    record_id   INTEGER NOT NULL,
    action      VARCHAR(20) NOT NULL CHECK (action IN ('INSERT', 'UPDATE', 'DELETE')),
    changed_by  VARCHAR(100),
    changed_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    details     TEXT
);

-- ---------------- ИНДЕКСЫ ----------------
CREATE UNIQUE INDEX uq_tickets_active_seat
    ON tickets (session_id, seat_id)
    WHERE status IN ('удержан', 'продан', 'использован');

CREATE INDEX idx_sessions_hall_date_time ON sessions (hall_id, session_date, start_time);
CREATE INDEX idx_sessions_movie_date ON sessions (movie_id, session_date);
CREATE INDEX idx_sessions_upcoming ON sessions (session_date, start_time)
    WHERE status IN ('запланирован', 'идёт');

CREATE INDEX idx_tickets_session_status ON tickets (session_id, status);
CREATE INDEX idx_tickets_eais_pending ON tickets (eais_sent_at)
    WHERE eais_sent_at IS NULL AND status IN ('продан', 'использован');

CREATE INDEX idx_orders_created_status ON orders (created_at DESC, status);
CREATE INDEX idx_orders_client ON orders (client_id);
CREATE INDEX idx_orders_employee ON orders (employee_id);
CREATE INDEX idx_payments_order ON payments (order_id);
CREATE INDEX idx_order_items_order ON order_items (order_id);
CREATE INDEX idx_order_items_product ON order_items (product_id);
CREATE INDEX idx_seats_hall ON seats (hall_id);
CREATE INDEX idx_movies_rental ON movies (rental_start, rental_end);
CREATE INDEX idx_movies_title_trgm ON movies USING gin (title gin_trgm_ops);
CREATE INDEX idx_clients_fio_trgm ON clients USING gin (last_name gin_trgm_ops);

-- ---------------- ПРЕДСТАВЛЕНИЯ ----------------
CREATE VIEW v_session_occupancy AS
SELECT
    s.id AS session_id,
    s.session_date,
    s.start_time,
    m.title AS movie_title,
    h.name AS hall_name,
    f.name AS format_name,
    h.capacity,
    COUNT(t.id) FILTER (WHERE t.status IN ('продан', 'использован')) AS sold_count,
    ROUND(
        100.0 * COUNT(t.id) FILTER (WHERE t.status IN ('продан', 'использован')) / h.capacity,
        1
    ) AS occupancy_percent,
    s.status AS session_status
FROM sessions s
JOIN movies m ON m.id = s.movie_id
JOIN halls h ON h.id = s.hall_id
JOIN formats f ON f.id = s.format_id
LEFT JOIN tickets t ON t.session_id = s.id
GROUP BY s.id, s.session_date, s.start_time, m.title, h.name, f.name, h.capacity, s.status;

CREATE VIEW v_eais_export AS
SELECT
    t.ticket_code,
    t.status AS ticket_status,
    t.eais_sent_at,
    o.order_number,
    o.channel,
    o.created_at AS sold_at,
    m.title AS movie_title,
    m.rental_certificate,
    m.age_rating,
    h.name AS hall_name,
    s.session_date,
    s.start_time,
    f.name AS format_name,
    st.row_number,
    st.seat_number,
    sc.name AS seat_category,
    t.price_gross,
    t.discount_amount,
    (t.price_gross - t.discount_amount) AS amount_paid
FROM tickets t
JOIN orders o ON o.id = t.order_id
JOIN sessions s ON s.id = t.session_id
JOIN movies m ON m.id = s.movie_id
JOIN halls h ON h.id = s.hall_id
JOIN formats f ON f.id = s.format_id
JOIN seats st ON st.id = t.seat_id
JOIN seat_categories sc ON sc.id = st.category_id
WHERE t.status IN ('продан', 'использован', 'возвращён');
