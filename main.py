import sqlite3
from datetime import datetime

import nest_asyncio
from aiogram import Bot, Dispatcher, executor, types


nest_asyncio.apply()


TOKEN = "8716071319:AAEoxgaDPiJrCP5VlK04cJgZHzzIV8hMZgc"

DB_NAME = "expenses_clean.db"

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)


# =========================
# БАЗА ДАННЫХ
# =========================

def create_tables():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER UNIQUE,
            username TEXT,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount REAL,
            category TEXT,
            comment TEXT,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            category TEXT,
            limit_amount REAL,
            month TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            month TEXT,
            total_amount REAL,
            created_at TEXT
        )
    """)

    connection.commit()
    connection.close()


def add_user(telegram_id, username):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO users (telegram_id, username, created_at)
        VALUES (?, ?, ?)
    """, (
        telegram_id,
        username,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    connection.commit()
    connection.close()


def get_user_id(telegram_id):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("SELECT id FROM users WHERE telegram_id = ?", (telegram_id,))
    user = cursor.fetchone()

    connection.close()

    if user is None:
        return None

    return user[0]


def add_expense(telegram_id, amount, category, comment):
    user_id = get_user_id(telegram_id)

    if user_id is None:
        return False

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO categories (name)
        VALUES (?)
    """, (category,))

    cursor.execute("""
        INSERT INTO expenses (user_id, amount, category, comment, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        user_id,
        amount,
        category,
        comment,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    connection.commit()
    connection.close()

    return True


def get_last_expenses(telegram_id, limit=10):
    user_id = get_user_id(telegram_id)

    if user_id is None:
        return []

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT amount, category, comment, created_at
        FROM expenses
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT ?
    """, (user_id, limit))

    expenses = cursor.fetchall()
    connection.close()

    return expenses


def get_month_total(telegram_id):
    user_id = get_user_id(telegram_id)

    if user_id is None:
        return 0

    current_month = datetime.now().strftime("%Y-%m")

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT SUM(amount)
        FROM expenses
        WHERE user_id = ? AND created_at LIKE ?
    """, (user_id, current_month + "%"))

    result = cursor.fetchone()[0]
    connection.close()

    if result is None:
        return 0

    return result


def get_category_totals(telegram_id):
    user_id = get_user_id(telegram_id)

    if user_id is None:
        return []

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        WHERE user_id = ?
        GROUP BY category
        ORDER BY SUM(amount) DESC
    """, (user_id,))

    result = cursor.fetchall()
    connection.close()

    return result


def delete_last_expense(telegram_id):
    user_id = get_user_id(telegram_id)

    if user_id is None:
        return False

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM expenses
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (user_id,))

    expense = cursor.fetchone()

    if expense is None:
        connection.close()
        return False

    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense[0],))

    connection.commit()
    connection.close()

    return True


# =========================
# БЮДЖЕТЫ
# =========================

def set_budget(telegram_id, category, limit_amount):
    user_id = get_user_id(telegram_id)

    if user_id is None:
        return False

    current_month = datetime.now().strftime("%Y-%m")

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM budgets
        WHERE user_id = ? AND category = ? AND month = ?
    """, (user_id, category, current_month))

    cursor.execute("""
        INSERT INTO budgets (user_id, category, limit_amount, month)
        VALUES (?, ?, ?, ?)
    """, (user_id, category, limit_amount, current_month))

    connection.commit()
    connection.close()

    return True


def get_budgets(telegram_id):
    user_id = get_user_id(telegram_id)

    if user_id is None:
        return []

    current_month = datetime.now().strftime("%Y-%m")

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT category, limit_amount, month
        FROM budgets
        WHERE user_id = ? AND month = ?
        ORDER BY category
    """, (user_id, current_month))

    budgets = cursor.fetchall()
    connection.close()

    return budgets


def get_category_month_total(telegram_id, category):
    user_id = get_user_id(telegram_id)

    if user_id is None:
        return 0

    current_month = datetime.now().strftime("%Y-%m")

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT SUM(amount)
        FROM expenses
        WHERE user_id = ? AND category = ? AND created_at LIKE ?
    """, (user_id, category, current_month + "%"))

    result = cursor.fetchone()[0]
    connection.close()

    if result is None:
        return 0

    return result


def get_budget_for_category(telegram_id, category):
    user_id = get_user_id(telegram_id)

    if user_id is None:
        return None

    current_month = datetime.now().strftime("%Y-%m")

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT limit_amount
        FROM budgets
        WHERE user_id = ? AND category = ? AND month = ?
    """, (user_id, category, current_month))

    result = cursor.fetchone()
    connection.close()

    if result is None:
        return None

    return result[0]


# =========================
# ОТЧЕТЫ
# =========================

def make_report(telegram_id):
    user_id = get_user_id(telegram_id)

    if user_id is None:
        return False

    current_month = datetime.now().strftime("%Y-%m")
    total_amount = get_month_total(telegram_id)

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO reports (user_id, month, total_amount, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        user_id,
        current_month,
        total_amount,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    connection.commit()
    connection.close()

    return True


def get_reports(telegram_id):
    user_id = get_user_id(telegram_id)

    if user_id is None:
        return []

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT month, total_amount, created_at
        FROM reports
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))

    reports = cursor.fetchall()
    connection.close()

    return reports


# =========================
# КОМАНДЫ БОТА
# =========================

@dp.message_handler(commands=["start"])
async def start_command(message: types.Message):
    add_user(message.from_user.id, message.from_user.username)

    await message.answer(
        "Привет! Я бот для учета личных расходов.\n\n"
        "Команды:\n"
        "/help — инструкция\n"
        "/add — как добавить расход\n"
        "/list — последние расходы\n"
        "/month — сумма расходов за месяц\n"
        "/categories — расходы по категориям\n"
        "/budget — установить лимит по категории\n"
        "/budget_list — посмотреть лимиты\n"
        "/make_report — сохранить отчет за месяц\n"
        "/reports — посмотреть сохраненные отчеты\n"
        "/delete_last — удалить последний расход"
    )


@dp.message_handler(commands=["help"])
async def help_command(message: types.Message):
    await message.answer(
        "Инструкция:\n\n"
        "Добавить расход:\n"
        "/expense сумма категория комментарий\n\n"
        "Примеры:\n"
        "/expense 350 еда обед\n"
        "/expense 120 транспорт автобус\n\n"
        "Установить лимит по категории:\n"
        "/budget категория сумма\n\n"
        "Пример:\n"
        "/budget еда 5000\n\n"
        "Другие команды:\n"
        "/list — последние расходы\n"
        "/month — сумма расходов за месяц\n"
        "/categories — расходы по категориям\n"
        "/budget_list — список лимитов\n"
        "/make_report — сохранить отчет\n"
        "/reports — сохраненные отчеты"
    )


@dp.message_handler(commands=["add"])
async def add_help_command(message: types.Message):
    await message.answer(
        "Добавление расхода выполняется так:\n\n"
        "/expense сумма категория комментарий\n\n"
        "Пример:\n"
        "/expense 350 еда обед\n\n"
        "350 — сумма расхода\n"
        "еда — категория\n"
        "обед — комментарий"
    )


@dp.message_handler(commands=["expense"])
async def expense_command(message: types.Message):
    text = message.text.split(maxsplit=3)

    if len(text) < 4:
        await message.answer(
            "Не хватает данных для добавления расхода.\n\n"
            "Напиши так:\n"
            "/expense сумма категория комментарий\n\n"
            "Например:\n"
            "/expense 350 еда обед"
        )
        return

    try:
        amount = float(text[1])
    except ValueError:
        await message.answer(
            "Сумма должна быть числом.\n\n"
            "Правильный пример:\n"
            "/expense 350 еда обед"
        )
        return

    category = text[2]
    comment = text[3]

    success = add_expense(message.from_user.id, amount, category, comment)

    if success:
        answer = (
            "Расход успешно добавлен ✅\n\n"
            f"Сумма: {amount} руб.\n"
            f"Категория: {category}\n"
            f"Комментарий: {comment}"
        )

        budget = get_budget_for_category(message.from_user.id, category)

        if budget is not None:
            category_total = get_category_month_total(message.from_user.id, category)

            answer += (
                f"\n\nЛимит по категории «{category}»: {budget} руб.\n"
                f"Потрачено в этом месяце: {category_total} руб."
            )

            if category_total > budget:
                answer += "\n\n⚠️ Лимит по этой категории превышен."

        await message.answer(answer)
    else:
        await message.answer("Сначала напиши /start, чтобы бот зарегистрировал тебя.")


@dp.message_handler(commands=["list"])
async def list_command(message: types.Message):
    expenses = get_last_expenses(message.from_user.id)

    if len(expenses) == 0:
        await message.answer("Расходов пока нет.")
        return

    answer = "Последние расходы:\n\n"

    for amount, category, comment, created_at in expenses:
        answer += f"{created_at}\n{amount} руб. | {category} | {comment}\n\n"

    await message.answer(answer)


@dp.message_handler(commands=["month"])
async def month_command(message: types.Message):
    total = get_month_total(message.from_user.id)
    await message.answer(f"За этот месяц потрачено: {total} руб.")


@dp.message_handler(commands=["categories"])
async def categories_command(message: types.Message):
    categories = get_category_totals(message.from_user.id)

    if len(categories) == 0:
        await message.answer("Расходов по категориям пока нет.")
        return

    answer = "Расходы по категориям:\n\n"

    for name, total in categories:
        answer += f"{name}: {total} руб.\n"

    await message.answer(answer)


@dp.message_handler(commands=["budget"])
async def budget_command(message: types.Message):
    text = message.text.split(maxsplit=2)

    if len(text) < 3:
        await message.answer(
            "Чтобы установить лимит, напиши так:\n\n"
            "/budget категория сумма\n\n"
            "Например:\n"
            "/budget еда 5000"
        )
        return

    category = text[1]

    try:
        limit_amount = float(text[2])
    except ValueError:
        await message.answer(
            "Сумма лимита должна быть числом.\n\n"
            "Например:\n"
            "/budget еда 5000"
        )
        return

    success = set_budget(message.from_user.id, category, limit_amount)

    if success:
        await message.answer(
            "Лимит успешно установлен ✅\n\n"
            f"Категория: {category}\n"
            f"Лимит: {limit_amount} руб."
        )
    else:
        await message.answer("Сначала напиши /start, чтобы бот зарегистрировал тебя.")


@dp.message_handler(commands=["budget_list"])
async def budget_list_command(message: types.Message):
    budgets = get_budgets(message.from_user.id)

    if len(budgets) == 0:
        await message.answer("Лимиты бюджета пока не установлены.")
        return

    answer = "Лимиты бюджета за текущий месяц:\n\n"

    for category, limit_amount, month in budgets:
        spent = get_category_month_total(message.from_user.id, category)
        answer += (
            f"{category}: лимит {limit_amount} руб., "
            f"потрачено {spent} руб. за {month}\n"
        )

    await message.answer(answer)


@dp.message_handler(commands=["make_report"])
async def make_report_command(message: types.Message):
    success = make_report(message.from_user.id)

    if success:
        total = get_month_total(message.from_user.id)
        await message.answer(
            "Отчет за текущий месяц сохранен ✅\n\n"
            f"Общая сумма расходов: {total} руб."
        )
    else:
        await message.answer("Сначала напиши /start, чтобы бот зарегистрировал тебя.")


@dp.message_handler(commands=["reports"])
async def reports_command(message: types.Message):
    reports = get_reports(message.from_user.id)

    if len(reports) == 0:
        await message.answer("Сохраненных отчетов пока нет.")
        return

    answer = "Сохраненные отчеты:\n\n"

    for month, total_amount, created_at in reports:
        answer += (
            f"Месяц: {month}\n"
            f"Сумма: {total_amount} руб.\n"
            f"Создан: {created_at}\n\n"
        )

    await message.answer(answer)


@dp.message_handler(commands=["delete_last"])
async def delete_last_command(message: types.Message):
    success = delete_last_expense(message.from_user.id)

    if success:
        await message.answer("Последний расход удален ✅")
    else:
        await message.answer("Удалять нечего. Расходов пока нет.")


@dp.message_handler()
async def unknown_command(message: types.Message):
    await message.answer(
        "Я не понял сообщение.\n\n"
        "Напиши /help, чтобы посмотреть инструкцию."
    )


# =========================
# ЗАПУСК
# =========================

if __name__ == "__main__":
    create_tables()
    print("Бот работает. Теперь напиши ему /start в Telegram.")
    executor.start_polling(dp, skip_updates=True)