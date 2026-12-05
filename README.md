# AlfaCRM → Google Sheets: lead export

A Python script I wrote in August 2024 for the sales team of an online school.
The team needed every lead from AlfaCRM (active and archived) in one Google Sheet
to build pivot reports. Before that they exported leads by hand.

## What it does

1. Logs in to the AlfaCRM API (`/v2api/auth/login`).
2. Pages through `customer/index` twice: active leads and archived ones (`removed=2`).
3. Flattens each lead into a row and turns numeric ids (manager, lead source,
   pipeline, stage, colour) into readable names with pandas.
4. Clears the sheet and writes the fresh table through the Google Sheets API
   (service account).

The script was packed into an `.exe` with PyInstaller so managers could run it with a double click.
Later, on the team's request, I added more columns (notes, class, subject, colour, date added)
and fixed a bug where the sheet range was too small for all leads.

## How to run

```bash
pip install -r requirements.txt
export ALFACRM_HOST=yourschool.s20.online
export ALFACRM_EMAIL=you@example.com
export ALFACRM_API_KEY=...
export SHEET_ID=...
export GOOGLE_CREDENTIALS=credentials.json   # service account key, share the sheet with it
python alfacrm_to_sheets.py
```

## Notes

- AlfaCRM gives stages, sources and managers as ids. I matched ids to names
  by hand from the CRM, so the dictionaries at the top of the file are only examples:
  fill them with the values from your own CRM.
- This copy is cleaned for publication: no keys, no school address, no staff names.
  The repeated export block from the original was folded into one function.

---

# AlfaCRM → Google Таблицы: выгрузка лидов

Скрипт на Python, который я написала в августе 2024 для отдела продаж онлайн-школы.
Он забирает всех лидов из AlfaCRM (активных и архивных), переводит id менеджеров,
источников, воронок и этапов в названия и перезаписывает Google Таблицу,
по которой отдел строил сводные отчёты. Собирался в .exe для запуска двойным щелчком.
Ключи, адрес школы и имена сотрудников из этой версии убраны.
