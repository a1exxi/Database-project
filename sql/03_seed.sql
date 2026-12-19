-- ============================================================
-- Кинотеатр: учебные данные
-- Даты сеансов задаются относительно CURRENT_DATE
-- ============================================================

SET search_path TO public;

INSERT INTO positions (name, salary) VALUES
    ('Системный администратор', 120000.00),
    ('Менеджер по репертуару', 85000.00),
    ('Кассир', 55000.00),
    ('Контролёр', 48000.00),
    ('Бухгалтер', 75000.00);

INSERT INTO employees (last_name, first_name, middle_name, birth_date, phone, hired_on, position_id, login, password_hash, status) VALUES
    ('Соколов', 'Артём', 'Игоревич', '1994-03-12', '+7 912 111-22-33', '2019-02-01', 1, 'admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', 'активен'),
    ('Петрова', 'Мария', 'Дмитриевна', '1996-07-24', '+7 912 222-33-44', '2021-06-15', 2, 'manager', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', 'активен'),
    ('Иванов', 'Алексей', 'Сергеевич', '1998-11-05', '+7 912 333-44-55', '2022-09-01', 3, 'cashier', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', 'активен'),
    ('Смирнов', 'Дмитрий', 'Олегович', '2000-01-19', '+7 912 444-55-66', '2023-03-10', 4, 'controller', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', 'активен'),
    ('Кузнецова', 'Анна', 'Викторовна', '1990-05-30', '+7 912 555-66-77', '2020-10-12', 5, 'accountant', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', 'активен'),
    ('Морозов', 'Олег', 'Петрович', '1997-08-14', '+7 912 666-77-88', '2022-05-01', 3, 'morozov', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', 'уволен');

INSERT INTO discount_categories (name, percent, requires_document) VALUES
    ('Без скидки', 0.00, FALSE),
    ('День рождения', 10.00, FALSE),
    ('Студент', 15.00, TRUE),
    ('Пенсионер', 20.00, TRUE),
    ('Ветеран боевых действий', 50.00, TRUE);

INSERT INTO clients (last_name, first_name, middle_name, birth_date, phone, email, loyalty_card, password_hash, discount_category_id, discount_status, document_type, document_number, discount_valid_until) VALUES
    ('Алексеев', 'Илья', 'Александрович', '2007-02-19', '+7 922 100-10-10', 'alekseev@example.com', 'CL-100001', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', 3, 'подтверждена', 'Студенческий билет', 'СТ-2024-0451', CURRENT_DATE + 180),
    ('Костылев', 'Георгий', 'Дмитриевич', '2007-11-05', '+7 922 200-20-20', 'kostylev@example.com', 'CL-100002', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', NULL, 'нет', NULL, NULL, NULL),
    ('Волкова', 'Екатерина', 'Павловна', '1958-12-01', '+7 922 300-30-30', 'volkova@example.com', 'CL-100003', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', 4, 'подтверждена', 'Пенсионное удостоверение', 'ПЕН-884211', CURRENT_DATE + 365),
    ('Лебедев', 'Максим', 'Олегович', '2011-06-15', '+7 922 400-40-40', 'lebedev@example.com', 'CL-100004', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', 2, 'подтверждена', NULL, NULL, CURRENT_DATE + 5),
    ('Зайцева', 'Алина', 'Романовна', '2018-02-20', '+7 922 500-50-50', 'zaitseva@example.com', 'CL-100005', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', NULL, 'нет', NULL, NULL, NULL),
    ('Темирханов', 'Руслан', 'Маратович', '1995-10-10', '+7 922 600-60-60', 'temirkhanov@example.com', 'CL-100006', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', 3, 'на проверке', 'Студенческий билет', 'СТ-2025-9910', CURRENT_DATE + 120),
    ('Орлова', 'София', 'Игоревна', '2001-03-27', '+7 922 700-70-70', 'orlova@example.com', 'CL-100007', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', 3, 'истекла', 'Студенческий билет', 'СТ-2022-1102', CURRENT_DATE - 30),
    ('Смирнова', 'Ольга', 'Николаевна', '1985-09-09', '+7 922 800-80-80', 'smirnova@example.com', 'CL-100008', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i', NULL, 'нет', NULL, NULL, NULL);

INSERT INTO genres (name) VALUES
    ('Фантастика'), ('Боевик'), ('Комедия'), ('Драма'),
    ('Триллер'), ('Мультфильм'), ('Приключения'), ('Детектив');

INSERT INTO movies (title, original_title, release_year, country, director, duration_min, age_rating, description, poster_url, rental_certificate, rental_start, rental_end) VALUES
    ('Дюна: Часть вторая', 'Dune: Part Two', 2024, 'США, Канада', 'Дени Вильнёв', 166, '12+', 'Пол Атрейдес объединяется с Чани и фрименами, чтобы отомстить за уничтожение своей семьи.', 'https://images.unsplash.com/photo-1534447677768-be436bb09401?w=600&q=80', 'РФ-24-019281', CURRENT_DATE - 30, CURRENT_DATE + 45),
    ('Чебурашка 2', NULL, 2026, 'Россия', 'Дмитрий Дьяченко', 95, '0+', 'Продолжение истории о Чебурашке, крокодиле Гене и их друзьях.', 'https://images.unsplash.com/photo-1595152772835-219674b2a8a6?w=600&q=80', 'РФ-26-000142', CURRENT_DATE - 10, CURRENT_DATE + 60),
    ('Кунг-фу Панда 4', 'Kung Fu Panda 4', 2024, 'США, Китай', 'Майк Митчелл', 94, '6+', 'По приглашению Совета мудрецов По готовится занять место Духовного лидера Долины мира.', 'https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?w=600&q=80', 'РФ-24-011450', CURRENT_DATE - 15, CURRENT_DATE + 30),
    ('Оппенгеймер', 'Oppenheimer', 2023, 'США, Великобритания', 'Кристофер Нолан', 180, '16+', 'История создания атомной бомбы и жизни физика Роберта Оппенгеймера.', 'https://images.unsplash.com/photo-1462331940025-496dfbfc7564?w=600&q=80', 'РФ-23-018760', CURRENT_DATE - 20, CURRENT_DATE + 20),
    ('Аватар: Путь воды', 'Avatar: The Way of Water', 2022, 'США', 'Джеймс Кэмерон', 192, '12+', 'Джейк Салли и Нейтири основали семью, но им снова грозит опасность.', 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80', 'РФ-22-017311', CURRENT_DATE - 40, CURRENT_DATE + 15),
    ('Гражданин X', 'Citizen X', 2025, 'Россия', 'Егор Баранов', 118, '18+', 'Новый детективный триллер о загадочных преступлениях в спальном районе.', 'https://images.unsplash.com/photo-1509347528160-9a9e33742cdb?w=600&q=80', 'РФ-25-020114', CURRENT_DATE - 5, CURRENT_DATE + 25),
    ('Шерлок Холмс: Тень мориарти', 'Sherlock Holmes: Moriarty''s Shadow', 2025, 'Великобритания', 'Гай Ричи', 128, '12+', 'Холмс и Ватсон сталкиваются с самым опасным противником.', 'https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=600&q=80', 'РФ-25-020901', CURRENT_DATE - 3, CURRENT_DATE + 50),
    ('Космический рейнджер', 'Space Ranger', 2021, 'США', 'Алекс Гарленд', 110, '16+', 'Экспедиция на окраину галактики выходит из-под контроля.', 'https://images.unsplash.com/photo-1446776811953-b23d57bd21aa?w=600&q=80', 'РФ-21-009911', CURRENT_DATE - 120, CURRENT_DATE - 5);

INSERT INTO movie_genres (movie_id, genre_id) VALUES
    (1, 1), (1, 2), (1, 7),
    (2, 6), (2, 3), (2, 7),
    (3, 6), (3, 3), (3, 2),
    (4, 4), (4, 8),
    (5, 1), (5, 7),
    (6, 5), (6, 8), (6, 4),
    (7, 8), (7, 3), (7, 2),
    (8, 1), (8, 2);

INSERT INTO formats (name, price_surcharge) VALUES
    ('2D', 0.00),
    ('3D', 150.00),
    ('IMAX', 300.00);

INSERT INTO halls (name, capacity, status) VALUES
    ('Зал 1 «Премьера»', 60, 'работает'),
    ('Зал 2 «Комфорт»', 40, 'работает'),
    ('Зал 3 «VIP»', 24, 'работает'),
    ('Зал 4 «Ретро»', 50, 'закрыт на обслуживание');

INSERT INTO seat_categories (name, price_coefficient) VALUES
    ('стандарт', 1.000),
    ('комфорт', 1.300),
    ('диван', 1.600),
    ('VIP', 2.200);

INSERT INTO seats (hall_id, row_number, seat_number, category_id)
SELECT 1, r, s, CASE WHEN r <= 4 THEN 1 ELSE 2 END
FROM generate_series(1, 6) r CROSS JOIN generate_series(1, 10) s;

INSERT INTO seats (hall_id, row_number, seat_number, category_id)
SELECT 2, r, s, CASE WHEN r <= 3 THEN 2 ELSE 3 END
FROM generate_series(1, 5) r CROSS JOIN generate_series(1, 8) s;

INSERT INTO seats (hall_id, row_number, seat_number, category_id)
SELECT 3, r, s, 4
FROM generate_series(1, 4) r CROSS JOIN generate_series(1, 6) s;

INSERT INTO seats (hall_id, row_number, seat_number, category_id)
SELECT 4, r, s, 1
FROM generate_series(1, 5) r CROSS JOIN generate_series(1, 10) s;

INSERT INTO bar_products (name, category, price, stock, is_active) VALUES
    ('Попкорн сырный (большой)', 'Снеки', 350.00, 80, TRUE),
    ('Попкорн карамельный (большой)', 'Снеки', 320.00, 65, TRUE),
    ('Кола 0,5 л', 'Напитки', 180.00, 120, TRUE),
    ('Сок томатный 1 л', 'Напитки', 210.00, 40, TRUE),
    ('Начос с сырным соусом', 'Снеки', 290.00, 35, TRUE),
    ('Мороженое пломбир', 'Десерты', 150.00, 50, TRUE),
    ('Вода газированная 0,5 л', 'Напитки', 120.00, 100, TRUE),
    ('Капучино 300 мл', 'Напитки', 220.00, 30, FALSE);

-- Сеансы за вчера, сегодня (относительно текущего времени) и ближайшие дни
DO $$
DECLARE
    v_t1 TIME;
    v_t2 TIME;
BEGIN
    v_t1 := (date_trunc('hour', now() + INTERVAL '75 minutes'))::time;
    v_t1 := v_t1 + make_interval(mins => (5 - EXTRACT(MINUTE FROM v_t1)::int % 5) % 5);
    v_t1 := LEAST(v_t1, TIME '20:30');

    INSERT INTO sessions (movie_id, hall_id, format_id, session_date, start_time, end_time, base_price, status) VALUES
        (1, 1, 3, CURRENT_DATE - 1, '12:00', '15:01', 500.00, 'завершён'),
        (3, 2, 2, CURRENT_DATE - 1, '16:00', '17:49', 350.00, 'завершён');

    IF now()::time > TIME '13:30' THEN
        INSERT INTO sessions (movie_id, hall_id, format_id, session_date, start_time, end_time, base_price, status) VALUES
            (1, 1, 3, CURRENT_DATE, '10:00', '13:01', 500.00, 'завершён');
    END IF;

    IF now()::time <= TIME '19:30' THEN
        INSERT INTO sessions (movie_id, hall_id, format_id, session_date, start_time, end_time, base_price, status) VALUES
            (1, 1, 3, CURRENT_DATE, v_t1, (v_t1 + INTERVAL '181 minutes')::time, 500.00, 'запланирован'),
            (2, 2, 1, CURRENT_DATE, v_t1, (v_t1 + INTERVAL '110 minutes')::time, 300.00, 'запланирован'),
            (6, 3, 1, CURRENT_DATE, v_t1, (v_t1 + INTERVAL '133 minutes')::time, 600.00, 'запланирован');

        v_t2 := (v_t1 + INTERVAL '2 hours 45 minutes')::time;
        IF v_t2 <= TIME '21:30' AND v_t2 > v_t1 THEN
            INSERT INTO sessions (movie_id, hall_id, format_id, session_date, start_time, end_time, base_price, status) VALUES
                (7, 3, 1, CURRENT_DATE, v_t2, (v_t2 + INTERVAL '143 minutes')::time, 550.00, 'запланирован');
        END IF;
    END IF;

    INSERT INTO sessions (movie_id, hall_id, format_id, session_date, start_time, end_time, base_price, status) VALUES
        (2, 2, 1, CURRENT_DATE + 1, '10:30', '12:20', 300.00, 'запланирован'),
        (1, 1, 2, CURRENT_DATE + 1, '12:30', '15:31', 400.00, 'запланирован'),
        (5, 1, 3, CURRENT_DATE + 1, '15:45', '19:12', 450.00, 'запланирован'),
        (7, 3, 1, CURRENT_DATE + 1, '18:00', '20:23', 550.00, 'запланирован'),
        (6, 3, 1, CURRENT_DATE + 1, '20:45', '22:58', 600.00, 'запланирован'),
        (4, 1, 1, CURRENT_DATE + 2, '14:00', '17:15', 450.00, 'запланирован');
END $$;

-- Продажа через хранимую процедуру (Транзакция Т1)
DO $$
DECLARE
    v_s1 INTEGER;
    v_s2 INTEGER;
    v_s3 INTEGER;
    v_order INTEGER;
    v_seats INTEGER[];
    v_code VARCHAR(64);
BEGIN
    SELECT id INTO v_s1 FROM sessions WHERE session_date = CURRENT_DATE AND status = 'запланирован' ORDER BY start_time LIMIT 1;
    IF v_s1 IS NULL THEN
        SELECT id INTO v_s1 FROM sessions WHERE session_date = CURRENT_DATE + 1 AND movie_id = 1 ORDER BY start_time LIMIT 1;
    END IF;
    SELECT id INTO v_s2 FROM sessions WHERE session_date = CURRENT_DATE + 1 AND start_time = '12:30';
    SELECT id INTO v_s3 FROM sessions WHERE session_date = CURRENT_DATE - 1 AND start_time = '12:00';

    SELECT array_agg(id) INTO v_seats FROM seats
     WHERE hall_id = 1 AND ((row_number = 3 AND seat_number IN (5, 6)));
    CALL sp_create_paid_order('ORD-' || to_char(CURRENT_DATE, 'YYYYMMDD') || '-001', 'касса', 1, 3, v_s1,
        v_seats, 'карта', '4276 1234 5678 9012', v_order);

    SELECT array_agg(id) INTO v_seats FROM seats
     WHERE hall_id = 1 AND row_number = 5 AND seat_number IN (1, 2, 3);
    CALL sp_create_paid_order('ORD-' || to_char(CURRENT_DATE, 'YYYYMMDD') || '-002', 'сайт', 2, NULL, v_s2,
        v_seats, 'СБП', NULL, v_order);

    INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
        (v_order, 1, 1, 350.00),
        (v_order, 3, 2, 180.00);
    PERFORM fn_recalc_order_totals(v_order);
    INSERT INTO payments (order_id, paid_at, amount, method, operation, status)
    SELECT v_order, now(), SUM(quantity * unit_price), 'СБП', 'оплата', 'успешно'
      FROM order_items WHERE order_id = v_order;

    SELECT array_agg(id) INTO v_seats FROM seats
     WHERE hall_id = 1 AND row_number = 1 AND seat_number IN (1, 2);
    INSERT INTO orders (order_number, created_at, channel, status, total_gross, total_discount, total_net, client_id, employee_id)
    VALUES ('ORD-' || to_char(CURRENT_DATE - 1, 'YYYYMMDD') || '-001', (CURRENT_DATE - 1) + TIME '11:40', 'касса', 'выполнен', 1300.00, 0.00, 1300.00, 3, 3)
    RETURNING id INTO v_order;
    INSERT INTO tickets (ticket_code, order_id, session_id, seat_id, price_gross, discount_amount, status, entered_at)
    SELECT 'BK-20261218-' || unnest(v_seats), v_order, v_s3, unnest(v_seats), 650.00, 0.00, 'использован', (CURRENT_DATE - 1) + TIME '11:52';
    INSERT INTO payments (order_id, paid_at, amount, method, operation, status)
    VALUES (v_order, (CURRENT_DATE - 1) + TIME '11:40', 1300.00, 'наличные', 'оплата', 'успешно');

    SELECT array_agg(id) INTO v_seats FROM seats
     WHERE hall_id = 1 AND row_number = 2 AND seat_number = 4;
    CALL sp_create_paid_order('ORD-' || to_char(CURRENT_DATE, 'YYYYMMDD') || '-003', 'касса', 4, 3, v_s2,
        v_seats, 'карта', '5559 8765 4321 0001', v_order);

    SELECT ticket_code INTO v_code FROM tickets WHERE order_id = v_order LIMIT 1;
    CALL sp_refund_ticket(v_code, FALSE);
END $$;

-- Заказ в ожидании оплаты (удержание мест на 15 минут)
INSERT INTO orders (order_number, channel, status, total_gross, total_discount, total_net, client_id, hold_expires_at)
SELECT 'ORD-' || to_char(CURRENT_DATE, 'YYYYMMDD') || '-HOLD', 'приложение', 'создан', 0, 0, 0, 2, now() + INTERVAL '15 minutes';

INSERT INTO tickets (ticket_code, order_id, session_id, seat_id, price_gross, discount_amount, status)
SELECT 'BK-HOLD-001', o.id, s.id,
       (SELECT id FROM seats WHERE hall_id = 1 AND row_number = 6 AND seat_number = 10),
       800.00, 0.00, 'удержан'
FROM orders o, sessions s
WHERE o.order_number = 'ORD-' || to_char(CURRENT_DATE, 'YYYYMMDD') || '-HOLD'
  AND s.session_date = CURRENT_DATE + 1 AND s.start_time = '15:45';

UPDATE tickets SET ticket_code = 'BK-HOLD-' || id WHERE ticket_code = 'BK-HOLD-001';
