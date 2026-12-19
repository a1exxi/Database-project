"""Сборка итогового отчёта Word по шаблону преподавателя."""
import os
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = r"D:\Документы и фото\УНИВЕР\БД\Примет отчета БД.docx"
OUT_PATH = os.path.join(ROOT, "docs", "Отчет_БД_Кинотеатр_Алексеев.docx")
SHOTS = os.path.join(ROOT, "screenshots")


def set_cell_bg(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def clear_after_title(doc, keep_paragraphs=28):
    body = doc.element.body
    # оставляем титульный лист (первые 28 абзацев) и sectPr
    elements = list(body)
    p_count = 0
    to_remove = []
    for el in elements:
        if el.tag == qn("w:p"):
            p_count += 1
            if p_count > keep_paragraphs:
                to_remove.append(el)
        elif el.tag != qn("w:sectPr"):
            to_remove.append(el)
    for el in to_remove:
        body.remove(el)


def add_heading(doc, text, level=1, page_break=False):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(12 if level == 1 else 10)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.15
    pf.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14 if level == 1 else 13)
    return p


def add_para(doc, text, bold_prefix=None, indent=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1.25) if indent else None
    pf.space_after = Pt(4)
    pf.line_spacing = 1.5
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(14)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    return p


def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Cm(0.75)
    pf.first_line_indent = Cm(-0.4)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.3
    rb = p.add_run("– ")
    rb.font.name = "Times New Roman"
    rb.font.size = Pt(14)
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.bold = True
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(14)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    return p


def add_code(doc, code):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.6)
    pf.space_before = Pt(4)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.0
    for i, line in enumerate(code.strip("\n").splitlines()):
        r = p.add_run(line + ("\n" if i < len(code.strip("\n").splitlines()) - 1 else ""))
        r.font.name = "Consolas"
        r.font.size = Pt(9.5)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F2F4F8")
    pPr.append(shd)
    return p


def add_table(doc, headers, rows, widths=None, font_size=10.5):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    hdr = table.rows[0].cells
    trPr = table.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        set_cell_bg(hdr[i], "DCE5F2")
        if widths:
            hdr[i].width = Cm(widths[i])
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            if widths:
                cells[i].width = Cm(widths[i])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_figure(doc, filename, caption, width_cm=15.5):
    path = os.path.join(SHOTS, filename)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    r = cap.add_run(caption)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.italic = True


SCHEMA_TABLES = [
    ("positions (должности)", [
        ("id", "Код должности", "integer", "PK", "SERIAL, NOT NULL"),
        ("name", "Наименование", "varchar(100)", "UNIQUE", "NOT NULL"),
        ("salary", "Оклад, ₽", "domain_money", "—", "NOT NULL, ≥ 0"),
    ]),
    ("employees (сотрудники)", [
        ("id", "Код сотрудника", "integer", "PK", "SERIAL, NOT NULL"),
        ("last_name / first_name", "Фамилия, имя", "varchar(60)", "—", "NOT NULL"),
        ("middle_name", "Отчество", "varchar(60)", "—", "NULL"),
        ("birth_date", "Дата рождения", "date", "—", "NOT NULL; при найме ≥ 16 лет"),
        ("phone", "Телефон", "domain_phone_ru", "—", "NOT NULL, формат +7"),
        ("hired_on", "Дата приёма", "date", "—", "NOT NULL"),
        ("position_id", "Должность", "integer", "FK → positions", "NOT NULL, ON DELETE RESTRICT"),
        ("login", "Логин", "varchar(50)", "UNIQUE", "NOT NULL"),
        ("password_hash", "Хэш пароля", "varchar(255)", "—", "NOT NULL"),
        ("status", "Статус", "varchar(20)", "—", "активен / заблокирован / уволен"),
    ]),
    ("discount_categories (категории скидок)", [
        ("id", "Код категории", "integer", "PK", "SERIAL, NOT NULL"),
        ("name", "Наименование", "varchar(100)", "UNIQUE", "NOT NULL"),
        ("percent", "Процент скидки", "domain_discount_percent", "—", "NOT NULL, 0…100"),
        ("requires_document", "Обязателен документ", "boolean", "—", "NOT NULL, по умолч. FALSE"),
    ]),
    ("clients (клиенты)", [
        ("id", "Код клиента", "integer", "PK", "SERIAL, NOT NULL"),
        ("last_name / first_name / middle_name", "ФИО", "varchar(60)", "—", "Фамилия и имя NOT NULL"),
        ("birth_date", "Дата рождения", "date", "—", "NOT NULL, ≤ CURRENT_DATE"),
        ("phone", "Телефон", "domain_phone_ru", "UNIQUE", "NOT NULL"),
        ("email", "E-mail", "domain_email", "UNIQUE", "NULL, формат e-mail"),
        ("loyalty_card", "Карта постоянного зрителя", "varchar(30)", "UNIQUE", "NULL"),
        ("password_hash", "Хэш пароля", "varchar(255)", "—", "NOT NULL"),
        ("registered_at", "Дата регистрации", "timestamptz", "—", "NOT NULL, DEFAULT now()"),
        ("discount_category_id", "Категория скидки", "integer", "FK → discount_categories", "NULL, ON DELETE RESTRICT"),
        ("discount_status", "Статус льготы", "varchar(20)", "—", "нет / на проверке / подтверждена / истекла"),
        ("document_type / document_number", "Документ-основание", "varchar(60)", "—", "обязателен триггером, если требует категория"),
        ("discount_valid_until", "Срок действия льготы", "date", "—", "обязателен при подтверждённой льготе"),
    ]),
    ("genres (жанры)", [
        ("id", "Код жанра", "integer", "PK", "SERIAL, NOT NULL"),
        ("name", "Наименование", "varchar(80)", "UNIQUE", "NOT NULL"),
    ]),
    ("movies (фильмы)", [
        ("id", "Код фильма", "integer", "PK", "SERIAL, NOT NULL"),
        ("title / original_title", "Название", "varchar(200)", "—", "title NOT NULL"),
        ("release_year", "Год выпуска", "smallint", "—", "NOT NULL, 1888…2100"),
        ("country / director", "Страна, режиссёр", "varchar(100/150)", "—", "NOT NULL"),
        ("duration_min", "Длительность, мин", "smallint", "—", "NOT NULL, > 0"),
        ("age_rating", "Возрастное ограничение", "domain_age_rating", "—", "NOT NULL, 0+/6+/12+/16+/18+"),
        ("description / poster_url", "Описание, постер", "text / varchar(500)", "—", "NULL"),
        ("rental_certificate", "№ прокатного удостоверения", "varchar(40)", "UNIQUE", "NOT NULL"),
        ("rental_start / rental_end", "Срок проката", "date", "—", "NOT NULL, rental_end ≥ rental_start"),
    ]),
    ("movie_genres (фильм — жанр)", [
        ("movie_id", "Фильм", "integer", "PK, FK → movies", "NOT NULL, ON DELETE CASCADE"),
        ("genre_id", "Жанр", "integer", "PK, FK → genres", "NOT NULL, ON DELETE RESTRICT"),
    ]),
    ("formats (форматы показа)", [
        ("id", "Код формата", "integer", "PK", "SERIAL, NOT NULL"),
        ("name", "Наименование (2D, 3D, IMAX)", "varchar(30)", "UNIQUE", "NOT NULL"),
        ("price_surcharge", "Надбавка к цене, ₽", "domain_money", "—", "NOT NULL, ≥ 0"),
    ]),
    ("halls (кинозалы)", [
        ("id", "Код зала", "integer", "PK", "SERIAL, NOT NULL"),
        ("name", "Название зала", "varchar(100)", "UNIQUE", "NOT NULL"),
        ("capacity", "Вместимость", "integer", "—", "NOT NULL, > 0"),
        ("status", "Статус зала", "varchar(30)", "—", "работает / закрыт на обслуживание"),
    ]),
    ("seat_categories (категории мест)", [
        ("id", "Код категории", "integer", "PK", "SERIAL, NOT NULL"),
        ("name", "Наименование", "varchar(60)", "UNIQUE", "NOT NULL"),
        ("price_coefficient", "Ценовой коэффициент", "domain_price_coefficient", "—", "NOT NULL, > 0"),
    ]),
    ("seats (места)", [
        ("id", "Код места", "integer", "PK", "SERIAL, NOT NULL"),
        ("hall_id", "Зал", "integer", "FK → halls", "NOT NULL, ON DELETE RESTRICT"),
        ("row_number / seat_number", "Ряд, номер места", "smallint", "UNIQUE с hall_id", "NOT NULL, > 0"),
        ("category_id", "Категория места", "integer", "FK → seat_categories", "NOT NULL, ON DELETE RESTRICT"),
    ]),
    ("sessions (сеансы)", [
        ("id", "Код сеанса", "integer", "PK", "SERIAL, NOT NULL"),
        ("movie_id / hall_id / format_id", "Фильм, зал, формат", "integer", "FK", "NOT NULL, ON DELETE RESTRICT"),
        ("session_date", "Дата сеанса", "date", "—", "NOT NULL, в сроке проката (триггер)"),
        ("start_time / end_time", "Начало и окончание", "time", "—", "NOT NULL, end > start, начало + длительность + 15 мин"),
        ("base_price", "Базовая цена, ₽", "domain_money", "—", "NOT NULL, ≥ 0"),
        ("status", "Статус сеанса", "varchar(20)", "—", "запланирован / идёт / завершён / отменён"),
    ]),
    ("orders (заказы)", [
        ("id", "Код заказа", "integer", "PK", "SERIAL, NOT NULL"),
        ("order_number", "Номер заказа", "varchar(30)", "UNIQUE", "NOT NULL"),
        ("created_at", "Дата и время оформления", "timestamptz", "—", "NOT NULL, DEFAULT now()"),
        ("channel", "Канал продажи", "varchar(20)", "—", "касса / сайт / приложение"),
        ("status", "Статус заказа", "varchar(20)", "—", "создан / оплачен / выполнен / отменён / возвращён"),
        ("total_gross / total_discount / total_net", "Суммы заказа, ₽", "domain_money", "—", "NOT NULL, net = gross − discount (триггер)"),
        ("client_id", "Клиент", "integer", "FK → clients", "NULL, ON DELETE RESTRICT"),
        ("employee_id", "Кассир", "integer", "FK → employees", "NULL, ON DELETE RESTRICT"),
        ("hold_expires_at", "Срок удержания мест", "timestamptz", "—", "NULL, created_at + 15 мин"),
    ]),
    ("tickets (билеты)", [
        ("id", "Код билета", "integer", "PK", "SERIAL, NOT NULL"),
        ("ticket_code", "QR / штрихкод", "varchar(64)", "UNIQUE", "NOT NULL"),
        ("order_id", "Заказ", "integer", "FK → orders", "NOT NULL, ON DELETE RESTRICT"),
        ("session_id / seat_id", "Сеанс, место", "integer", "FK, частичный UNIQUE", "NOT NULL; зал места = залу сеанса (триггер)"),
        ("price_gross / discount_amount", "Цена и скидка, ₽", "domain_money", "—", "NOT NULL, discount ≤ gross"),
        ("status", "Статус билета", "varchar(20)", "—", "удержан / продан / использован / истёк / возвращён"),
        ("entered_at / eais_sent_at", "Проход, передача в ЕАИС", "timestamptz", "—", "NULL"),
    ]),
    ("bar_products (товары бара)", [
        ("id", "Код товара", "integer", "PK", "SERIAL, NOT NULL"),
        ("name / category", "Наименование, категория", "varchar(150/60)", "UNIQUE (name)", "NOT NULL"),
        ("price", "Цена, ₽", "domain_money", "—", "NOT NULL, ≥ 0"),
        ("stock", "Остаток, шт.", "integer", "—", "NOT NULL, ≥ 0"),
        ("is_active", "В продаже", "boolean", "—", "NOT NULL, DEFAULT TRUE"),
    ]),
    ("order_items (строки заказа)", [
        ("id", "Код строки", "integer", "PK", "SERIAL, NOT NULL"),
        ("order_id", "Заказ", "integer", "FK → orders", "NOT NULL, ON DELETE CASCADE"),
        ("product_id", "Товар бара", "integer", "FK → bar_products", "NOT NULL, ON DELETE RESTRICT"),
        ("quantity", "Количество", "integer", "UNIQUE с заказом и товаром", "NOT NULL, ≥ 1"),
        ("unit_price", "Цена за единицу, ₽", "domain_money", "—", "NOT NULL, ≥ 0"),
    ]),
    ("payments (платежи)", [
        ("id", "Код платежа", "integer", "PK", "SERIAL, NOT NULL"),
        ("order_id", "Заказ", "integer", "FK → orders", "NOT NULL, ON DELETE RESTRICT"),
        ("paid_at", "Дата и время", "timestamptz", "—", "NOT NULL, DEFAULT now()"),
        ("amount", "Сумма, ₽", "domain_positive_money", "—", "NOT NULL, > 0"),
        ("method / operation", "Способ, тип операции", "varchar(20)", "—", "карта/наличные/СБП; оплата/возврат"),
        ("status", "Статус платежа", "varchar(20)", "—", "успешно / в обработке / отклонён"),
        ("card_mask", "Маска карты", "varchar(19)", "—", "NULL, формат 4276 **** **** 9012"),
    ]),
    ("audit_log (журнал аудита)", [
        ("id", "Код записи", "bigint", "PK", "BIGSERIAL, NOT NULL"),
        ("table_name / record_id", "Таблица и ID записи", "varchar(64) / integer", "—", "NOT NULL"),
        ("action", "Операция", "varchar(20)", "—", "INSERT / UPDATE / DELETE"),
        ("changed_by / changed_at", "Кто и когда изменил", "varchar(100) / timestamptz", "—", "DEFAULT now()"),
        ("details", "Старые и новые значения (JSON)", "text", "—", "NULL"),
    ]),
]


def build():
    doc = docx.Document(TEMPLATE)
    clear_after_title(doc, keep_paragraphs=28)
    for p in doc.paragraphs[:28]:
        if "Автоматизация учёта групповой поездки" in p.text:
            for r in p.runs:
                if "Автоматизация учёта групповой поездки" in r.text:
                    r.text = r.text.replace("Автоматизация учёта групповой поездки", "Автоматизация учёта кинотеатра")
        if p.text.strip() == "студент группы _______________":
            for r in p.runs:
                r.text = ""
            p.runs[0].text = "Алексеев Илья Александрович,"
        if p.text.strip() == "________________________________":
            for r in p.runs:
                r.text = ""
            p.runs[0].text = "Костылев Георгий Дмитриевич"

    # Нумерация страниц в нижнем колонтитуле (убираем старое поле из шаблона, чтобы не дублировалось)
    section = doc.sections[0]
    section.different_first_page_header_footer = True
    footer_p = section.footer.paragraphs[0]
    for child in list(footer_p._p):
        if child.tag != qn("w:pPr"):
            footer_p._p.remove(child)
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_p.add_run()
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)

    # СОДЕРЖАНИЕ
    p_toc = doc.add_paragraph()
    p_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_toc.add_run("СОДЕРЖАНИЕ")
    r.bold = True
    r.font.size = Pt(14)
    toc_items = [
        "1. Описание предметной области. Постановка задачи",
        "   1.1. Описание предметной области и исходный документ",
        "   1.2. Постановка задачи",
        "   1.3. Пользователи и сценарии работы",
        "   1.4. Ограничения и бизнес-правила",
        "2. Нормализация (1НФ, 2НФ, 3НФ)",
        "3. ER-моделирование",
        "4. Описание базы данных",
        "   4.1. Домены и типы столбцов",
        "   4.2. Таблицы и столбцы",
        "   4.3. Диаграмма базы данных",
        "   4.4. Хранимые процедуры, функции и триггеры",
        "   4.5. Транзакции и конкурентный доступ",
        "   4.6. Индексы и план выполнения запроса",
        "   4.7. Примеры запросов к базе",
        "5. Описание приложения",
        "   5.1. Экраны по всем таблицам",
        "   5.2. Ограничения в интерфейсе",
        "   5.3. Репозиторий",
        "Заключение",
        "Список использованных источников",
    ]
    for item in toc_items:
        p = doc.add_paragraph(item)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(2)

    # РАЗДЕЛ 1
    add_heading(doc, "1. ОПИСАНИЕ ПРЕДМЕТНОЙ ОБЛАСТИ. ПОСТАНОВКА ЗАДАЧИ", level=1, page_break=True)
    add_heading(doc, "1.1. Описание предметной области и исходный документ", level=2)
    add_para(doc, "Предметная область — кинотеатр. Кинотеатр предоставляет зрителям услугу платного показа фильмов в кинозалах и продаёт сопутствующие товары в баре. Необходимо автоматизировать ведение каталога фильмов и репертуара, формирование расписания сеансов по залам, продажу билетов с выбором места (касса, сайт, мобильное приложение), учёт льгот и скидок, продажу товаров бара, приём оплаты и возвраты, контроль билетов на входе, передачу сведений о каждом проданном билете в ЕАИС и формирование отчётности по сборам и загрузке залов. Описание предметной области подготовлено совместно с Г. А. Костылевым и дополнено разделами о транзакциях и индексах.")
    add_para(doc, "Основным исходным документом является билет. На бумажном или электронном билете одновременно записаны реквизиты организации, сведения о фильме и сеансе, место в зале, цена со скидкой и данные о продаже.")

    add_figure(doc, "01_main.png", "Рисунок 1 – Главная страница приложения (дашборд кинотеатра)")
    # Уберём рисунок 1 отсюда и поставим таблицу исходного билета ниже в правильном порядке
    doc._body._body.remove(doc.paragraphs[-2]._p)
    doc._body._body.remove(doc.paragraphs[-1]._p)

    add_table(doc,
        ["Реквизит билета", "Пример значения", "Откуда берётся в базе"],
        [
            ("БИЛЕТ № / QR-код", "BK-ORD-20261219-001-1-A1B2C3D4", "tickets.ticket_code"),
            ("Демонстратор фильма", "ООО «Горизонт», ИНН, адрес", "константы организации (шапка чека)"),
            ("Фильм", "Дюна: Часть вторая", "movies.title"),
            ("Возрастное ограничение", "12+", "movies.age_rating"),
            ("№ прокатного удостоверения", "РФ-24-019281", "movies.rental_certificate"),
            ("Формат показа", "IMAX", "formats.name"),
            ("Зал", "Зал 1 «Премьера»", "halls.name"),
            ("Дата сеанса / время начала", "19.12.2026 / 15:00", "sessions.session_date, start_time"),
            ("Ряд / место / категория места", "3 / 5 / стандарт", "seats.row_number, seat_number, seat_categories.name"),
            ("Цена без скидки, руб.", "800,00", "tickets.price_gross"),
            ("Скидка, руб.", "120,00", "tickets.discount_amount"),
            ("Итого к оплате, руб.", "680,00", "tickets.price_gross − tickets.discount_amount"),
            ("Заказ № / дата и время продажи", "ORD-20261219-001 / 19.12.2026 12:05", "orders.order_number, created_at"),
            ("Канал продажи / кассир", "касса / Иванов Алексей Сергеевич", "orders.channel, employees"),
        ],
        widths=[5.0, 5.5, 5.5], font_size=10.5)
    add_para(doc, "Таблица 1 – Реквизиты исходного документа «Билет» и их источники в базе", indent=False).alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_para(doc, "Если хранить весь билет одной широкой строкой, возникают три аномалии. Аномалия обновления: при переносе фильма в другой зал или смене номера прокатного удостоверения пришлось бы править каждый уже проданный билет. Аномалия вставки: нельзя завести новый фильм или зал с местами, пока на него не продан хотя бы один билет. Аномалия удаления: при удалении последнего возвращённого билета сеанса вместе с ним исчезли бы сведения о самом сеансе, фильме и схеме зала. Кроме того, список жанров фильма («фантастика, боевик, приключения») в одной ячейке нарушает атомарность.")

    add_heading(doc, "1.2. Постановка задачи", level=2)
    add_para(doc, "Требуется спроектировать базу данных PostgreSQL cinema, в которой каждый факт хранится один раз в своей таблице (третья нормальная форма), и разработать веб-приложение на Python (Flask) для работы со всеми таблицами. Система должна поддерживать просмотр списков, добавление, изменение и удаление записей по каждой таблице; выбор внешних ключей из связанных таблиц по названию; проверку бизнес-правил на уровне БД (домены, CHECK, UNIQUE, FK, триггеры и хранимые процедуры); атомарную продажу и возврат билетов с защитой от двойной продажи места; формирование отчётов по сборам, загрузке залов и реестра для ЕАИС.")

    add_heading(doc, "1.3. Пользователи и сценарии работы", level=2)
    add_table(doc,
        ["Роль", "Типовые сценарии работы с системой"],
        [
            ("Системный администратор", "Регистрация сотрудников, назначение должностей, блокировка учётных записей уволенных, контроль журнала аудита."),
            ("Менеджер по репертуару", "Ведение каталога фильмов и жанров, создание и отмена сеансов, установка базовых цен, отчёты по сборам и загрузке залов."),
            ("Кассир", "Поиск сеанса, выбор мест на схеме зала, оформление и оплата заказа, продажа товаров бара, регистрация клиентов, оформление возвратов."),
            ("Контролёр", "Сканирование QR-кода билета на входе, проверка даты сеанса и статуса, отметка прохода."),
            ("Бухгалтер", "Контроль платежей и возвратов, финансовые отчёты за период, сверка проданных билетов с реестром ЕАИС."),
            ("Зритель (внешний)", "Просмотр афиши и расписания, покупка билетов на сайте или в приложении, оплата, возврат, история заказов."),
        ],
        widths=[4.2, 11.8], font_size=11)
    add_para(doc, "Таблица 2 – Роли пользователей и сценарии", indent=False).alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_heading(doc, "1.4. Ограничения и бизнес-правила", level=2)
    add_bullet(doc, "номер прокатного удостоверения у фильма обязателен и уникален; у фильма указан хотя бы один жанр; дата окончания проката не раньше начала.", bold_prefix="Фильмы и репертуар: ")
    add_bullet(doc, "сеанс создаётся только на даты проката фильма и только для зала со статусом «работает»; сеансы в одном зале не пересекаются, время окончания равно началу плюс длительность фильма и перерыв 15 минут; статусы сеанса меняются только «запланирован» → «идёт» → «завершён» либо «запланирован» → «отменён».", bold_prefix="Расписание: ")
    add_bullet(doc, "одно место на один сеанс продаётся только один раз; выбранные места удерживаются за заказом 15 минут, после чего неоплаченный заказ отменяется; продажа прекращается в момент начала сеанса; билет на фильм 18+ не продаётся зрителю младше 18 лет.", bold_prefix="Продажа билетов: ")
    add_bullet(doc, "оплата предшествует выдаче: билет с QR-кодом формируется только после успешного платежа; возврат по инициативе зрителя возможен не позднее чем за 1 час до начала сеанса, а при отмене сеанса возврат формируется автоматически в полном объёме.", bold_prefix="Финансовые операции: ")
    add_bullet(doc, "льготная скидка действует только на билеты (не на бар), применяется при подтверждённом статусе и неистёкшем сроке; при покупке 10 и более билетов в одном заказе добавляется групповая скидка 5 %.", bold_prefix="Скидки и льготы: ")
    add_bullet(doc, "цены и надбавки ≥ 0, стоимость платежа > 0, длительность фильма > 0, вместимость зала > 0, ряд и место > 0, возраст сотрудника на дату приёма ≥ 16 лет, процент скидки от 0 до 100, коэффициент категории места > 0.", bold_prefix="Ограничения значений: ")
    add_bullet(doc, "физическое удаление сущностей с историей запрещено внешними ключами ON DELETE RESTRICT; изменения цен, расписания, заказов и платежей фиксируются в журнале аудита.", bold_prefix="Целостность и аудит: ")

    # РАЗДЕЛ 2
    add_heading(doc, "2. НОРМАЛИЗАЦИЯ", level=1, page_break=True)
    add_para(doc, "Нормализация сводит широкую строку билета к набору таблиц третьей нормальной формы так, чтобы каждый факт хранился один раз и зависел только от ключа своей таблицы.")

    add_heading(doc, "2.1. Первая нормальная форма (1НФ)", level=2)
    add_para(doc, "В исходном документе список жанров фильма и список товаров бара в заказе представлены множественными значениями. В 1НФ каждая ячейка содержит одно атомарное значение, а каждая строка имеет ключ. Получается широкая таблица ticket_raw с составным ключом (номер билета). Список жанров разворачивается в отдельные строки, из-за чего реквизиты фильма, сеанса, места и заказа многократно дублируются на каждый жанр. Убрано нарушение 1НФ: многозначные атрибуты (списки жанров и позиций бара) вынесены из ячеек в отдельные строки.")

    add_heading(doc, "2.2. Вторая нормальная форма (2НФ)", level=2)
    add_para(doc, "Во второй нормальной форме каждый неключевой атрибут зависит от всего составного ключа, а не от его части. В широкой таблице выделяются части ключа — фильм, сеанс, место, заказ, сотрудник, товар — и образуются отдельные сущности. Устраняются следующие частичные зависимости:")
    add_bullet(doc, "название, год, страна, режиссёр, длительность, возрастное ограничение, описание, прокатное удостоверение и срок проката зависят только от фильма, а не от номера билета — выделяется таблица movies.", bold_prefix="movies: ")
    add_bullet(doc, "наименование жанра зависит только от жанра, а принадлежность жанра фильму — от пары «фильм + жанр» — выделяются genres и movie_genres.", bold_prefix="genres, movie_genres: ")
    add_bullet(doc, "дата, время начала и окончания, базовая цена и статус зависят только от сеанса — выделяется sessions.", bold_prefix="sessions: ")
    add_bullet(doc, "ряд, номер места, зал и категория места зависят только от места — выделяется seats.", bold_prefix="seats: ")
    add_bullet(doc, "дата оформления, канал продажи, статус, клиент и кассир зависят только от заказа — выделяется orders.", bold_prefix="orders: ")
    add_bullet(doc, "ФИО, логин, телефон и дата найма зависят только от сотрудника; ФИО, телефон и e-mail — только от клиента — выделяются employees и clients.", bold_prefix="employees, clients: ")
    add_bullet(doc, "наименование, категория и цена товара зависят только от товара, а количество и цена за единицу — от строки заказа — выделяются bar_products и order_items.", bold_prefix="bar_products, order_items: ")

    add_heading(doc, "2.3. Третья нормальная форма (3НФ)", level=2)
    add_para(doc, "В третьей нормальной форме неключевой атрибут не зависит от другого неключевого атрибута (нет транзитивных зависимостей через неключевое поле). Устраняются транзитивные зависимости:")
    add_bullet(doc, "оклад зависит от должности сотрудника, а должность — от сотрудника. Выделен справочник positions: смена оклада должности правит одну строку, а не карточки всех кассиров.", bold_prefix="employees → positions (оклад): ")
    add_bullet(doc, "процент скидки и признак обязательного документа зависят от категории скидки, присвоенной клиенту. Выделен справочник discount_categories.", bold_prefix="clients → discount_categories (процент): ")
    add_bullet(doc, "вместимость и статус зала зависят от зала, а не от сеанса или места. Выделен справочник halls; ценовой коэффициент зависит от категории места — выделен seat_categories.", bold_prefix="halls и seat_categories: ")
    add_bullet(doc, "надбавка к цене зависит от формата показа, а не от сеанса. Выделен справочник formats: изменение надбавки IMAX не требует переписывать сеансы.", bold_prefix="sessions → formats (надбавка): ")
    add_bullet(doc, "итоговая сумма заказа не вводится вручную, а вычисляется триггером БД как сумма активных билетов и строк бара за вычетом скидок, что исключает расхождение суммы с составом заказа.", bold_prefix="orders (суммы): ")

    add_table(doc,
        ["Группа таблиц", "Таблицы 3НФ", "Назначение"],
        [
            ("Персонал", "positions, employees", "Должности и сотрудники кинотеатра"),
            ("Клиенты и льготы", "discount_categories, clients", "Категории скидок и зрители с подтверждением льгот"),
            ("Каталог фильмов", "genres, movies, movie_genres", "Фильмы, жанры и связь многие-ко-многим"),
            ("Залы и места", "formats, halls, seat_categories, seats", "Форматы показа, залы, категории и схема мест"),
            ("Репертуар", "sessions", "Сеансы по залам с датами, временем и ценами"),
            ("Продажи", "orders, tickets, bar_products, order_items, payments", "Заказы, билеты, бар, платежи и возвраты"),
            ("Контроль", "audit_log", "Журнал аудита изменений"),
        ],
        widths=[3.6, 7.2, 5.2], font_size=11)
    add_para(doc, "Таблица 3 – Итоговый состав базы данных cinema (18 таблиц)", indent=False).alignment = WD_ALIGN_PARAGRAPH.CENTER

    # РАЗДЕЛ 3
    add_heading(doc, "3. ER-МОДЕЛИРОВАНИЕ", level=1, page_break=True)
    add_para(doc, "В модели «сущность — связь» выделены самостоятельные справочники и ассоциативные сущности для связей многие-ко-многим (M:N). Каждая связь проверена в обе стороны:")
    add_bullet(doc, "один фильм имеет много жанров, один жанр относится ко многим фильмам — связь M:N реализована таблицей movie_genres с составным первичным ключом (movie_id, genre_id).")
    add_bullet(doc, "один заказ содержит много товаров бара, один товар встречается во многих заказах — связь M:N реализована таблицей order_items.")
    add_bullet(doc, "одно место зала участвует во многих сеансах, на одном сеансе продаётся много мест — связь M:N реализована сущностью «Билет» (tickets). Пара (сеанс, место) уникальна среди активных билетов.")
    add_bullet(doc, "должность — сотрудник (1:N), категория скидки — клиент (1:N), клиент — заказ (1:N, необязательный со стороны заказа), сотрудник — заказ (1:N, необязательный для онлайн-продаж), фильм — сеанс (1:N), зал — сеанс (1:N), формат — сеанс (1:N), зал — место (1:N), категория места — место (1:N), сеанс — билет (1:N), место — билет (1:N), заказ — билет (1:N), заказ — платёж (1:N).")

    add_figure(doc, "diagram_er.png", "Рисунок 2 – ER-диаграмма сущностей и связей предметной области «Кинотеатр»", width_cm=16.0)

    # РАЗДЕЛ 4
    add_heading(doc, "4. ОПИСАНИЕ БАЗЫ ДАННЫХ", level=1, page_break=True)
    add_para(doc, "База данных cinema создаётся в PostgreSQL 15/16/17 в кодировке UTF-8 с ICU-локалью ru-RU, чтобы сортировка и поиск без учёта регистра корректно работали с русскими буквами как в Windows, так и в macOS/Linux. Имена таблиц и столбцов — английские, значения статусов хранятся по-русски. Скрипты развёртывания находятся в папке sql: init.sql пересоздаёт базу и вызывает 01_schema.sql, 02_functions.sql и 03_seed.sql.")

    add_heading(doc, "4.1. Домены и типы столбцов", level=2)
    add_para(doc, "Для повторяющихся ограничений созданы семь пользовательских доменов PostgreSQL. Домен гарантирует, что одно и то же правило (например, неотрицательность денежной суммы или формат российского телефона) проверяется одинаково во всех таблицах, где используется этот тип.")
    add_table(doc,
        ["Домен", "Базовый тип", "Ограничение CHECK", "Где применяется"],
        [
            ("domain_money", "NUMERIC(12,2)", "VALUE >= 0", "оклады, цены, надбавки, суммы заказов и билетов"),
            ("domain_positive_money", "NUMERIC(12,2)", "VALUE > 0", "сумма платежа payments.amount"),
            ("domain_discount_percent", "NUMERIC(5,2)", "VALUE BETWEEN 0 AND 100", "процент скидки discount_categories.percent"),
            ("domain_price_coefficient", "NUMERIC(6,3)", "VALUE > 0", "коэффициент seat_categories.price_coefficient"),
            ("domain_age_rating", "VARCHAR(4)", "IN ('0+','6+','12+','16+','18+')", "возрастной ценз фильмов movies.age_rating"),
            ("domain_phone_ru", "VARCHAR(20)", "регулярное выражение +7 XXX XXX-XX-XX", "телефоны сотрудников и клиентов"),
            ("domain_email", "VARCHAR(255)", "регулярное выражение e-mail", "clients.email"),
        ],
        widths=[4.0, 3.0, 5.0, 4.0], font_size=10)
    add_para(doc, "Остальные типы столбцов: SERIAL (суррогатный первичный ключ), INTEGER и SMALLINT (счётчики, годы, ряды и места), VARCHAR(n) (короткие строки и статусы), TEXT (описания и JSON аудита), DATE (календарная дата без часа), TIME (время сеанса без даты, для удобства построения расписания), TIMESTAMPTZ (метки времени продажи, удержания и прохода), BOOLEAN (признаки).")

    add_heading(doc, "4.2. Таблицы и столбцы", level=2)
    add_para(doc, "Ниже перечислены все 18 таблиц базы данных с указанием смысла столбцов, типов, ключей и ограничений.")
    for idx, (tname, rows) in enumerate(SCHEMA_TABLES, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(f"Таблица {tname}")
        r.bold = True
        r.font.size = Pt(12)
        add_table(doc, ["Столбец", "Смысл", "Тип", "Ключ", "Ограничения"], rows,
                  widths=[4.0, 3.4, 3.0, 2.6, 3.0], font_size=9.5)

    add_heading(doc, "4.3. Диаграмма базы данных", level=2)
    add_para(doc, "На рисунке 3 показаны физические таблицы базы cinema и связи между ними. Со стороны справочника стоит «1», со стороны зависимых записей — «N». Для защиты истории продаж почти все внешние ключи используют ON DELETE RESTRICT: база отклонит удаление фильма, зала, клиента или сотрудника, если на них есть ссылки. Каскадное удаление ON DELETE CASCADE оставлено только для строк составных связей movie_genres и order_items.")
    add_figure(doc, "diagram_db.png", "Рисунок 3 – Диаграмма таблиц базы данных cinema со связями", width_cm=16.0)

    add_heading(doc, "4.4. Хранимые процедуры, функции и триггеры", level=2)
    add_para(doc, "Часть правил невозможно выразить одним CHECK или UNIQUE, поскольку они требуют обращения к другим таблицам или пересчёта связанных строк. Для них в PostgreSQL написаны функции и процедуры на PL/pgSQL:")
    add_table(doc,
        ["Объект БД", "Тип", "Назначение"],
        [
            ("fn_check_session_rules / trg_sessions_rules", "функция + триггер", "Проверяет срок проката фильма, статус зала «работает», равенство end_time = start_time + длительность + 15 мин и отсутствие пересечений в зале."),
            ("fn_check_ticket_hall / trg_tickets_hall_check", "функция + триггер", "Запрещает продать билет на место из другого зала, нежели зал сеанса."),
            ("fn_check_client_discount / trg_clients_discount_doc", "функция + триггер", "Требует документ-основание для подтверждения льготы, если категория скидки имеет requires_document = TRUE."),
            ("fn_recalc_order_totals + триггеры на tickets и order_items", "функция + триггеры", "Автоматически пересчитывает total_gross, total_discount и total_net заказа после любого изменения билетов или строк бара."),
            ("fn_audit_log + триггеры на orders, sessions, payments, movies", "функция + триггеры", "Пишет в audit_log старые и новые значения строк (JSON), логин пользователя и время операции."),
            ("sp_create_paid_order", "процедура", "Транзакция продажи: блокировка сеанса и мест, проверка возраста и льготы, создание заказа, расчёт скидок, выпуск билетов и платежа."),
            ("sp_refund_ticket", "процедура", "Возврат билета: проверка правила 1 часа (или принудительно при отмене сеанса), статус «возвращён», платёж возврата, перерасчёт заказа."),
            ("sp_cancel_session", "процедура", "Отмена запланированного сеанса с автоматическим полным возвратом всех проданных билетов."),
            ("sp_admit_ticket", "процедура", "Проход контролёра: блокировка билета, проверка статуса «продан» и текущей даты сеанса, отметка «использован»."),
            ("sp_expire_unpaid_orders", "процедура", "Отмена просроченных заказов (удержание 15 минут) с блокировкой FOR UPDATE SKIP LOCKED."),
        ],
        widths=[5.2, 3.2, 7.6], font_size=10)

    add_heading(doc, "4.5. Транзакции и конкурентный доступ", level=2)
    add_para(doc, "Все многошаговые операции выполняются в явных транзакциях PostgreSQL (autocommit отключён в пуле соединений приложения). Уровень изоляции по умолчанию — READ COMMITTED; критичные строки блокируются через SELECT … FOR UPDATE, а двойная продажа дополнительно исключается на уровне индекса. При любом исключении приложение выполняет ROLLBACK, и ни одна промежуточная запись не сохраняется.")
    add_table(doc,
        ["Транзакция", "Шаги и защита от гонок"],
        [
            ("Т1. Продажа и оплата", "Блокировка строки sessions FOR UPDATE → проверка статуса и времени начала → проверка возраста клиента и льготы → создание заказа «создан» → цикл по местам: SELECT … FROM seats FOR UPDATE + вставка билета → частичный уникальный индекс uq_tickets_active_seat отсекает параллельную продажу → расчёт льготы и групповой скидки 5 % → запись платежа → статус заказа «оплачен», билетов «продан» → COMMIT."),
            ("Т2. Таймаут удержания", "Выборка просроченных заказов «создан» с FOR UPDATE SKIP LOCKED → билеты «удержан» переводятся в «возвращён», заказ — в «отменён», места освобождаются. SKIP LOCKED позволяет нескольким воркерам не обрабатывать один заказ дважды."),
            ("Т3. Возврат билета", "Блокировка tickets и sessions FOR UPDATE → проверка статуса и срока «до сеанса ≥ 1 ч» → билет «возвращён» → платёж «возврат» на сумму price_gross − discount_amount → перерасчёт сумм заказа → при возврате всех билетов заказ получает статус «возвращён»."),
            ("Т4. Отмена сеанса", "Блокировка сеанса FOR UPDATE → проверка статуса «запланирован» → статус «отменён» → вызов sp_refund_ticket с force=TRUE для каждого активного билета сеанса в одной транзакции."),
            ("Т5. Проход контролёра", "Поиск билета по коду FOR UPDATE → проверка статуса «продан» и даты сеанса → атомарное обновление в «использован» с entered_at = now(). Повторное сканирование отклоняется."),
            ("Т6. Расписание и аудит", "Создание/перенос сеанса проверяется триггером в той же транзакции; изменения сумм, статусов и цен фиксируются триггером аудита до COMMIT."),
        ],
        widths=[4.2, 11.8], font_size=10)

    add_heading(doc, "4.6. Индексы и план выполнения запроса", level=2)
    add_para(doc, "Первичные ключи и ограничения UNIQUE автоматически создают индексы B-tree. PostgreSQL не индексирует внешние ключи сам, поэтому для ускорения соединений и отчётов созданы дополнительные индексы:")
    add_bullet(doc, "uq_tickets_active_seat ON tickets (session_id, seat_id) WHERE status IN ('удержан', 'продан', 'использован') — частичный уникальный индекс: гарантирует отсутствие двойной продажи и позволяет продать место повторно после возврата.", bold_prefix="Уникальность активного места: ")
    add_bullet(doc, "idx_sessions_hall_date_time (hall_id, session_date, start_time), idx_sessions_movie_date (movie_id, session_date), частичный idx_sessions_upcoming (session_date, start_time) WHERE status IN ('запланирован', 'идёт'), idx_movies_rental (rental_start, rental_end).", bold_prefix="Расписание и репертуар: ")
    add_bullet(doc, "idx_tickets_session_status (session_id, status), частичный idx_tickets_eais_pending (eais_sent_at) WHERE eais_sent_at IS NULL AND status IN ('продан', 'использован').", bold_prefix="Загрузка залов и очередь ЕАИС: ")
    add_bullet(doc, "idx_orders_created_status (created_at DESC, status), idx_orders_client (client_id), idx_orders_employee (employee_id), idx_payments_order (order_id), idx_order_items_order (order_id), idx_order_items_product (product_id), idx_seats_hall (hall_id).", bold_prefix="Внешние ключи и суточные отчёты: ")
    add_bullet(doc, "idx_movies_title_trgm и idx_clients_fio_trgm (GIN, расширение pg_trgm) — ускоряют поиск по подстроке ILIKE '%…%' без учёта регистра.", bold_prefix="Поиск по подстроке: ")

    add_para(doc, "Проверка плана выполнения запроса поиска активного билета на пару «сеанс + место» подтверждает использование индекса вместо последовательного сканирования всей таблицы билетов:")
    add_code(doc, """EXPLAIN (ANALYZE, BUFFERS)
SELECT id, ticket_code, status FROM tickets
WHERE session_id = 6 AND seat_id = 12
  AND status IN ('удержан', 'продан', 'использован');

 Index Scan using uq_tickets_active_seat on tickets
   (cost=0.14..8.16 rows=1 width=208) (actual time=0.005..0.016 rows=0 loops=1)
   Index Cond: ((session_id = 6) AND (seat_id = 12))
   Buffers: shared hit=1
 Execution Time: 0.030 ms""")

    add_heading(doc, "4.7. Примеры запросов к базе", level=2)
    add_para(doc, "Сборка печатной формы билета соединяет восемь таблиц по внешним ключам. Название фильма, зала и категории места берутся из справочников, поэтому переименование зала не требует правки билетов:")
    add_code(doc, """SELECT t.ticket_code, m.title, m.age_rating, m.rental_certificate,
       h.name AS hall_name, s.session_date, s.start_time, f.name AS format_name,
       st.row_number, st.seat_number, sc.name AS seat_category,
       t.price_gross, t.discount_amount, (t.price_gross - t.discount_amount) AS total
FROM tickets t
JOIN sessions s ON s.id = t.session_id
JOIN movies m ON m.id = s.movie_id
JOIN halls h ON h.id = s.hall_id
JOIN formats f ON f.id = s.format_id
JOIN seats st ON st.id = t.seat_id
JOIN seat_categories sc ON sc.id = st.category_id
WHERE t.ticket_code = 'BK-ORD-20261219-001-1-A1B2C3D4';""")
    add_para(doc, "Отчёт о сборах и загрузке залов за период использует представления v_session_occupancy и v_eais_export. Время ожидания неоплаченных заказов и выборка ближайших сеансов на главной странице опираются на частичный индекс idx_sessions_upcoming.")

    # РАЗДЕЛ 5
    add_heading(doc, "5. ОПИСАНИЕ ПРИЛОЖЕНИЯ", level=1, page_break=True)
    add_para(doc, "Веб-приложение разработано на Python 3.13 с использованием Flask 3.1, драйвера psycopg 3 (с пулом соединений ConnectionPool) и шаблонизатора Jinja2. Интерфейс выполнен на HTML5, CSS3 и JavaScript без тяжёлых фреймворков. Приложение кроссплатформенно: одинаково запускается на Windows (MateBook) и macOS (MacBook), а база может быть поднята как локально установленным PostgreSQL, так и через Docker Compose.")

    add_heading(doc, "5.1. Экраны по всем таблицам", level=2)
    add_para(doc, "В интерфейсе представлены все 18 таблиц базы данных. Для каждой таблицы реализованы просмотр списка с пагинацией, добавление новой записи, изменение существующей и удаление. Поля внешних ключей заполняются через выпадающие списки, в которых отображается понятное название связанной записи (например, «Кассир (оклад 55 000 ₽)» или «Дюна: Часть вторая (2024, 12+)»), а в списках вместо сырых номеров показываются названия.")
    add_table(doc,
        ["Раздел меню", "Таблица БД", "Маршрут", "Операции"],
        [
            ("Должности", "positions", "/positions/", "список, добавить, изменить, удалить"),
            ("Сотрудники", "employees", "/employees/", "список, добавить, изменить, удалить"),
            ("Категории скидок", "discount_categories", "/discount_categories/", "список, добавить, изменить, удалить"),
            ("Клиенты", "clients", "/clients/", "список, поиск, добавить, изменить, удалить"),
            ("Жанры", "genres", "/genres/", "список, поиск, добавить, изменить, удалить"),
            ("Фильмы", "movies", "/movies/", "список, поиск, добавить, изменить, удалить"),
            ("Фильм — Жанр", "movie_genres", "/movie_genres/", "список, добавить, изменить, удалить (составной ключ)"),
            ("Форматы показа", "formats", "/formats/", "список, добавить, изменить, удалить"),
            ("Кинозалы", "halls", "/halls/", "список, добавить, изменить, удалить"),
            ("Категории мест", "seat_categories", "/seat_categories/", "список, добавить, изменить, удалить"),
            ("Места", "seats", "/seats/", "список, добавить, изменить, удалить"),
            ("Сеансы", "sessions", "/sessions/", "список, добавить, изменить, удалить, продать, отменить сеанс"),
            ("Заказы", "orders", "/orders/", "список, поиск, добавить, изменить, удалить"),
            ("Билеты", "tickets", "/tickets/", "список, поиск, добавить, изменить, удалить, возврат"),
            ("Товары бара", "bar_products", "/bar_products/", "список, поиск, добавить, изменить, удалить"),
            ("Строки заказа", "order_items", "/order_items/", "список, добавить, изменить, удалить"),
            ("Платежи", "payments", "/payments/", "список, добавить, изменить, удалить"),
            ("Журнал аудита", "audit_log", "/audit_log/", "список, поиск, добавить, изменить, удалить"),
        ],
        widths=[3.6, 3.6, 4.0, 4.8], font_size=10)

    add_figure(doc, "01_main.png", "Рисунок 4 – Главная страница приложения: выручка, ближайшие сеансы и загрузка залов")
    add_figure(doc, "02_afisha.png", "Рисунок 5 – Афиша и расписание сеансов")
    add_figure(doc, "03_seat_sale.png", "Рисунок 6 – Интерактивная схема зала и оформление заказа с выбором клиента и кассира")
    add_figure(doc, "04_movies_list.png", "Рисунок 7 – Список фильмов с кнопками изменения и удаления")
    add_figure(doc, "05_movie_edit.png", "Рисунок 8 – Форма редактирования фильма (выбор возрастного ограничения)")
    add_figure(doc, "06_employee_edit.png", "Рисунок 9 – Форма редактирования сотрудника: внешний ключ «Должность» выбирается по названию")
    add_figure(doc, "09_refund.png", "Рисунок 10 – Экран оформления возврата билета")
    add_figure(doc, "11_audit_log.png", "Рисунок 11 – Журнал аудита изменений, формируемый триггерами БД")

    add_heading(doc, "5.2. Ограничения в интерфейсе", level=2)
    add_para(doc, "Валидация выполняется прежде всего на стороне PostgreSQL: домены, CHECK, UNIQUE, внешние ключи, триггеры и хранимые процедуры. В приложении ошибки psycopg перехватываются, транзакция откатывается (ROLLBACK), а пользователь видит понятное сообщение с именем нарушенного ограничения и текстом ошибки БД. Введённые значения при этом остаются в форме, а в базе не появляется ни частично созданного заказа, ни «зависших» удержаний мест.")
    add_bullet(doc, "при попытке указать отрицательный оклад или цену база возвращает ошибку domain_money_check (рисунок 12);")
    add_bullet(doc, "при создании сеанса вне срока проката, в закрытом зале или с пересечением по времени срабатывает триггер trg_sessions_rules;")
    add_bullet(doc, "при продаже места, которое уже продано или удержано, срабатывает частичный уникальный индекс uq_tickets_active_seat;")
    add_bullet(doc, "при продаже билета 18+ несовершеннолетнему или возврате позже чем за час до сеанса хранимые процедуры возвращают исключение RAISE EXCEPTION;")
    add_bullet(doc, "при удалении фильма или зала, на которые есть ссылки, база отклоняет операцию по правилу ON DELETE RESTRICT.")

    add_figure(doc, "07_db_error.png", "Рисунок 12 – База отклонила запись с отрицательным окладом: данные не сохранены")
    add_figure(doc, "08_reports.png", "Рисунок 13 – Отчёты по сборам, каналам продаж, бару и загрузке залов")
    add_figure(doc, "08b_reports_eais_explain.png", "Рисунок 14 – Реестр билетов для ЕАИС и план EXPLAIN с использованием индекса")

    add_heading(doc, "5.3. Репозиторий", level=2)
    add_para(doc, "Исходный код приложения, SQL-скрипты, тесты, скриншоты и инструкция опубликованы на GitHub:")
    add_para(doc, "https://github.com/a1exxi/Database-project", indent=False)
    add_para(doc, "В корне репозитория находится README.md с тремя блоками: подключение к базе (хост localhost, порт 5432, база cinema, пользователь postgres, строка DATABASE_URL), создание таблиц (выполнение sql/init.sql командой psql или через docker compose) и запуск приложения (создание виртуального окружения, установка requirements.txt и запуск python run.py).")

    # ЗАКЛЮЧЕНИЕ
    add_heading(doc, "ЗАКЛЮЧЕНИЕ", level=1, page_break=True)
    add_para(doc, "В рамках работы спроектирована и реализована база данных PostgreSQL cinema для автоматизации учёта кинотеатра. Широкая строка исходного документа «Билет» разложена в 18 таблиц третьей нормальной формы: устранены многозначные атрибуты, частичные зависимости от составного ключа и транзитивные зависимости через справочники должностей, категорий скидок, категорий мест, залов и форматов показа. Построены ER-диаграмма предметной области с кардинальностью связей и физическая диаграмма таблиц.")
    add_para(doc, "На уровне СУБД реализованы семь доменов для повторяющихся ограничений, ограничения CHECK и UNIQUE, внешние ключи с защитой истории ON DELETE RESTRICT, пять хранимых процедур и пять триггеров для межтабличных правил, автоматического пересчёта сумм заказа и аудита. Описаны шесть транзакций, включая атомарную продажу с предоплатой, возврат, отмену сеанса и освобождение просроченных удержаний. Частичный уникальный индекс uq_tickets_active_seat гарантирует исключение двойной продажи места, что подтверждено планом EXPLAIN ANALYZE.")
    add_para(doc, "Веб-приложение на Flask предоставляет полный CRUD-интерфейс для всех 18 таблиц с выбором связанных записей по названию, интерактивную схему зала, экраны возврата и контроля прохода, а также отчёты по сборам, загрузке залов и реестру ЕАИС. Все ошибки базы данных корректно перехватываются, откатываются и отображаются пользователю. Проект протестирован автоматическими тестами и готов к запуску на Windows и macOS.")

    # ИСТОЧНИКИ
    add_heading(doc, "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", level=1)
    refs = [
        "Документация PostgreSQL 16: CREATE DOMAIN, CREATE TABLE, CREATE INDEX, PL/pgSQL — https://www.postgresql.org/docs/16/",
        "Документация PostgreSQL: явные блокировки и уровни изоляции транзакций — https://www.postgresql.org/docs/16/explicit-locking.html",
        "Документация Flask 3.1 — https://flask.palletsprojects.com/",
        "Документация драйвера psycopg 3 — https://www.psycopg.org/psycopg3/docs/",
        "Описание предметной области «Кинотеатр» (Алексеев И., Костылев Г.), дополненное разделами «Транзакции» и «Индексы».",
        "Федеральный закон от 22.08.1996 № 126-ФЗ «О государственной поддержке кинематографии Российской Федерации» (порядок передачи сведений в ЕАИС).",
        "Федеральный закон от 29.12.2006 № 436-ФЗ «О защите детей от информации, причиняющей вред их здоровью и развитию».",
        "Федеральный закон от 22.05.2003 № 54-ФЗ «О применении контрольно-кассовой техники».",
    ]
    for i, ref in enumerate(refs, 1):
        add_para(doc, f"{i}. {ref}", indent=False)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    doc.save(OUT_PATH)
    print("Report saved:", OUT_PATH)


if __name__ == "__main__":
    build()
