import secrets
from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import services
from app.db import fetch_all, fetch_one
from app.crud import extract_db_error

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    data = services.dashboard_data()
    return render_template("index.html", **data)


@main_bp.route("/afisha")
def afisha():
    date_from = request.args.get("date", date.today().isoformat())
    sessions = fetch_all("""
        SELECT s.id, s.session_date, s.start_time, s.end_time, s.base_price, s.status,
               m.id AS movie_id, m.title, m.age_rating, m.duration_min, m.description, m.poster_url,
               h.name AS hall_name, h.capacity, f.name AS format_name, f.price_surcharge,
               COUNT(t.id) FILTER (WHERE t.status IN ('продан', 'использован')) AS sold
        FROM sessions s
        JOIN movies m ON m.id = s.movie_id
        JOIN halls h ON h.id = s.hall_id
        JOIN formats f ON f.id = s.format_id
        LEFT JOIN tickets t ON t.session_id = s.id
        WHERE s.session_date >= %s AND s.status <> 'отменён'
        GROUP BY s.id, m.id, m.title, m.age_rating, m.duration_min, m.description, m.poster_url,
                 h.name, h.capacity, f.name, f.price_surcharge
        ORDER BY s.session_date, s.start_time
        LIMIT 60
    """, (date_from,))
    return render_template("afisha.html", sessions=sessions, selected_date=date_from)


@main_bp.route("/sessions/<int:session_id>/sale", methods=["GET", "POST"])
def sale(session_id):
    session, seats = services.get_session_for_sale(session_id)
    if not session:
        flash("Сеанс не найден.", "error")
        return redirect(url_for("main.afisha"))

    clients = fetch_all("SELECT id, last_name, first_name, middle_name, phone, discount_status FROM clients ORDER BY last_name")
    employees = fetch_all("SELECT id, last_name, first_name, login FROM employees WHERE status = 'активен' ORDER BY last_name")

    if request.method == "POST":
        seat_ids = [int(x) for x in request.form.getlist("seat_ids")]
        client_raw = request.form.get("client_id", "").strip()
        emp_raw = request.form.get("employee_id", "").strip()
        order_number = request.form.get("order_number", "").strip() or f"ORD-{datetime.now():%Y%m%d-%H%M%S}-{secrets.token_hex(2).upper()}"
        try:
            order_id = services.create_paid_order(
                order_number=order_number,
                channel=request.form.get("channel", "касса"),
                client_id=int(client_raw) if client_raw else None,
                employee_id=int(emp_raw) if emp_raw else None,
                session_id=session_id,
                seat_ids=seat_ids,
                method=request.form.get("method", "карта"),
                card_mask=request.form.get("card_mask", "").strip() or None,
            )
            flash(f"Заказ {order_number} оплачен! Билеты сформированы и доступны в разделе «Билеты».", "success")
            return redirect(url_for("crud.list_view", table="tickets"))
        except Exception as exc:
            flash(extract_db_error(exc), "error")

    session_closed = session["status"] != "запланирован" or (
        datetime.combine(session["session_date"], session["start_time"]) <= datetime.now()
    )
    default_order = f"ORD-{session['session_date']:%Y%m%d}-{session_id}{secrets.token_hex(2).upper()}"
    return render_template(
        "sale.html",
        session=session,
        seats=seats,
        clients=clients,
        employees=employees,
        selected=request.form.getlist("seat_ids") if request.method == "POST" else [],
        order_number=(request.form.get("order_number", "").strip() or default_order) if request.method == "POST" else default_order,
        session_closed=session_closed,
    )


@main_bp.route("/refund", methods=["GET", "POST"])
def refund():
    ticket = None
    code = request.values.get("code", "").strip()
    if code:
        ticket = services.get_ticket_details(code)
    if request.method == "POST":
        if not ticket:
            flash("Билет с таким кодом не найден.", "error")
        else:
            try:
                services.refund_ticket(code)
                flash(f"Билет {code} успешно возвращён. Место освобождено.", "success")
                return redirect(url_for("crud.list_view", table="tickets"))
            except Exception as exc:
                flash(extract_db_error(exc), "error")
    recent_tickets = fetch_all("""
        SELECT ticket_code, status FROM tickets
        WHERE status IN ('продан', 'удержан', 'использован')
        ORDER BY id DESC LIMIT 8
    """)
    return render_template("refund.html", ticket=ticket, code=code, recent_tickets=recent_tickets)


@main_bp.route("/admit", methods=["GET", "POST"])
def admit():
    ticket = None
    code = request.values.get("code", "").strip()
    if code:
        ticket = services.get_ticket_details(code)
    if request.method == "POST":
        try:
            services.admit_ticket(code)
            flash(f"Проход по билету {code} отмечен: статус «использован».", "success")
            ticket = services.get_ticket_details(code)
        except Exception as exc:
            flash(extract_db_error(exc), "error")
    return render_template("admit.html", ticket=ticket, code=code)


@main_bp.route("/sessions/<int:session_id>/cancel", methods=["POST"])
def cancel_session(session_id):
    try:
        services.cancel_session(session_id)
        flash(f"Сеанс #{session_id} отменён, по всем проданным билетам оформлен возврат.", "success")
    except Exception as exc:
        flash(extract_db_error(exc), "error")
    return redirect(request.referrer or url_for("crud.list_view", table="sessions"))


@main_bp.route("/reports")
def reports():
    date_from = request.args.get("from", (date.today() - timedelta(days=7)).isoformat())
    date_to = request.args.get("to", date.today().isoformat())
    data = services.get_reports(date_from, date_to)
    eais = services.eais_pending()
    explain = services.explain_index_demo()
    return render_template(
        "reports.html",
        date_from=date_from,
        date_to=date_to,
        eais=eais,
        explain=explain,
        **data,
    )
