from decimal import Decimal
from flask import Flask
from app.db import init_pool, close_pool
from app.schema_meta import TABLES


def format_money(value):
    if value is None:
        return "—"
    try:
        d = Decimal(str(value))
        return f"{d:,.2f}".replace(",", " ").replace(".00", "") + " ₽"
    except Exception:
        return str(value)


def format_number_ru(value):
    if value is None:
        return "—"
    d = Decimal(str(value))
    s = f"{d:f}".rstrip("0").rstrip(".") if "." in f"{d:f}" else str(d)
    return s.replace(".", ",")


def format_dt(value):
    if not value:
        return "—"
    if hasattr(value, "tzinfo") and value.tzinfo is not None:
        value = value.astimezone()
    if hasattr(value, "strftime"):
        if hasattr(value, "hour"):
            return value.strftime("%d.%m.%Y %H:%M")
        return value.strftime("%d.%m.%Y")
    s = str(value).replace("T", " ")
    return s[:16]


def format_time(value):
    if not value:
        return "—"
    return str(value)[:5]


def status_class(status):
    mapping = {
        "оплачен": "badge-green",
        "продан": "badge-green",
        "успешно": "badge-green",
        "работает": "badge-green",
        "активен": "badge-green",
        "подтверждена": "badge-green",
        "в продаже": "badge-green",
        "использован": "badge-blue",
        "выполнен": "badge-blue",
        "завершён": "badge-gray",
        "идёт": "badge-amber",
        "создан": "badge-amber",
        "запланирован": "badge-amber",
        "удержан": "badge-amber",
        "на проверке": "badge-amber",
        "в обработке": "badge-amber",
        "отменён": "badge-red",
        "возвращён": "badge-red",
        "отклонён": "badge-red",
        "истёк": "badge-red",
        "истекла": "badge-red",
        "уволен": "badge-red",
        "заблокирован": "badge-red",
        "закрыт на обслуживание": "badge-red",
    }
    return mapping.get(status, "badge-gray")


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "cinema-dev-secret-key-change-in-prod"

    app.jinja_env.filters["money"] = format_money
    app.jinja_env.filters["number_ru"] = format_number_ru
    app.jinja_env.filters["dt"] = format_dt
    app.jinja_env.filters["time5"] = format_time
    app.jinja_env.filters["status_class"] = status_class

    def pk_args(row, meta):
        return "|".join(str(row[col]) for col in meta["pk"])

    app.jinja_env.filters["pk_args"] = pk_args

    @app.context_processor
    def inject_nav():
        groups = {}
        for name, meta in TABLES.items():
            groups.setdefault(meta["group"], []).append((name, meta))
        return {"nav_groups": groups}

    from app.routes import main_bp
    from app.crud import crud_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(crud_bp)

    @app.before_request
    def before_request():
        init_pool()

    import atexit
    atexit.register(close_pool)

    return app
