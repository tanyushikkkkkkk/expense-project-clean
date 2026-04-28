import sqlite3
import webbrowser
from datetime import datetime


DB_NAME = "expenses_clean.db"
HTML_FILE = "dashboard.html"


def get_data():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*), COALESCE(SUM(amount), 0)
        FROM expenses
    """)
    count_expenses, total_amount = cursor.fetchone()

    cursor.execute("""
        SELECT category, COALESCE(SUM(amount), 0)
        FROM expenses
        GROUP BY category
        ORDER BY SUM(amount) DESC
    """)
    categories = cursor.fetchall()

    cursor.execute("""
        SELECT amount, category, comment, created_at
        FROM expenses
        ORDER BY id DESC
    """)
    expenses = cursor.fetchall()

    connection.close()

    return count_expenses, total_amount, categories, expenses


def create_dashboard():
    count_expenses, total_amount, categories, expenses = get_data()

    category_rows = ""
    for category, total in categories:
        category_rows += f"""
        <tr>
            <td>{category}</td>
            <td>{total} руб.</td>
        </tr>
        """

    expense_rows = ""
    for amount, category, comment, created_at in expenses:
        expense_rows += f"""
        <tr>
            <td>{created_at}</td>
            <td>{amount} руб.</td>
            <td>{category}</td>
            <td>{comment}</td>
        </tr>
        """

    html = f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Дашборд расходов</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background-color: #f4f6f8;
                margin: 0;
                padding: 30px;
                color: #222;
            }}

            h1 {{
                text-align: center;
                color: #2c3e50;
            }}

            .container {{
                max-width: 1000px;
                margin: 0 auto;
            }}

            .cards {{
                display: flex;
                gap: 20px;
                margin-bottom: 30px;
            }}

            .card {{
                flex: 1;
                background-color: white;
                padding: 25px;
                border-radius: 12px;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.08);
                text-align: center;
            }}

            .card h2 {{
                margin: 0;
                color: #3498db;
                font-size: 32px;
            }}

            .card p {{
                margin: 10px 0 0;
                color: #555;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                background-color: white;
                margin-bottom: 30px;
                border-radius: 12px;
                overflow: hidden;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.08);
            }}

            th {{
                background-color: #3498db;
                color: white;
                padding: 12px;
                text-align: left;
            }}

            td {{
                padding: 12px;
                border-bottom: 1px solid #ddd;
            }}

            tr:hover {{
                background-color: #f1f1f1;
            }}

            .section-title {{
                color: #2c3e50;
                margin-top: 30px;
            }}

            .footer {{
                text-align: center;
                color: #777;
                margin-top: 40px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Аналитический дашборд расходов</h1>

            <div class="cards">
                <div class="card">
                    <h2>{total_amount}</h2>
                    <p>Общая сумма расходов, руб.</p>
                </div>

                <div class="card">
                    <h2>{count_expenses}</h2>
                    <p>Количество добавленных расходов</p>
                </div>
            </div>

            <h2 class="section-title">Расходы по категориям</h2>
            <table>
                <tr>
                    <th>Категория</th>
                    <th>Сумма</th>
                </tr>
                {category_rows}
            </table>

            <h2 class="section-title">Список расходов</h2>
            <table>
                <tr>
                    <th>Дата и время</th>
                    <th>Сумма</th>
                    <th>Категория</th>
                    <th>Комментарий</th>
                </tr>
                {expense_rows}
            </table>

            <div class="footer">
                Дашборд сформирован: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
            </div>
        </div>
    </body>
    </html>
    """

    with open(HTML_FILE, "w", encoding="utf-8") as file:
        file.write(html)

    webbrowser.open(HTML_FILE)

    print("Дашборд создан и открыт в браузере.")


create_dashboard()