"""Генерация ER-диаграммы и диаграммы таблиц БД в PNG через Chrome + Playwright."""
import os
from playwright.sync_api import sync_playwright

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "screenshots")

ER_ENTITIES = [
    # id, title, subtitle, x, y, w, fields, color
    ("positions", "Должность", "positions", 20, 30, 200, ["id PK", "name", "salary"], "#244a73"),
    ("employees", "Сотрудник", "employees", 280, 20, 220, ["id PK", "ФИО, дата рождения", "login, status", "position_id FK"], "#244a73"),
    ("discounts", "Категория скидки", "discount_categories", 20, 270, 200, ["id PK", "name, percent", "requires_document"], "#244a73"),
    ("clients", "Клиент", "clients", 280, 270, 220, ["id PK", "ФИО, birth_date", "phone, loyalty_card", "discount_category_id FK"], "#244a73"),
    ("movies", "Фильм", "movies", 560, 20, 220, ["id PK", "title, release_year", "age_rating, duration_min", "rental_certificate"], "#244a73"),
    ("genres", "Жанр", "genres", 860, 30, 170, ["id PK", "name"], "#244a73"),
    ("movie_genres", "Фильм_Жанр", "movie_genres", 560, 210, 220, ["movie_id PK FK", "genre_id PK FK"], "#2f6f5e"),
    ("formats", "Формат показа", "formats", 860, 200, 180, ["id PK", "name (2D/3D/IMAX)", "price_surcharge"], "#244a73"),
    ("halls", "Кинозал", "halls", 1120, 20, 200, ["id PK", "name, capacity", "status"], "#244a73"),
    ("seat_cat", "Категория места", "seat_categories", 1120, 210, 200, ["id PK", "name", "price_coefficient"], "#244a73"),
    ("seats", "Место", "seats", 1120, 400, 200, ["id PK", "row_number, seat_number", "hall_id FK, category_id FK"], "#244a73"),
    ("sessions", "Сеанс", "sessions", 820, 400, 230, ["id PK", "session_date, start_time", "end_time, base_price, status", "movie_id, hall_id, format_id FK"], "#244a73"),
    ("orders", "Заказ", "orders", 280, 540, 230, ["id PK", "order_number, created_at", "channel, status, суммы", "client_id, employee_id FK"], "#244a73"),
    ("tickets", "Билет", "tickets", 590, 590, 230, ["id PK", "ticket_code (QR)", "price_gross, discount_amount", "order_id, session_id, seat_id FK"], "#8a5a13"),
    ("products", "Товар бара", "bar_products", 20, 770, 200, ["id PK", "name, category, price", "stock, is_active"], "#244a73"),
    ("items", "Строка заказа", "order_items", 280, 770, 220, ["id PK", "quantity, unit_price", "order_id, product_id FK"], "#2f6f5e"),
    ("payments", "Платёж", "payments", 590, 820, 220, ["id PK", "paid_at, amount", "method, operation, status", "order_id FK"], "#244a73"),
]

ER_LINKS = [
    ("positions", "employees", "1", "N", "занимает"),
    ("discounts", "clients", "1", "N", "присвоена"),
    ("employees", "orders", "1", "N", "оформляет"),
    ("clients", "orders", "1", "N", "делает"),
    ("movies", "movie_genres", "1", "N", "входит"),
    ("genres", "movie_genres", "1", "N", "относится"),
    ("movies", "sessions", "1", "N", "показывается"),
    ("formats", "sessions", "1", "N", "определяет"),
    ("halls", "sessions", "1", "N", "проводит"),
    ("halls", "seats", "1", "N", "содержит"),
    ("seat_cat", "seats", "1", "N", "категория"),
    ("orders", "tickets", "1", "N", "включает"),
    ("sessions", "tickets", "1", "N", "продаётся на"),
    ("seats", "tickets", "1", "N", "закрепляет"),
    ("orders", "items", "1", "N", "содержит"),
    ("products", "items", "1", "N", "входит в"),
    ("orders", "payments", "1", "N", "оплачивается"),
]


def build_html(title, subtitle, entities, links, width, height):
    centers = {e[0]: (e[3] + e[5] / 2, e[4] + 55) for e in entities}
    paths = []
    for src, dst, c1, c2, label in links:
        x1, y1 = centers[src]
        x2, y2 = centers[dst]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        c1x, c1y = x1 + (x2 - x1) * 0.16, y1 + (y2 - y1) * 0.16
        c2x, c2y = x1 + (x2 - x1) * 0.84, y1 + (y2 - y1) * 0.84
        paths.append(f'''
        <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#2f6f6a" stroke-width="1.8"/>
        <circle cx="{x1}" cy="{y1}" r="3.5" fill="#2f6f6a"/>
        <circle cx="{x2}" cy="{y2}" r="3.5" fill="#2f6f6a"/>
        <circle cx="{c1x}" cy="{c1y}" r="9" fill="#f7f8fa" stroke="#2f6f6a" stroke-width="0.8"/>
        <text x="{c1x}" y="{c1y+4.5}" font-size="12" font-weight="700" fill="#244a73" text-anchor="middle">{c1}</text>
        <circle cx="{c2x}" cy="{c2y}" r="9" fill="#f7f8fa" stroke="#2f6f6a" stroke-width="0.8"/>
        <text x="{c2x}" y="{c2y+4.5}" font-size="12" font-weight="700" fill="#244a73" text-anchor="middle">{c2}</text>
        <text x="{mx}" y="{my-6}" font-size="11.5" fill="#3d4c63" text-anchor="middle" style="paint-order:stroke;stroke:#f7f8fa;stroke-width:4px">{label}</text>
        ''')

    boxes = []
    for eid, name, table, x, y, w, fields, color in entities:
        rows_h = len(fields) * 19 + 12
        field_html = "".join(
            f'<div style="font-size:12px;color:#1f2937;padding:1px 10px;font-family:Consolas,monospace">{f}</div>'
            for f in fields
        )
        boxes.append(f'''
        <div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;background:#fff;border:1.6px solid #244a73;border-radius:8px;overflow:hidden;box-shadow:0 2px 6px rgba(0,0,0,0.06)">
            <div style="background:{color};color:#fff;padding:6px 10px;text-align:center">
                <div style="font-weight:700;font-size:13.5px">{name}</div>
                <div style="font-size:10.5px;opacity:0.85">{table}</div>
            </div>
            <div style="padding:5px 0">{field_html}</div>
        </div>''')

    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">
    <style>body{{margin:0;background:#f7f8fa;font-family:'Segoe UI',Arial,sans-serif}}</style></head>
    <body style="width:{width}px;height:{height+60}px;padding:10px">
        <div style="font-size:20px;font-weight:700;color:#16233a">{title}</div>
        <div style="font-size:13px;color:#5b6577;margin-bottom:8px">{subtitle}</div>
        <div style="position:relative;width:{width}px;height:{height}px">
            <svg width="{width}" height="{height}" style="position:absolute;top:0;left:0">{''.join(paths)}</svg>
            {''.join(boxes)}
        </div>
    </body></html>'''


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    er_html = build_html(
        "ER-диаграмма предметной области «Кинотеатр»",
        "Сущности и связи с кардинальностью (1:N). Ассоциативные сущности выделены зелёным, Билет — охристым.",
        ER_ENTITIES, ER_LINKS, 1340, 980,
    )
    db_entities = [
        (e[0], e[2], "", e[3], e[4], e[5], e[6], "#244a73") for e in ER_ENTITIES
    ]
    db_entities.append(("audit", "audit_log", "", 860, 770, 230, ["id PK", "table_name, record_id", "action, changed_by, details"], "#4b5563"))
    db_html = build_html(
        "Диаграмма таблиц базы данных cinema (PostgreSQL)",
        "18 таблиц в третьей нормальной форме. Внешние ключи: ON DELETE RESTRICT (кроме составных связей movie_genres и order_items).",
        db_entities, ER_LINKS, 1340, 980,
    )

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1360, "height": 1050}, device_scale_factor=2)
        for name, html in [("diagram_er.png", er_html), ("diagram_db.png", db_html)]:
            path = os.path.join(OUT_DIR, "_tmp_" + name + ".html")
            with open(path, "w", encoding="utf-8") as f:
                f.write(html)
            page.goto("file:///" + path.replace("\\", "/"))
            page.screenshot(path=os.path.join(OUT_DIR, name), full_page=True)
            os.remove(path)
        browser.close()
    print("Diagrams saved to", OUT_DIR)


if __name__ == "__main__":
    main()
