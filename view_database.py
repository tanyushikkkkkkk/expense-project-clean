import sqlite3
import webbrowser


DB_NAME = "expenses_clean.db"
HTML_FILE = "database_tables.html"


def get_table_data(table_name):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute(f"PRAGMA table_info({table_name})")
    columns_info = cursor.fetchall()
    columns = [column[1] for column in columns_info]

    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()

    connection.close()

    return columns, rows


def create_table_html(table_name, title):
    columns, rows = get_table_data(table_name)

    header_html = ""
    for column in columns:
        header_html += f"<th>{column}</th>"

    rows_html = ""

    if len(rows) == 0:
        rows_html = f"""
        <tr>
            <td colspan="{len(columns)}">В таблице пока нет данных</td>
        </tr>
        """
    else:
        for row in rows:
            rows_html += "<tr>"
            for value in row:
                rows_html += f"<td>{value}</td>"
            rows_html += "</tr>"

    return f"""
    <h2>{title}</h2>
    <table>
        <tr>
            {header_html}
        </tr>
        {rows_html}
    </table>
    """


def create_database_page():
    users_table = create_table_html("users", "Таблица users — пользователи")
    categories_table = create_table_html("categories", "Таблица categories — категории")
    expenses_table = create_table_html("expenses", "Таблица expenses — расходы")
    budgets_table = create_table_html("budgets", "Таблица budgets — бюджеты")
    reports_table = create_table_html("reports", "Таблица reports — отчеты")

    html = f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Таблицы базы данных</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background-color: #f4f6f8;
                margin: 0;
                padding: 30px;
                color: #222;
            }}

            .container {{
                max-width: 1200px;
                margin: 0 auto;
            }}

            h1 {{
                text-align: center;
                color: #2c3e50;
                margin-bottom: 30px;
            }}

            h2 {{
                margin-top: 35px;
                color: #2c3e50;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                background-color: white;
                margin-bottom: 25px;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.08);
                border-radius: 10px;
                overflow: hidden;
            }}

            th {{
                background-color: #3498db;
                color: white;
                padding: 12px;
                text-align: left;
            }}

            td {{
                padding: 10px;
                border-bottom: 1px solid #ddd;
            }}

            tr:hover {{
                background-color: #f1f1f1;
            }}

            .note {{
                background-color: white;
                padding: 15px;
                border-radius: 10px;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.08);
                margin-bottom: 20px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Таблицы базы данных SQLite</h1>

            <div class="note">
                В проекте используется база данных <b>expenses_clean.db</b>.
                Ниже представлены таблицы, созданные в базе данных проекта.
            </div>

            {users_table}
            {categories_table}
            {expenses_table}
            {budgets_table}
            {reports_table}
        </div>
    </body>
    </html>
    """

    with open(HTML_FILE, "w", encoding="utf-8") as file:
        file.write(html)

    webbrowser.open(HTML_FILE)

    print("Страница с таблицами базы данных создана и открыта в браузере.")


create_database_page()