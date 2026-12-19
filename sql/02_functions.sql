-- ============================================================
-- Кинотеатр: хранимые функции, триггеры и процедуры
-- ============================================================

SET search_path TO public;

-- 1. Проверка правил сеанса: срок проката, зал «работает», отсутствие пересечений
CREATE OR REPLACE FUNCTION fn_check_session_rules()
RETURNS TRIGGER AS $$
DECLARE
    v_rental_start DATE;
    v_rental_end   DATE;
    v_duration     INTEGER;
    v_hall_status  VARCHAR(30);
BEGIN
    SELECT rental_start, rental_end, duration_min
      INTO v_rental_start, v_rental_end, v_duration
      FROM movies
     WHERE id = NEW.movie_id;

    IF v_rental_start IS NULL THEN
        RAISE EXCEPTION 'Фильм с id=% не найден', NEW.movie_id USING ERRCODE = '23503';
    END IF;

    IF NEW.session_date < v_rental_start OR NEW.session_date > v_rental_end THEN
        RAISE EXCEPTION 'Дата сеанса % вне срока проката фильма (% — %)',
            NEW.session_date, v_rental_start, v_rental_end USING ERRCODE = '23514';
    END IF;

    SELECT status INTO v_hall_status FROM halls WHERE id = NEW.hall_id;
    IF v_hall_status <> 'работает' THEN
        RAISE EXCEPTION 'Нельзя назначить сеанс: зал «%» не работает', v_hall_status
            USING ERRCODE = '23514';
    END IF;

    IF NEW.end_time <> (NEW.start_time + make_interval(mins => v_duration + 15))::time
       AND NEW.end_time <> (NEW.start_time + make_interval(mins => v_duration + 15))::time + INTERVAL '1 day' THEN
        RAISE EXCEPTION 'Время окончания должно равняться началу + длительность фильма (% мин) + перерыв 15 мин',
            v_duration USING ERRCODE = '23514';
    END IF;

    IF EXISTS (
        SELECT 1 FROM sessions s
         WHERE s.hall_id = NEW.hall_id
           AND s.session_date = NEW.session_date
           AND s.status <> 'отменён'
           AND s.id <> COALESCE(NEW.id, -1)
           AND s.start_time < NEW.end_time
           AND s.end_time > NEW.start_time
    ) THEN
        RAISE EXCEPTION 'Сеанс пересекается с другим сеансом в этом зале (учитывайте перерыв 15 минут)'
            USING ERRCODE = '23514';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_sessions_rules
BEFORE INSERT OR UPDATE ON sessions
FOR EACH ROW EXECUTE FUNCTION fn_check_session_rules();

-- 2. Место билета обязано принадлежать залу сеанса
CREATE OR REPLACE FUNCTION fn_check_ticket_hall()
RETURNS TRIGGER AS $$
DECLARE
    v_session_hall INTEGER;
    v_seat_hall    INTEGER;
BEGIN
    SELECT hall_id INTO v_session_hall FROM sessions WHERE id = NEW.session_id;
    SELECT hall_id INTO v_seat_hall FROM seats WHERE id = NEW.seat_id;

    IF v_session_hall IS DISTINCT FROM v_seat_hall THEN
        RAISE EXCEPTION 'Место (id=%) принадлежит другому залу, а не залу сеанса', NEW.seat_id
            USING ERRCODE = '23514';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_tickets_hall_check
BEFORE INSERT OR UPDATE OF session_id, seat_id ON tickets
FOR EACH ROW EXECUTE FUNCTION fn_check_ticket_hall();

-- 2.1. Проверка подтверждения льготы: если категория требует документ, он обязан быть указан
CREATE OR REPLACE FUNCTION fn_check_client_discount()
RETURNS TRIGGER AS $$
DECLARE
    v_requires BOOLEAN;
BEGIN
    IF NEW.discount_status = 'подтверждена' AND NEW.discount_category_id IS NOT NULL THEN
        SELECT requires_document INTO v_requires FROM discount_categories WHERE id = NEW.discount_category_id;
        IF v_requires AND (NEW.document_type IS NULL OR NEW.document_number IS NULL) THEN
            RAISE EXCEPTION 'Для подтверждения категории «%» необходимо указать документ-основание',
                (SELECT name FROM discount_categories WHERE id = NEW.discount_category_id)
                USING ERRCODE = '23514';
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_clients_discount_doc
BEFORE INSERT OR UPDATE ON clients
FOR EACH ROW EXECUTE FUNCTION fn_check_client_discount();

-- 3. Пересчёт итогов заказа на уровне БД
CREATE OR REPLACE FUNCTION fn_recalc_order_totals(p_order_id INTEGER)
RETURNS VOID AS $$
DECLARE
    v_gross NUMERIC(12,2);
    v_disc  NUMERIC(12,2);
    v_items NUMERIC(12,2);
BEGIN
    SELECT COALESCE(SUM(price_gross), 0), COALESCE(SUM(discount_amount), 0)
      INTO v_gross, v_disc
      FROM tickets
     WHERE order_id = p_order_id
       AND status IN ('удержан', 'продан', 'использован');

    SELECT COALESCE(SUM(quantity * unit_price), 0)
      INTO v_items
      FROM order_items
     WHERE order_id = p_order_id;

    UPDATE orders
       SET total_gross = v_gross + v_items,
           total_discount = v_disc,
           total_net = v_gross + v_items - v_disc
     WHERE id = p_order_id;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION fn_tickets_totals_trigger()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        PERFORM fn_recalc_order_totals(OLD.order_id);
        RETURN OLD;
    END IF;
    PERFORM fn_recalc_order_totals(NEW.order_id);
    IF TG_OP = 'UPDATE' AND OLD.order_id IS DISTINCT FROM NEW.order_id THEN
        PERFORM fn_recalc_order_totals(OLD.order_id);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_tickets_totals
AFTER INSERT OR UPDATE OR DELETE ON tickets
FOR EACH ROW EXECUTE FUNCTION fn_tickets_totals_trigger();

CREATE OR REPLACE FUNCTION fn_order_items_totals_trigger()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        PERFORM fn_recalc_order_totals(OLD.order_id);
        RETURN OLD;
    END IF;
    PERFORM fn_recalc_order_totals(NEW.order_id);
    IF TG_OP = 'UPDATE' AND OLD.order_id IS DISTINCT FROM NEW.order_id THEN
        PERFORM fn_recalc_order_totals(OLD.order_id);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_order_items_totals
AFTER INSERT OR UPDATE OR DELETE ON order_items
FOR EACH ROW EXECUTE FUNCTION fn_order_items_totals_trigger();

-- 4. Журнал аудита изменений цен, расписания, заказов и платежей
CREATE OR REPLACE FUNCTION fn_audit_log()
RETURNS TRIGGER AS $$
DECLARE
    v_rec_id INTEGER;
BEGIN
    IF TG_OP = 'DELETE' THEN
        v_rec_id := OLD.id;
    ELSE
        v_rec_id := NEW.id;
    END IF;

    INSERT INTO audit_log (table_name, record_id, action, changed_by, details)
    VALUES (
        TG_TABLE_NAME,
        v_rec_id,
        TG_OP,
        current_setting('app.user_login', TRUE),
        CASE
            WHEN TG_OP = 'DELETE' THEN row_to_json(OLD)::text
            WHEN TG_OP = 'UPDATE' THEN jsonb_build_object('old', to_jsonb(OLD), 'new', to_jsonb(NEW))::text
            ELSE row_to_json(NEW)::text
        END
    );

    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_orders AFTER INSERT OR UPDATE OR DELETE ON orders
FOR EACH ROW EXECUTE FUNCTION fn_audit_log();
CREATE TRIGGER trg_audit_sessions AFTER INSERT OR UPDATE OR DELETE ON sessions
FOR EACH ROW EXECUTE FUNCTION fn_audit_log();
CREATE TRIGGER trg_audit_payments AFTER INSERT OR UPDATE OR DELETE ON payments
FOR EACH ROW EXECUTE FUNCTION fn_audit_log();
CREATE TRIGGER trg_audit_movies AFTER INSERT OR UPDATE OR DELETE ON movies
FOR EACH ROW EXECUTE FUNCTION fn_audit_log();

-- 5. Процедура продажи билетов с предоплатой (Транзакция Т1)
CREATE OR REPLACE PROCEDURE sp_create_paid_order(
    p_order_number   VARCHAR,
    p_channel        VARCHAR,
    p_client_id      INTEGER,
    p_employee_id    INTEGER,
    p_session_id     INTEGER,
    p_seat_ids       INTEGER[],
    p_payment_method VARCHAR,
    p_card_mask      VARCHAR,
    OUT p_order_id   INTEGER
)
AS $$
DECLARE
    v_session       sessions%ROWTYPE;
    v_movie         movies%ROWTYPE;
    v_format        formats%ROWTYPE;
    v_client        clients%ROWTYPE;
    v_disc_category discount_categories%ROWTYPE;
    v_age           INTEGER;
    v_seat_id       INTEGER;
    v_seat          seats%ROWTYPE;
    v_seat_cat      seat_categories%ROWTYPE;
    v_price         NUMERIC(12,2);
    v_disc          NUMERIC(12,2);
    v_discount_pct  NUMERIC(5,2) := 0;
    v_has_discount  BOOLEAN := FALSE;
    v_total_gross   NUMERIC(12,2) := 0;
    v_total_disc    NUMERIC(12,2) := 0;
    v_group_disc    NUMERIC(12,2) := 0;
    v_pay_amount    NUMERIC(12,2) := 0;
    v_ticket_id     INTEGER;
BEGIN
    IF p_seat_ids IS NULL OR array_length(p_seat_ids, 1) IS NULL THEN
        RAISE EXCEPTION 'Не выбрано ни одного места' USING ERRCODE = '23514';
    END IF;

    SELECT * INTO v_session FROM sessions WHERE id = p_session_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Сеанс с id=% не найден', p_session_id USING ERRCODE = '23503';
    END IF;
    IF v_session.status <> 'запланирован' THEN
        RAISE EXCEPTION 'Продажа возможна только для сеанса в статусе «запланирован»'
            USING ERRCODE = '23514';
    END IF;
    IF (v_session.session_date + v_session.start_time) <= now() THEN
        RAISE EXCEPTION 'Продажа билетов прекращена: сеанс уже начался' USING ERRCODE = '23514';
    END IF;

    SELECT * INTO v_movie FROM movies WHERE id = v_session.movie_id;
    SELECT * INTO v_format FROM formats WHERE id = v_session.format_id;

    IF p_client_id IS NOT NULL THEN
        SELECT * INTO v_client FROM clients WHERE id = p_client_id;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'Клиент с id=% не найден', p_client_id USING ERRCODE = '23503';
        END IF;

        v_age := date_part('year', age(CURRENT_DATE, v_client.birth_date))::int;
        IF v_age < substring(v_movie.age_rating from '\d+')::int THEN
            RAISE EXCEPTION 'Возраст клиента (% лет) не соответствует ограничению фильма %',
                v_age, v_movie.age_rating USING ERRCODE = '23514';
        END IF;

        IF v_client.discount_status = 'подтверждена'
           AND v_client.discount_category_id IS NOT NULL
           AND v_client.discount_valid_until >= CURRENT_DATE THEN
            SELECT * INTO v_disc_category FROM discount_categories WHERE id = v_client.discount_category_id;
            v_discount_pct := v_disc_category.percent;
            v_has_discount := TRUE;
        END IF;
    END IF;

    INSERT INTO orders (
        order_number, created_at, channel, status,
        total_gross, total_discount, total_net,
        client_id, employee_id, hold_expires_at
    ) VALUES (
        p_order_number, now(), p_channel, 'создан',
        0, 0, 0, p_client_id, p_employee_id, now() + INTERVAL '15 minutes'
    ) RETURNING id INTO p_order_id;

    FOREACH v_seat_id IN ARRAY p_seat_ids LOOP
        SELECT * INTO v_seat FROM seats WHERE id = v_seat_id FOR UPDATE;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'Место с id=% не найдено', v_seat_id USING ERRCODE = '23503';
        END IF;
        IF v_seat.hall_id <> v_session.hall_id THEN
            RAISE EXCEPTION 'Место ряд % место % не принадлежит залу сеанса',
                v_seat.row_number, v_seat.seat_number USING ERRCODE = '23514';
        END IF;

        SELECT * INTO v_seat_cat FROM seat_categories WHERE id = v_seat.category_id;
        v_price := round((v_session.base_price + v_format.price_surcharge) * v_seat_cat.price_coefficient, 2);
        v_disc := round(v_price * v_discount_pct / 100.0, 2);

        INSERT INTO tickets (
            ticket_code, order_id, session_id, seat_id,
            price_gross, discount_amount, status
        ) VALUES (
            'TMP-' || gen_random_uuid()::text,
            p_order_id, p_session_id, v_seat_id,
            v_price, v_disc, 'удержан'
        ) RETURNING id INTO v_ticket_id;

        UPDATE tickets
           SET ticket_code = 'BK-' || p_order_number || '-' || v_ticket_id || '-' || upper(substr(md5(random()::text), 1, 8))
         WHERE id = v_ticket_id;

        v_total_gross := v_total_gross + v_price;
        v_total_disc := v_total_disc + v_disc;
    END LOOP;

    UPDATE tickets
       SET discount_amount = CASE
           WHEN array_length(p_seat_ids, 1) >= 10 THEN discount_amount + round((price_gross - discount_amount) * 0.05, 2)
           ELSE discount_amount
       END,
           status = 'продан'
     WHERE order_id = p_order_id;

    PERFORM fn_recalc_order_totals(p_order_id);

    SELECT total_net INTO v_pay_amount FROM orders WHERE id = p_order_id;

    INSERT INTO payments (order_id, paid_at, amount, method, operation, status, card_mask)
    VALUES (p_order_id, now(), v_pay_amount, p_payment_method, 'оплата', 'успешно', p_card_mask);

    UPDATE orders
       SET status = 'оплачен', hold_expires_at = NULL
     WHERE id = p_order_id;
END;
$$ LANGUAGE plpgsql;

-- 6. Процедура возврата билета (Транзакция Т3)
CREATE OR REPLACE PROCEDURE sp_refund_ticket(
    p_ticket_code VARCHAR,
    p_force       BOOLEAN DEFAULT FALSE
)
AS $$
DECLARE
    v_ticket  tickets%ROWTYPE;
    v_session sessions%ROWTYPE;
    v_net     NUMERIC(12,2);
    v_left    INTEGER;
BEGIN
    SELECT * INTO v_ticket FROM tickets WHERE ticket_code = p_ticket_code FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Билет с кодом % не найден', p_ticket_code USING ERRCODE = 'P0002';
    END IF;
    IF v_ticket.status NOT IN ('продан', 'удержан') THEN
        RAISE EXCEPTION 'Возврат невозможен: билет в статусе «%»', v_ticket.status USING ERRCODE = '23514';
    END IF;

    SELECT * INTO v_session FROM sessions WHERE id = v_ticket.session_id FOR UPDATE;
    IF NOT p_force AND (v_session.session_date + v_session.start_time) - INTERVAL '1 hour' < now() THEN
        RAISE EXCEPTION 'Возврат возможен не позднее чем за 1 час до начала сеанса' USING ERRCODE = '23514';
    END IF;

    v_net := v_ticket.price_gross - v_ticket.discount_amount;

    UPDATE tickets SET status = 'возвращён' WHERE id = v_ticket.id;

    INSERT INTO payments (order_id, paid_at, amount, method, operation, status)
    VALUES (v_ticket.order_id, now(), v_net, 'карта', 'возврат', 'успешно');

    PERFORM fn_recalc_order_totals(v_ticket.order_id);

    SELECT COUNT(*) INTO v_left FROM tickets
     WHERE order_id = v_ticket.order_id AND status IN ('удержан', 'продан', 'использован');

    IF v_left = 0 THEN
        UPDATE orders SET status = 'возвращён' WHERE id = v_ticket.order_id;
    END IF;
END;
$$ LANGUAGE plpgsql;

-- 7. Процедура отмены сеанса с автоматическим возвратом всех билетов (Транзакция Т4)
CREATE OR REPLACE PROCEDURE sp_cancel_session(p_session_id INTEGER)
AS $$
DECLARE
    v_status VARCHAR(20);
    v_ticket RECORD;
BEGIN
    SELECT status INTO v_status FROM sessions WHERE id = p_session_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Сеанс с id=% не найден', p_session_id USING ERRCODE = '23503';
    END IF;
    IF v_status <> 'запланирован' THEN
        RAISE EXCEPTION 'Отменить можно только запланированный сеанс (текущий статус: %)', v_status
            USING ERRCODE = '23514';
    END IF;

    UPDATE sessions SET status = 'отменён' WHERE id = p_session_id;

    FOR v_ticket IN
        SELECT ticket_code FROM tickets
         WHERE session_id = p_session_id AND status IN ('продан', 'удержан')
    LOOP
        CALL sp_refund_ticket(v_ticket.ticket_code, TRUE);
    END LOOP;
END;
$$ LANGUAGE plpgsql;

-- 8. Процедура отметки прохода контролёра (Транзакция Т5)
CREATE OR REPLACE PROCEDURE sp_admit_ticket(p_ticket_code VARCHAR)
AS $$
DECLARE
    v_ticket  tickets%ROWTYPE;
    v_session sessions%ROWTYPE;
BEGIN
    SELECT * INTO v_ticket FROM tickets WHERE ticket_code = p_ticket_code FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Билет с кодом % не найден', p_ticket_code USING ERRCODE = 'P0002';
    END IF;
    IF v_ticket.status = 'использован' THEN
        RAISE EXCEPTION 'Повторный проход: билет уже использован в %', v_ticket.entered_at USING ERRCODE = '23514';
    END IF;
    IF v_ticket.status <> 'продан' THEN
        RAISE EXCEPTION 'Проход запрещён: билет в статусе «%»', v_ticket.status USING ERRCODE = '23514';
    END IF;

    SELECT * INTO v_session FROM sessions WHERE id = v_ticket.session_id;
    IF v_session.session_date <> CURRENT_DATE THEN
        RAISE EXCEPTION 'Билет действителен только на дату сеанса %', v_session.session_date USING ERRCODE = '23514';
    END IF;

    UPDATE tickets SET status = 'использован', entered_at = now() WHERE id = v_ticket.id;
END;
$$ LANGUAGE plpgsql;

-- 9. Отмена просроченных неоплаченных заказов (Транзакция Т2)
CREATE OR REPLACE PROCEDURE sp_expire_unpaid_orders()
AS $$
DECLARE
    v_order RECORD;
BEGIN
    FOR v_order IN
        SELECT id FROM orders
         WHERE status = 'создан' AND hold_expires_at < now()
         FOR UPDATE SKIP LOCKED
    LOOP
        UPDATE tickets SET status = 'возвращён' WHERE order_id = v_order.id AND status = 'удержан';
        UPDATE orders SET status = 'отменён' WHERE id = v_order.id;
    END LOOP;
END;
$$ LANGUAGE plpgsql;
