import math
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from psycopg import sql as pgsql
from app.db import get_conn, fetch_all, fetch_one
from app.schema_meta import TABLES, fk_label_single

crud_bp = Blueprint("crud", __name__)

PAGE_SIZE = 15


def get_meta(table):
    meta = TABLES.get(table)
    if not meta:
        abort(404)
    return meta


def get_fk_map(meta):
    fk_map = {}
    for field in meta["fields"]:
        if field["kind"] == "fk":
            fk_table = field["fk"]
            fk_meta = TABLES[fk_table]
            rows = fetch_all(
                f"SELECT t.id AS value, {fk_meta['label']} AS label FROM {fk_table} t ORDER BY 2"
            )
            fk_map[field["name"]] = rows
    return fk_map


def build_select(meta, table):
    select_parts = ["t.*"]
    joins = []
    for field in meta["fields"]:
        if field["kind"] == "fk":
            fk_table = field["fk"]
            fk_meta = TABLES[fk_table]
            alias = f"lbl_{field['name']}"
            joins.append(
                f"LEFT JOIN {fk_table} {alias} ON {alias}.id = t.{field['name']}"
            )
            select_parts.append(
                f"{fk_meta['label'].replace('t.', alias + '.').replace('%', '%%')} AS disp_{field['name']}"
            )
        elif field["name"] in meta["list_cols"] if hasattr(meta, "list_cols") else False:
            pass
    for field in meta["fields"]:
        if field["name"] == "movie_id" and table == "sessions":
            pass
    if table == "sessions":
        joins.append("LEFT JOIN movies lbl_m ON lbl_m.id = t.movie_id")
        select_parts.append("lbl_m.title AS disp_movie_title")
    if table == "tickets":
        joins.append("LEFT JOIN seats lbl_st ON lbl_st.id = t.seat_id")
        joins.append("LEFT JOIN halls lbl_h ON lbl_h.id = lbl_st.hall_id")
        select_parts.append(
            "lbl_h.name || ', ряд ' || lbl_st.row_number::text || ' место ' || lbl_st.seat_number::text AS disp_seat_full"
        )
    if table == "order_items":
        joins.append("LEFT JOIN bar_products lbl_bp ON lbl_bp.id = t.product_id")
        select_parts.append("lbl_bp.name AS disp_product_name")
    if table == "movie_genres":
        pass
    return "SELECT " + ", ".join(select_parts) + " FROM " + table + " t " + " ".join(joins)


def list_columns(meta, table):
    cols = []
    for field in meta["fields"]:
        if not field["list_col"]:
            continue
        if field["kind"] == "fk":
            cols.append({"key": f"disp_{field['name']}", "label": field["label"], "raw": field["name"], "kind": "fk"})
        elif field["kind"] == "bool":
            cols.append({"key": field["name"], "label": field["label"], "raw": field["name"], "kind": "bool"})
        else:
            cols.append({"key": field["name"], "label": field["label"], "raw": field["name"], "kind": field["kind"]})
    if table == "sessions":
        cols.insert(2, {"key": "disp_movie_title", "label": "Название фильма", "raw": "movie_id", "kind": "text"})
    if table == "tickets":
        cols = [c for c in cols if c["key"] != "disp_seat_id"]
        cols.insert(3, {"key": "disp_seat_full", "label": "Место в зале", "raw": "seat_id", "kind": "text"})
    if table == "order_items":
        cols = [c for c in cols if c["key"] != "disp_product_id"]
        cols.insert(2, {"key": "disp_product_name", "label": "Товар", "raw": "product_id", "kind": "text"})
    return cols


@crud_bp.route("/<table>/")
def list_view(table):
    meta = get_meta(table)
    page = max(1, request.args.get("page", 1, type=int))
    q = request.args.get("q", "").strip()
    where_sql = ""
    params = {}
    if q and meta["search_cols"]:
        clauses = [f"CAST(t.{col} AS TEXT) ILIKE %(q)s" for col in meta["search_cols"]]
        where_sql = " WHERE " + " OR ".join(clauses)
        params["q"] = f"%{q}%"

    base_sql = build_select(meta, table)
    count_row = fetch_one(f"SELECT COUNT(*) AS cnt FROM ({base_sql}{where_sql}) sub", params)
    total = count_row["cnt"]
    pages = max(1, math.ceil(total / PAGE_SIZE))
    page = min(page, pages)

    rows = fetch_all(
        f"{base_sql}{where_sql} ORDER BY t.{meta['pk'][0]} DESC LIMIT %(limit)s OFFSET %(offset)s",
        {**params, "limit": PAGE_SIZE, "offset": (page - 1) * PAGE_SIZE},
    )
    cols = list_columns(meta, table)
    return render_template(
        "table_list.html",
        table=table,
        meta=meta,
        rows=rows,
        cols=cols,
        q=q,
        page=page,
        pages=pages,
        total=total,
    )


def parse_form(meta, form):
    data = {}
    for field in meta["fields"]:
        if field["kind"] == "readonly":
            continue
        name = field["name"]
        if field["kind"] == "bool":
            data[name] = form.get(name) == "on"
            continue
        raw = form.get(name, "").strip()
        if raw == "":
            if field["default"] in ("now()",) and field["kind"] == "datetime":
                data[name] = None
            elif field["default"] is not None and field["default"] not in ("авто",):
                if field["kind"] in ("int", "decimal") and field["default"] in ("0", 0):
                    data[name] = field["default"]
                elif field["default"] == "now()":
                    data[name] = None
                else:
                    data[name] = None
            else:
                data[name] = None
            if data[name] is None and field["required"]:
                # оставляем None — NOT NULL в БД вернёт понятную ошибку
                pass
        else:
            data[name] = raw
    return data


@crud_bp.route("/<table>/new", methods=["GET", "POST"])
def create_view(table):
    meta = get_meta(table)
    fk_map = get_fk_map(meta)
    form_data = {}
    for field in meta["fields"]:
        if field["kind"] == "bool" and field["default"] is not None:
            form_data[field["name"]] = field["default"]
        elif field["default"] not in (None, "авто", "now()"):
            form_data[field["name"]] = field["default"]

    if request.method == "POST":
        data = parse_form(meta, request.form)
        form_data.update(request.form.to_dict())
        form_data = {**form_data, **{k: request.form.get(k) for k in request.form}}
        for field in meta["fields"]:
            if field["kind"] == "bool":
                form_data[field["name"]] = field["name"] in request.form

        cols = list(data.keys())
        try:
            with get_conn() as conn:
                conn.execute("SET LOCAL app.user_login = 'admin'")
                placeholders = [pgsql.SQL("%s")] * len(cols)
                query = pgsql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
                    pgsql.Identifier(table),
                    pgsql.SQL(", ").join(pgsql.Identifier(c) for c in cols),
                    pgsql.SQL(", ").join(placeholders),
                )
                conn.execute(query, [data[c] for c in cols])
            flash(f"{meta['singular']}: запись успешно добавлена.", "success")
            return redirect(url_for("crud.list_view", table=table))
        except Exception as exc:
            msg = extract_db_error(exc)
            flash(msg, "error")

    return render_template(
        "form.html",
        table=table,
        meta=meta,
        fk_map=fk_map,
        record=form_data,
        is_new=True,
    )


@crud_bp.route("/<table>/<pk>/edit", methods=["GET", "POST"])
def edit_view(table, pk):
    meta = get_meta(table)
    pk_cols = meta["pk"]
    try:
        pk_vals = [int(x) for x in pk.split("|")]
    except ValueError:
        abort(404)
    pk_dict = dict(zip(pk_cols, pk_vals))
    where_clause = " AND ".join(f"{c} = %({c})s" for c in pk_cols)

    row = fetch_one(f"SELECT * FROM {table} WHERE {where_clause}", pk_dict)
    if not row:
        abort(404)

    fk_map = get_fk_map(meta)
    if request.method == "POST":
        data = parse_form(meta, request.form)
        update_cols = [c for c in data.keys() if c not in pk_cols]
        form_data = {**row, **{k: request.form.get(k) for k in request.form}}
        for field in meta["fields"]:
            if field["kind"] == "bool":
                form_data[field["name"]] = field["name"] in request.form
        try:
            with get_conn() as conn:
                conn.execute("SET LOCAL app.user_login = 'admin'")
                query = pgsql.SQL("UPDATE {} SET {} WHERE {}").format(
                    pgsql.Identifier(table),
                    pgsql.SQL(", ").join(
                        pgsql.SQL("{} = %s").format(pgsql.Identifier(c)) for c in update_cols
                    ),
                    pgsql.SQL(" AND ").join(
                        pgsql.SQL("{} = %s").format(pgsql.Identifier(c)) for c in pk_cols
                    ),
                )
                conn.execute(query, [data[c] for c in update_cols] + pk_vals)
            flash(f"{meta['singular']}: изменения сохранены.", "success")
            return redirect(url_for("crud.list_view", table=table))
        except Exception as exc:
            flash(extract_db_error(exc), "error")
        row = form_data

    return render_template(
        "form.html",
        table=table,
        meta=meta,
        fk_map=fk_map,
        record=row,
        is_new=False,
        pk_value=pk,
    )


@crud_bp.route("/<table>/<pk>/delete", methods=["POST"])
def delete_view(table, pk):
    meta = get_meta(table)
    try:
        pk_vals = [int(x) for x in pk.split("|")]
    except ValueError:
        abort(404)
    where_clause = " AND ".join(f"{c} = %s" for c in meta["pk"])
    try:
        with get_conn() as conn:
            conn.execute("SET LOCAL app.user_login = 'admin'")
            conn.execute(f"DELETE FROM {table} WHERE {where_clause}", pk_vals)
        flash(f"{meta['singular']}: запись удалена.", "success")
    except Exception as exc:
        flash(extract_db_error(exc), "error")
    return redirect(url_for("crud.list_view", table=table))


def extract_db_error(exc):
    msg = getattr(exc, "diag", None)
    if msg and getattr(msg, "message_primary", None):
        text = msg.message_primary
        if msg.constraint_name:
            return f"База отклонила запись ({msg.constraint_name}): {text}"
        return f"База отклонила запись: {text}"
    return f"Ошибка базы данных: {str(exc).strip()}"
