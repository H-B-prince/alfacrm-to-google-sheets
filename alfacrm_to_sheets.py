"""
AlfaCRM -> Google Sheets: выгрузка лидов (активных и архивных) в таблицу.

Написано в августе 2024 для онлайн-школы: отдел продаж строил по таблице
сводные отчёты. Скрипт забирает всех лидов через API AlfaCRM, переводит
числовые id (менеджер, источник, воронка, этап) в понятные названия
и полностью перезаписывает лист Google Таблицы. Собирался в .exe
(PyInstaller), чтобы менеджеры запускали его двойным щелчком.

Версия для портфолио: ключи, адрес CRM, id таблицы и имена сотрудников
убраны, повторяющийся блок выгрузки вынесен в функцию.

Настройка через переменные окружения:
    ALFACRM_HOST, ALFACRM_EMAIL, ALFACRM_API_KEY, SHEET_ID
    GOOGLE_CREDENTIALS (путь к json сервисного аккаунта)
"""
import os

import pandas as pd
import requests
from google.oauth2 import service_account
from googleapiclient.discovery import build

HOST = os.environ["ALFACRM_HOST"]          # например school.s20.online
EMAIL = os.environ["ALFACRM_EMAIL"]
API_KEY = os.environ["ALFACRM_API_KEY"]
SHEET_ID = os.environ["SHEET_ID"]
CREDENTIALS_FILE = os.environ.get("GOOGLE_CREDENTIALS", "credentials.json")

# Справочники: в CRM эти поля хранятся числами. Здесь только примеры,
# реальные значения берутся из настроек конкретной CRM.
MANAGERS = {"101": "Менеджер 1", "102": "Менеджер 2"}
SOURCES = {"41": "Сайт", "46": "Телемаркетинг", "57": "Telegram", "48": "Мастер-класс"}
PIPELINES = {1: "Основная", 7: "МК: 1 линия", 9: "МК: Retention"}
STAGES = {136: "Новые лиды", 51: "Записан на МК", 53: "Не посетил МК",
          52: "Продажа после МК", 97: "Связаться позже"}
COLORS = {"#00aa00": "Зелёный", "#ea394c": "Красный", "#ffff00": "Жёлтый"}


def login():
    r = requests.post(f"https://{HOST}/v2api/auth/login",
                      json={"email": EMAIL, "api_key": API_KEY})
    if r.status_code != 200:
        raise Exception(f"Ошибка авторизации: {r.json().get('message')}")
    print("Авторизация успешна. Токен получен.")
    return {"X-ALFACRM-TOKEN": r.json()["token"], "Content-Type": "application/json"}


def fetch_leads(headers, removed):
    """removed=0 - активные, removed=2 - архив (отказники)."""
    url = f"https://{HOST}/v2api/1/customer/index"
    body = {"is_study": 0, "lead_status_ids": 0, "page": 0, "removed": removed}
    items = []
    while True:
        r = requests.post(url, headers=headers, json=body)
        if r.status_code != 200:
            print(f"Ошибка запроса на странице {body['page']}: {r.status_code}")
            break
        data = r.json()
        items.extend(data["items"])
        if not data["items"] or len(items) >= data["total"]:
            break
        body["page"] += 1
    return items


def flatten(lead, archived):
    return {
        "id": lead["id"],
        "ФИО": lead["name"],
        "Ответственный": str(lead["assigned_id"]),
        "Телефон": ", ".join(lead["phone"]),
        "Email": ", ".join(lead["email"]),
        "Этап воронки": lead["lead_status_id"],
        "Предметы": lead["custom_predmety"],
        "Источник": str(lead["lead_source_id"]),
        "Воронка продаж": lead["pipeline_id"],
        "Примечание": lead["note"],
        "Добавлен": lead["b_date"],
        "Класс": lead["custom_klass"],
        "Цвет": lead["color"],
        "Архивный?": archived,
    }


def upload(df):
    creds = service_account.Credentials.from_service_account_file(
        CREDENTIALS_FILE, scopes=["https://www.googleapis.com/auth/spreadsheets"])
    sheets = build("sheets", "v4", credentials=creds).spreadsheets()
    sheets.values().clear(spreadsheetId=SHEET_ID, range="A:Z").execute()
    values = [df.columns.tolist()] + df.astype(str).values.tolist()
    sheets.values().update(spreadsheetId=SHEET_ID, range="A:Z",
                           valueInputOption="RAW", body={"values": values}).execute()


def main():
    headers = login()
    print("Выгрузка данных....")
    rows = [flatten(x, 0) for x in fetch_leads(headers, removed=0)]
    rows += [flatten(x, 1) for x in fetch_leads(headers, removed=2)]

    df = pd.DataFrame(rows)
    df["Ответственный"] = df["Ответственный"].replace(MANAGERS)
    df["Источник"] = df["Источник"].replace(SOURCES)
    df["Воронка продаж"] = df["Воронка продаж"].replace(PIPELINES)
    df["Этап воронки"] = df["Этап воронки"].replace(STAGES)
    df["Цвет"] = df["Цвет"].replace(COLORS)

    upload(df)
    print(f"Готово: {len(df)} строк выгружено в таблицу.")
    input("Нажмите ENTER для выхода из приложения.")


if __name__ == "__main__":
    main()
