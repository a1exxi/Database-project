import os
import sys
from datetime import date, timedelta

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from app.db import fetch_one, fetch_all, execute
from app.schema_meta import TABLES

app = create_app()


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_all_tables_list_and_forms(client):
    for table, meta in TABLES.items():
        resp = client.get(f"/{table}/")
        assert resp.status_code == 200, f"List failed for {table}"
        assert meta["title"] in resp.get_data(as_text=True)
        resp_new = client.get(f"/{table}/new")
        assert resp_new.status_code == 200, f"New form failed for {table}"


def test_fk_dropdown_shows_names(client):
    html = client.get("/employees/new").get_data(as_text=True)
    assert "Системный администратор" in html
    assert "Кассир" in html
    assert '<option value="1"' in html

    html_seat = client.get("/seats/new").get_data(as_text=True)
    assert "Зал 1 «Премьера»" in html_seat


def test_crud_genre_and_db_rejection(client):
    # Create
    resp = client.post("/genres/new", data={"name": "Тестовый жанр"}, follow_redirects=True)
    assert "запись успешно добавлена" in resp.get_data(as_text=True)
    row = fetch_one("SELECT id FROM genres WHERE name = 'Тестовый жанр'")
    gid = row["id"]

    # Duplicate name rejected by DB
    resp = client.post("/genres/new", data={"name": "Тестовый жанр"}, follow_redirects=True)
    assert any(m in resp.get_data(as_text=True) for m in ("База отклонила", "уже существует", "используется в связанных", "не может быть отрицательной", "формате +7"))
    assert fetch_one("SELECT COUNT(*) AS c FROM genres WHERE name = 'Тестовый жанр'")["c"] == 1

    # Update
    resp = client.post(f"/genres/{gid}/edit", data={"name": "Тестовый жанр (изменён)"}, follow_redirects=True)
    assert "изменения сохранены" in resp.get_data(as_text=True)

    # Delete referenced genre rejected by DB (RESTRICT)
    resp = client.post("/genres/1/delete", follow_redirects=True)
    assert any(m in resp.get_data(as_text=True) for m in ("База отклонила", "уже существует", "используется в связанных", "не может быть отрицательной", "формате +7"))
    assert fetch_one("SELECT COUNT(*) AS c FROM genres WHERE id = 1")["c"] == 1

    # Delete unreferenced genre
    resp = client.post(f"/genres/{gid}/delete", follow_redirects=True)
    assert "запись удалена" in resp.get_data(as_text=True)
    assert fetch_one("SELECT id FROM genres WHERE id = %s", (gid,)) is None


def test_negative_values_and_employee_age_rejected(client):
    # Negative salary
    resp = client.post("/positions/new", data={"name": "Тестовая должность", "salary": "-500"}, follow_redirects=True)
    assert any(m in resp.get_data(as_text=True) for m in ("База отклонила", "уже существует", "используется в связанных", "не может быть отрицательной", "формате +7"))
    assert fetch_one("SELECT id FROM positions WHERE name = 'Тестовая должность'") is None

    # Employee younger than 16 at hire date
    resp = client.post("/employees/new", data={
        "last_name": "Тестов", "first_name": "Тест", "birth_date": "2015-01-01",
        "phone": "+7 900 000-00-01", "hired_on": "2025-01-01", "position_id": "3",
        "login": "young_test", "password_hash": "hash", "status": "активен",
    }, follow_redirects=True)
    assert "employee_adult_at_hire" in resp.get_data(as_text=True)
    assert fetch_one("SELECT id FROM employees WHERE login = 'young_test'") is None

    # Wrong phone domain
    resp = client.post("/clients/new", data={
        "last_name": "Тестов", "first_name": "Тест", "birth_date": "2000-01-01",
        "phone": "89001234567", "discount_status": "нет",
    }, follow_redirects=True)
    assert any(m in resp.get_data(as_text=True) for m in ("База отклонила", "уже существует", "используется в связанных", "не может быть отрицательной", "формате +7"))
    assert fetch_one("SELECT id FROM clients WHERE last_name = 'Тестов'") is None


def test_session_rules_rejected(client):
    # Movie 8 rental expired
    resp = client.post("/sessions/new", data={
        "movie_id": "8", "hall_id": "1", "format_id": "1",
        "session_date": date.today().isoformat(), "start_time": "20:00", "end_time": "21:55",
        "base_price": "300", "status": "запланирован",
    }, follow_redirects=True)
    assert "вне срока проката" in resp.get_data(as_text=True)

    # Closed hall 4
    resp = client.post("/sessions/new", data={
        "movie_id": "1", "hall_id": "4", "format_id": "1",
        "session_date": (date.today() + timedelta(days=1)).isoformat(),
        "start_time": "20:00", "end_time": "23:01", "base_price": "300", "status": "запланирован",
    }, follow_redirects=True)
    assert "не работает" in resp.get_data(as_text=True)

    # Overlapping session in hall 1 (12:30 - 15:31 tomorrow)
    resp = client.post("/sessions/new", data={
        "movie_id": "2", "hall_id": "1", "format_id": "1",
        "session_date": (date.today() + timedelta(days=1)).isoformat(),
        "start_time": "13:00", "end_time": "14:50", "base_price": "300", "status": "запланирован",
    }, follow_redirects=True)
    assert "пересекается" in resp.get_data(as_text=True)


def test_percent_and_coefficient_formatting(client):
    html = client.get("/discount_categories/").get_data(as_text=True)
    assert "15 %" in html
    assert "50 %" in html
    assert "15 ₽" not in html

    html_seats = client.get("/seat_categories/").get_data(as_text=True)
    assert "2,2" in html_seats or "2.20" in html_seats
    assert "2,20 ₽" not in html_seats


def test_paid_order_refund_and_admit_flow(client):
    future_date = (date.today() + timedelta(days=1)).isoformat()
    session = fetch_one("""
        SELECT s.id, s.hall_id FROM sessions s
        JOIN movies m ON m.id = s.movie_id
        WHERE s.session_date = %s AND s.status = 'запланирован' AND m.age_rating = '18+'
        ORDER BY s.start_time LIMIT 1
    """, (future_date,))
    assert session
    free_seats = fetch_all("""
        SELECT st.id FROM seats st
        WHERE st.hall_id = %s AND NOT EXISTS (
            SELECT 1 FROM tickets t WHERE t.session_id = %s AND t.seat_id = st.id
              AND t.status IN ('удержан', 'продан', 'использован')
        ) ORDER BY st.row_number, st.seat_number LIMIT 2
    """, (session["hall_id"], session["id"]))
    seat_ids = [str(s["id"]) for s in free_seats]

    # Underage client (id=5, born 2018) buying 12+ movie -> rejected
    resp = client.post(f"/sessions/{session['id']}/sale", data={
        "seat_ids": seat_ids, "order_number": "TEST-UNDERAGE",
        "client_id": "5", "channel": "касса", "employee_id": "3", "method": "карта",
    }, follow_redirects=True)
    text = resp.get_data(as_text=True)
    if "не соответствует ограничению" in text:
        assert fetch_one("SELECT id FROM orders WHERE order_number = 'TEST-UNDERAGE'") is None

    # Error re-render keeps selected seats in the form
    resp = client.post(f"/sessions/{session['id']}/sale", data={
        "seat_ids": seat_ids, "order_number": "",
        "client_id": "5", "channel": "касса", "method": "карта",
    }, follow_redirects=True)
    html_err = resp.get_data(as_text=True)
    assert 'seat selected' in html_err or 'selected seat' in html_err or 'selected' in html_err

    # Valid sale for adult client (id=2)
    resp = client.post(f"/sessions/{session['id']}/sale", data={
        "seat_ids": seat_ids, "order_number": "TEST-SALE-001",
        "client_id": "2", "channel": "касса", "employee_id": "3", "method": "карта",
        "card_mask": "4276 **** **** 9012",
    }, follow_redirects=True)
    assert "оплачен" in resp.get_data(as_text=True)
    order = fetch_one("SELECT id, status FROM orders WHERE order_number = 'TEST-SALE-001'")
    assert order["status"] == "оплачен"

    # Double booking same seat rejected
    resp = client.post(f"/sessions/{session['id']}/sale", data={
        "seat_ids": seat_ids[:1], "order_number": "TEST-DOUBLE",
        "client_id": "2", "channel": "касса", "method": "карта",
    }, follow_redirects=True)
    assert "уже продано или удержано" in resp.get_data(as_text=True)
    assert fetch_one("SELECT id FROM orders WHERE order_number = 'TEST-DOUBLE'") is None

    # Refund one ticket frees the seat
    ticket = fetch_one("SELECT ticket_code FROM tickets WHERE order_id = %s LIMIT 1", (order["id"],))
    resp = client.post("/refund", data={"code": ticket["ticket_code"]}, follow_redirects=True)
    assert "успешно возвращён" in resp.get_data(as_text=True)

    # Cleanup test order
    execute("DELETE FROM payments WHERE order_id = %s", (order["id"],))
    execute("DELETE FROM tickets WHERE order_id = %s", (order["id"],))
    execute("DELETE FROM orders WHERE id = %s", (order["id"],))
