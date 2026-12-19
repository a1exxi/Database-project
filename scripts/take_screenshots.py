"""Снятие скриншотов работающего приложения для отчёта (Playwright + Chrome)."""
import os
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

BASE = os.getenv("APP_URL", "http://127.0.0.1:5000")
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "screenshots")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)

        shots = [
            ("01_main.png", "/", 700),
            ("02_afisha.png", "/afisha", 700),
            ("04_movies_list.png", "/movies/", 500),
            ("05_movie_edit.png", "/movies/1/edit", 500),
            ("06_employee_edit.png", "/employees/3/edit", 500),
            ("08_reports.png", "/reports", 700),
            ("10_tickets_list.png", "/tickets/", 500),
            ("11_audit_log.png", "/audit_log/", 500),
            ("12_discounts_list.png", "/discount_categories/", 500),
            ("13_seat_categories.png", "/seat_categories/", 500),
            ("14_clients_list.png", "/clients/", 500),
        ]
        for filename, url, wait in shots:
            page.goto(BASE + url, wait_until="domcontentloaded")
            page.wait_for_timeout(wait)
            page.screenshot(path=os.path.join(OUT_DIR, filename), full_page=False)
            print("Saved", filename)

        # Схема зала с выбранными местами (ближайший сеанс из БД)
        import sys
        sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
        from app.db import fetch_one
        next_session = fetch_one("""
            SELECT s.id FROM sessions s
            WHERE (s.session_date + s.start_time) > now() AND s.status = 'запланирован'
            ORDER BY s.session_date, s.start_time LIMIT 1
        """)
        page.goto(BASE + f"/sessions/{next_session['id']}/sale", wait_until="domcontentloaded")
        page.wait_for_timeout(500)
        free = page.locator(".seat:not(:disabled)")
        if free.count() >= 3:
            free.nth(0).click()
            free.nth(1).click()
            free.nth(2).click()
        page.select_option("#client_id", "1")
        page.wait_for_timeout(300)
        page.screenshot(path=os.path.join(OUT_DIR, "03_seat_sale.png"), full_page=False)
        print("Saved 03_seat_sale.png")

        # Ошибка БД в интерфейсе: отрицательный оклад должности
        page.goto(BASE + "/positions/new", wait_until="domcontentloaded")
        page.fill("input[name='name']", "Стажёр")
        page.fill("input[name='salary']", "-1000")
        page.click("button[type='submit']")
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(OUT_DIR, "07_db_error.png"), full_page=False)
        print("Saved 07_db_error.png")

        # Возврат билета (откроем первый доступный)
        page.goto(BASE + "/refund", wait_until="domcontentloaded")
        page.wait_for_timeout(300)
        first_chip = page.locator(".code-chip").first
        if first_chip.count():
            first_chip.click()
            page.wait_for_load_state("domcontentloaded")
            page.wait_for_timeout(300)
        page.screenshot(path=os.path.join(OUT_DIR, "09_refund.png"), full_page=False)
        print("Saved 09_refund.png")

        browser.close()


if __name__ == "__main__":
    main()
