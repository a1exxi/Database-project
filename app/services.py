from datetime import date, timedelta
from app.db import get_conn, fetch_all, fetch_one


def dashboard_data():
    try:
        with get_conn() as conn:
            conn.execute("CALL sp_expire_unpaid_orders()")
    except Exception:
        pass
    today = fetch_one("""
        SELECT
            COALESCE(SUM(amount) FILTER (WHERE operation = 'оплата'), 0) AS gross,
            COALESCE(SUM(amount) FILTER (WHERE operation = 'возврат'), 0) AS refunded,
            COUNT(*) FILTER (WHERE operation = 'оплата') AS ops
        FROM payments
        WHERE status = 'успешно' AND paid_at::date = CURRENT_DATE
    """)
    tickets_today = fetch_one("""
        SELECT COUNT(*) AS cnt FROM tickets
        WHERE status IN ('продан', 'использован') AND order_id IN (
            SELECT id FROM orders WHERE created_at::date = CURRENT_DATE
        )
    """)
    tickets_active_all = fetch_one("""
        SELECT COUNT(*) AS cnt FROM tickets WHERE status IN ('продан', 'использован')
    """)
    sessions_today = fetch_one("""
        SELECT COUNT(*) AS cnt FROM sessions
        WHERE session_date = CURRENT_DATE AND status <> 'отменён'
    """)
    upcoming = fetch_all("""
        SELECT s.id, s.session_date, s.start_time, s.end_time, s.base_price, s.status,
               m.title, m.age_rating, h.name AS hall_name, f.name AS format_name,
               h.capacity,
               COUNT(t.id) FILTER (WHERE t.status IN ('продан', 'использован')) AS sold
        FROM sessions s
        JOIN movies m ON m.id = s.movie_id
        JOIN halls h ON h.id = s.hall_id
        JOIN formats f ON f.id = s.format_id
        LEFT JOIN tickets t ON t.session_id = s.id
        WHERE s.session_date >= CURRENT_DATE AND s.status = 'запланирован'
        GROUP BY s.id, m.title, m.age_rating, h.name, f.name, h.capacity
        ORDER BY s.session_date, s.start_time
        LIMIT 8
    """)
    hall_load = fetch_all("""
        SELECT * FROM v_session_occupancy
        WHERE session_date = CURRENT_DATE AND session_status <> 'отменён'
        ORDER BY start_time
    """)
    return {
        "revenue": (today["gross"] or 0) - (today["refunded"] or 0),
        "tickets_today": tickets_today["cnt"],
        "tickets_active_all": tickets_active_all["cnt"],
        "sessions_today": sessions_today["cnt"],
        "upcoming": upcoming,
        "hall_load": hall_load,
    }


def get_session_for_sale(session_id):
    session = fetch_one("""
        SELECT s.*, m.title, m.age_rating, m.duration_min,
               h.name AS hall_name, h.capacity, f.name AS format_name, f.price_surcharge
        FROM sessions s
        JOIN movies m ON m.id = s.movie_id
        JOIN halls h ON h.id = s.hall_id
        JOIN formats f ON f.id = s.format_id
        WHERE s.id = %s
    """, (session_id,))
    if not session:
        return None, []
    seats = fetch_all("""
        SELECT st.id, st.row_number, st.seat_number, sc.name AS category_name,
               sc.price_coefficient,
               ROUND((s.base_price + f.price_surcharge) * sc.price_coefficient, 2) AS price,
               t.status AS ticket_status, t.ticket_code
        FROM sessions s
        JOIN halls h ON h.id = s.hall_id
        JOIN formats f ON f.id = s.format_id
        JOIN seats st ON st.hall_id = h.id
        JOIN seat_categories sc ON sc.id = st.category_id
        LEFT JOIN tickets t ON t.session_id = s.id AND t.seat_id = st.id
            AND t.status IN ('удержан', 'продан', 'использован')
        WHERE s.id = %s
        ORDER BY st.row_number, st.seat_number
    """, (session_id,))
    return session, seats


def create_paid_order(order_number, channel, client_id, employee_id, session_id, seat_ids, method, card_mask):
    with get_conn() as conn:
        conn.execute("SET LOCAL app.user_login = 'cashier'")
        row = conn.execute(
            "CALL sp_create_paid_order(%s, %s, %s, %s, %s, %s, %s, %s, NULL)",
            (order_number, channel, client_id, employee_id, session_id, seat_ids, method, card_mask or None),
        ).fetchone()
        return row["p_order_id"]


def refund_ticket(ticket_code, force=False):
    with get_conn() as conn:
        conn.execute("SET LOCAL app.user_login = 'cashier'")
        conn.execute("CALL sp_refund_ticket(%s, %s)", (ticket_code, force))


def admit_ticket(ticket_code):
    with get_conn() as conn:
        conn.execute("SET LOCAL app.user_login = 'controller'")
        conn.execute("CALL sp_admit_ticket(%s)", (ticket_code,))


def cancel_session(session_id):
    with get_conn() as conn:
        conn.execute("SET LOCAL app.user_login = 'manager'")
        conn.execute("CALL sp_cancel_session(%s)", (session_id,))


def get_ticket_details(code):
    return fetch_one("""
        SELECT t.*, o.order_number, o.channel, o.created_at,
               m.title, m.age_rating, m.rental_certificate,
               h.name AS hall_name, s.session_date, s.start_time, s.end_time,
               f.name AS format_name, st.row_number, st.seat_number, sc.name AS category_name,
               (t.price_gross - t.discount_amount) AS amount_net
        FROM tickets t
        JOIN orders o ON o.id = t.order_id
        JOIN sessions s ON s.id = t.session_id
        JOIN movies m ON m.id = s.movie_id
        JOIN halls h ON h.id = s.hall_id
        JOIN formats f ON f.id = s.format_id
        JOIN seats st ON st.id = t.seat_id
        JOIN seat_categories sc ON sc.id = st.category_id
        WHERE t.ticket_code = %s
    """, (code,))


def get_reports(date_from, date_to):
    by_movie = fetch_all("""
        SELECT m.title, m.age_rating,
               COUNT(t.id) AS tickets_cnt,
               SUM(t.price_gross) AS gross,
               SUM(t.discount_amount) AS discount,
               SUM(t.price_gross - t.discount_amount) AS net
        FROM tickets t
        JOIN orders o ON o.id = t.order_id
        JOIN sessions s ON s.id = t.session_id
        JOIN movies m ON m.id = s.movie_id
        WHERE t.status IN ('продан', 'использован')
          AND o.created_at::date BETWEEN %s AND %s
        GROUP BY m.id, m.title, m.age_rating
        ORDER BY net DESC
    """, (date_from, date_to))

    by_channel = fetch_all("""
        SELECT o.channel, COUNT(DISTINCT o.id) AS orders_cnt,
               COALESCE(SUM(p.amount) FILTER (WHERE p.operation = 'оплата'), 0) AS paid,
               COALESCE(SUM(p.amount) FILTER (WHERE p.operation = 'возврат'), 0) AS refunded
        FROM orders o
        LEFT JOIN payments p ON p.order_id = o.id AND p.status = 'успешно'
        WHERE o.created_at::date BETWEEN %s AND %s
          AND o.status IN ('оплачен', 'выполнен', 'возвращён')
        GROUP BY o.channel
        ORDER BY o.channel
    """, (date_from, date_to))

    bar_sales = fetch_all("""
        SELECT bp.name, bp.category, SUM(oi.quantity) AS qty, SUM(oi.quantity * oi.unit_price) AS total
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        JOIN bar_products bp ON bp.id = oi.product_id
        WHERE o.status IN ('оплачен', 'выполнен')
          AND o.created_at::date BETWEEN %s AND %s
        GROUP BY bp.id, bp.name, bp.category
        ORDER BY total DESC
    """, (date_from, date_to))

    occupancy = fetch_all("""
        SELECT * FROM v_session_occupancy
        WHERE session_date BETWEEN %s AND %s AND session_status <> 'отменён'
        ORDER BY session_date, start_time
    """, (date_from, date_to))

    balance = fetch_one("""
        SELECT
            (SELECT COALESCE(SUM(t.price_gross - t.discount_amount), 0)
               FROM tickets t JOIN orders o ON o.id = t.order_id
              WHERE t.status IN ('продан', 'использован')
                AND o.created_at::date BETWEEN %(f)s AND %(t)s) AS tickets_net,
            (SELECT COALESCE(SUM(oi.quantity * oi.unit_price), 0)
               FROM order_items oi JOIN orders o ON o.id = oi.order_id
              WHERE o.status IN ('оплачен', 'выполнен')
                AND o.created_at::date BETWEEN %(f)s AND %(t)s) AS bar_net,
            (SELECT COALESCE(SUM(p.amount) FILTER (WHERE p.operation = 'оплата'), 0)
               FROM payments p JOIN orders o ON o.id = p.order_id
              WHERE p.status = 'успешно' AND o.created_at::date BETWEEN %(f)s AND %(t)s) AS paid_total,
            (SELECT COALESCE(SUM(p.amount) FILTER (WHERE p.operation = 'возврат'), 0)
               FROM payments p JOIN orders o ON o.id = p.order_id
              WHERE p.status = 'успешно' AND o.created_at::date BETWEEN %(f)s AND %(t)s) AS refunded_total
    """, {"f": date_from, "t": date_to})
    sales_net = balance["tickets_net"] + balance["bar_net"]
    payments_net = balance["paid_total"] - balance["refunded_total"]
    balance["sales_net"] = sales_net
    balance["payments_net"] = payments_net
    balance["diff"] = sales_net - payments_net

    return {
        "by_movie": by_movie,
        "by_channel": by_channel,
        "bar_sales": bar_sales,
        "occupancy": occupancy,
        "balance": balance,
    }


def explain_index_demo():
    return fetch_all("""
        EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
        SELECT t.id, t.ticket_code, t.status
        FROM tickets t
        WHERE t.session_id = (SELECT id FROM sessions ORDER BY id LIMIT 1)
          AND t.seat_id = (SELECT id FROM seats ORDER BY id LIMIT 1)
          AND t.status IN ('удержан', 'продан', 'использован')
    """)


def eais_pending():
    return fetch_all("""
        SELECT * FROM v_eais_export ORDER BY sold_at DESC LIMIT 20
    """)
