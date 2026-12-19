def f(name, label, kind="text", required=True, options=None, fk=None, default=None, list_col=True, placeholder=None, unit=None):
    return {
        "name": name,
        "label": label,
        "kind": kind,
        "required": required,
        "options": options,
        "fk": fk,
        "default": default,
        "list_col": list_col,
        "placeholder": placeholder,
        "unit": unit,
    }


TABLES = {
    "positions": {
        "title": "Должности",
        "singular": "Должность",
        "group": "Персонал",
        "pk": ("id",),
        "label": "t.name || ' (оклад ' || t.salary::text || ' ₽)'",
        "search_cols": ["name"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("name", "Наименование", "text"),
            f("salary", "Оклад, ₽", "decimal", unit="money"),
        ],
    },
    "employees": {
        "title": "Сотрудники",
        "singular": "Сотрудник",
        "group": "Персонал",
        "pk": ("id",),
        "label": "t.last_name || ' ' || t.first_name || ' ' || COALESCE(t.middle_name, '') || ' (' || t.login || ')'",
        "search_cols": ["last_name", "first_name", "login", "phone"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("last_name", "Фамилия", "text"),
            f("first_name", "Имя", "text"),
            f("middle_name", "Отчество", "text", required=False),
            f("birth_date", "Дата рождения", "date"),
            f("phone", "Телефон", "text", placeholder="+7 912 345-67-89"),
            f("hired_on", "Дата приёма", "date"),
            f("position_id", "Должность", "fk", fk="positions"),
            f("login", "Логин", "text"),
            f("password_hash", "Хэш пароля", "text", default="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i", list_col=False),
            f("status", "Статус", "select", options=["активен", "заблокирован", "уволен"], default="активен"),
        ],
    },
    "discount_categories": {
        "title": "Категории скидок",
        "singular": "Категория скидки",
        "group": "Клиенты и льготы",
        "pk": ("id",),
        "label": "t.name || ' (' || t.percent::text || '%)'",
        "search_cols": ["name"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("name", "Наименование", "text"),
            f("percent", "Процент скидки, %", "decimal", unit="percent"),
            f("requires_document", "Нужен документ", "bool", required=False, default=False),
        ],
    },
    "clients": {
        "title": "Клиенты",
        "singular": "Клиент",
        "group": "Клиенты и льготы",
        "pk": ("id",),
        "label": "t.last_name || ' ' || t.first_name || ' ' || COALESCE(t.middle_name, '') || ' (' || t.phone || ')'",
        "search_cols": ["last_name", "first_name", "phone", "email", "loyalty_card"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("last_name", "Фамилия", "text"),
            f("first_name", "Имя", "text"),
            f("middle_name", "Отчество", "text", required=False),
            f("birth_date", "Дата рождения", "date"),
            f("phone", "Телефон", "text", placeholder="+7 922 100-10-10"),
            f("email", "E-mail", "text", required=False),
            f("loyalty_card", "Карта постоянного зрителя", "text", required=False),
            f("password_hash", "Хэш пароля", "text", required=False, default="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQyCMtdnsUgknpC.NbY7f.9i", list_col=False),
            f("discount_category_id", "Категория скидки", "fk", fk="discount_categories", required=False),
            f("discount_status", "Статус скидки", "select", options=["нет", "на проверке", "подтверждена", "истекла"], default="нет"),
            f("document_type", "Документ-основание (тип)", "text", required=False),
            f("document_number", "Номер документа", "text", required=False),
            f("discount_valid_until", "Скидка действует до", "date", required=False),
            f("registered_at", "Дата регистрации", "datetime", required=False, default="now()", list_col=False),
        ],
    },
    "genres": {
        "title": "Жанры",
        "singular": "Жанр",
        "group": "Репертуар",
        "pk": ("id",),
        "label": "t.name",
        "search_cols": ["name"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("name", "Наименование", "text"),
        ],
    },
    "movies": {
        "title": "Фильмы",
        "singular": "Фильм",
        "group": "Репертуар",
        "pk": ("id",),
        "label": "t.title || ' (' || t.release_year::text || ', ' || t.age_rating || ')'",
        "search_cols": ["title", "original_title", "director", "rental_certificate"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("title", "Название", "text"),
            f("original_title", "Оригинальное название", "text", required=False),
            f("release_year", "Год выпуска", "int", unit="year"),
            f("country", "Страна", "text"),
            f("director", "Режиссёр", "text"),
            f("duration_min", "Длительность, мин", "int"),
            f("age_rating", "Возрастное ограничение", "select", options=["0+", "6+", "12+", "16+", "18+"]),
            f("rental_certificate", "№ прокатного удостоверения", "text"),
            f("rental_start", "Начало проката", "date"),
            f("rental_end", "Окончание проката", "date"),
            f("poster_url", "Ссылка на постер", "text", required=False, list_col=False),
            f("description", "Описание", "textarea", required=False, list_col=False),
        ],
    },
    "movie_genres": {
        "title": "Фильм — Жанр",
        "singular": "Связь фильма и жанра",
        "group": "Репертуар",
        "pk": ("movie_id", "genre_id"),
        "label": "(SELECT title FROM movies WHERE id = t.movie_id) || ' → ' || (SELECT name FROM genres WHERE id = t.genre_id)",
        "search_cols": [],
        "fields": [
            f("movie_id", "Фильм", "fk", fk="movies"),
            f("genre_id", "Жанр", "fk", fk="genres"),
        ],
    },
    "formats": {
        "title": "Форматы показа",
        "singular": "Формат показа",
        "group": "Репертуар",
        "pk": ("id",),
        "label": "t.name || ' (+' || t.price_surcharge::text || ' ₽)'",
        "search_cols": ["name"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("name", "Наименование", "text"),
            f("price_surcharge", "Надбавка к цене, ₽", "decimal", default="0", unit="money"),
        ],
    },
    "halls": {
        "title": "Кинозалы",
        "singular": "Кинозал",
        "group": "Репертуар",
        "pk": ("id",),
        "label": "t.name || ' (' || t.capacity::text || ' мест, ' || t.status || ')'",
        "search_cols": ["name", "status"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("name", "Название зала", "text"),
            f("capacity", "Вместимость", "int"),
            f("status", "Статус", "select", options=["работает", "закрыт на обслуживание"], default="работает"),
        ],
    },
    "seat_categories": {
        "title": "Категории мест",
        "singular": "Категория места",
        "group": "Репертуар",
        "pk": ("id",),
        "label": "t.name || ' (коэф. ' || t.price_coefficient::text || ')'",
        "search_cols": ["name"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("name", "Наименование", "text"),
            f("price_coefficient", "Ценовой коэффициент", "decimal", unit="coeff"),
        ],
    },
    "seats": {
        "title": "Места",
        "singular": "Место",
        "group": "Репертуар",
        "pk": ("id",),
        "label": "(SELECT name FROM halls WHERE id = t.hall_id) || ', ряд ' || t.row_number::text || ', место ' || t.seat_number::text",
        "search_cols": [],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("hall_id", "Зал", "fk", fk="halls"),
            f("row_number", "Ряд", "int"),
            f("seat_number", "Номер места", "int"),
            f("category_id", "Категория места", "fk", fk="seat_categories"),
        ],
    },
    "sessions": {
        "title": "Сеансы",
        "singular": "Сеанс",
        "group": "Репертуар",
        "pk": ("id",),
        "label": "(SELECT title FROM movies WHERE id = t.movie_id) || ' — ' || (SELECT name FROM halls WHERE id = t.hall_id) || ', ' || t.session_date::text || ' ' || t.start_time::text",
        "search_cols": [],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("movie_id", "Фильм", "fk", fk="movies"),
            f("hall_id", "Зал", "fk", fk="halls"),
            f("format_id", "Формат показа", "fk", fk="formats"),
            f("session_date", "Дата сеанса", "date"),
            f("start_time", "Время начала", "time"),
            f("end_time", "Время окончания", "time"),
            f("base_price", "Базовая цена, ₽", "decimal", unit="money"),
            f("status", "Статус", "select", options=["запланирован", "идёт", "завершён", "отменён"], default="запланирован"),
        ],
    },
    "orders": {
        "title": "Заказы",
        "singular": "Заказ",
        "group": "Продажи",
        "pk": ("id",),
        "label": "t.order_number || ' (' || t.created_at::date::text || ', ' || t.status || ')'",
        "search_cols": ["order_number", "status", "channel"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("order_number", "Номер заказа", "text", placeholder="ORD-YYYYMMDD-XXX"),
            f("created_at", "Дата и время оформления", "datetime", required=False, default="now()"),
            f("channel", "Канал продажи", "select", options=["касса", "сайт", "приложение"]),
            f("status", "Статус", "select", options=["создан", "оплачен", "выполнен", "отменён", "возвращён"], default="создан"),
            f("total_gross", "Сумма без скидки, ₽", "decimal", default="0", unit="money"),
            f("total_discount", "Сумма скидки, ₽", "decimal", default="0", unit="money"),
            f("total_net", "Итого к оплате, ₽", "decimal", default="0", unit="money"),
            f("client_id", "Клиент", "fk", fk="clients", required=False),
            f("employee_id", "Кассир", "fk", fk="employees", required=False),
            f("hold_expires_at", "Удержание мест до", "datetime", required=False, default=None),
        ],
    },
    "tickets": {
        "title": "Билеты",
        "singular": "Билет",
        "group": "Продажи",
        "pk": ("id",),
        "label": "t.ticket_code || ' — ряд ' || (SELECT row_number::text FROM seats WHERE id = t.seat_id) || ' место ' || (SELECT seat_number::text FROM seats WHERE id = t.seat_id)",
        "search_cols": ["ticket_code", "status"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("ticket_code", "Код билета (QR / штрихкод)", "text"),
            f("order_id", "Заказ", "fk", fk="orders"),
            f("session_id", "Сеанс", "fk", fk="sessions"),
            f("seat_id", "Место", "fk", fk="seats"),
            f("price_gross", "Цена без скидки, ₽", "decimal", unit="money"),
            f("discount_amount", "Скидка, ₽", "decimal", default="0", unit="money"),
            f("status", "Статус", "select", options=["удержан", "продан", "использован", "истёк", "возвращён"], default="продан"),
            f("entered_at", "Время прохода", "datetime", required=False, default=None),
            f("eais_sent_at", "Передан в ЕАИС", "datetime", required=False, default=None),
        ],
    },
    "bar_products": {
        "title": "Товары бара",
        "singular": "Товар бара",
        "group": "Продажи",
        "pk": ("id",),
        "label": "t.name || ' (' || t.price::text || ' ₽)'",
        "search_cols": ["name", "category"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("name", "Наименование", "text"),
            f("category", "Категория", "text"),
            f("price", "Цена, ₽", "decimal", unit="money"),
            f("stock", "Остаток, шт.", "int", default="0"),
            f("is_active", "В продаже", "bool", required=False, default=True),
        ],
    },
    "order_items": {
        "title": "Строки заказа",
        "singular": "Строка заказа",
        "group": "Продажи",
        "pk": ("id",),
        "label": "(SELECT name FROM bar_products WHERE id = t.product_id) || ' × ' || t.quantity::text",
        "search_cols": [],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("order_id", "Заказ", "fk", fk="orders"),
            f("product_id", "Товар бара", "fk", fk="bar_products"),
            f("quantity", "Количество", "int", default="1"),
            f("unit_price", "Цена за единицу, ₽", "decimal", unit="money"),
        ],
    },
    "payments": {
        "title": "Платежи",
        "singular": "Платёж",
        "group": "Продажи",
        "pk": ("id",),
        "label": "t.operation || ' ' || t.amount::text || ' ₽ (' || t.paid_at::timestamp(0)::text || ')'",
        "search_cols": ["operation", "method", "card_mask"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("order_id", "Заказ", "fk", fk="orders"),
            f("paid_at", "Дата и время", "datetime", required=False, default="now()"),
            f("amount", "Сумма, ₽", "decimal", unit="money"),
            f("method", "Способ оплаты", "select", options=["карта", "наличные", "СБП"]),
            f("operation", "Тип операции", "select", options=["оплата", "возврат"], default="оплата"),
            f("status", "Статус", "select", options=["успешно", "в обработке", "отклонён"], default="успешно"),
            f("card_mask", "Маска карты", "text", required=False, placeholder="4276 **** **** 9012"),
        ],
    },
    "audit_log": {
        "title": "Журнал аудита",
        "singular": "Запись аудита",
        "group": "Отчётность",
        "pk": ("id",),
        "label": "t.table_name || ' #' || t.record_id::text || ' (' || t.action || ')'",
        "search_cols": ["table_name", "action", "changed_by"],
        "fields": [
            f("id", "ID", "readonly", required=False, default="авто"),
            f("table_name", "Таблица", "text"),
            f("record_id", "ID записи", "int"),
            f("action", "Действие", "select", options=["INSERT", "UPDATE", "DELETE"]),
            f("changed_by", "Пользователь", "text", required=False, default="admin"),
            f("changed_at", "Дата и время", "datetime", required=False, default="now()"),
            f("details", "Детали изменения", "textarea", required=False),
        ],
    },
}

TABLE_ORDER = list(TABLES.keys())


def pk_where(meta):
    return " AND ".join(f"{col} = %({col})s" for col in meta["pk"])


def pk_params(meta, values):
    return {col: values[col] for col in meta["pk"]}


def fk_options(table_name):
    from app.db import fetch_all
    meta = TABLES[table_name]
    return fetch_all(f"SELECT t.id AS value, {meta['label']} AS label FROM {table_name} t ORDER BY 2")


def fk_labels_for_ids(table_name, ids):
    if not ids:
        return {}
    meta = TABLES[table_name]
    rows = fetch_all(
        f"SELECT t.id AS value, {meta['label']} AS label FROM {table_name} t WHERE t.id = ANY(%(ids)s)",
        {"ids": list(ids)},
    )
    return {r["value"]: r["label"] for r in rows}


def fk_label_single(table_name, row):
    if table_name == "positions":
        return row["name"]
    if table_name == "employees":
        return f"{row['last_name']} {row['first_name']} ({row['login']})"
    if table_name == "discount_categories":
        return f"{row['name']} ({row['percent']}%)"
    if table_name == "clients":
        return f"{row['last_name']} {row['first_name']} ({row['phone']})"
    if table_name in ("genres", "formats", "halls", "seat_categories", "bar_products"):
        return row["name"]
    if table_name == "movies":
        return f"{row['title']} ({row['release_year']})"
    if table_name == "sessions":
        return f"{row.get('movie_title', 'Сеанс #' + str(row['id']))} · {row['session_date']} {str(row['start_time'])[:5]}"
    if table_name == "orders":
        return row["order_number"]
    if table_name == "tickets":
        return row["ticket_code"]
    if table_name == "seats":
        return f"Ряд {row['row_number']}, место {row['seat_number']}"
    if table_name == "order_items":
        return f"{row.get('product_name', 'Товар')} × {row['quantity']}"
    if table_name == "payments":
        return f"{row['operation']} {row['amount']} ₽"
    if table_name == "audit_log":
        return f"{row['table_name']} #{row['record_id']}"
    return str(row.get("id", ""))
