import os
import main


TEST_DB = "test_expenses.db"


def print_success(test_name):
    print(f"✅ {test_name} — успешно")


def print_error(test_name, error):
    print(f"❌ {test_name} — ошибка: {error}")


def run_tests():
    print("Запуск тестов проекта...\n")

    # Подключаем отдельную тестовую базу,
    # чтобы не портить настоящую базу expenses_clean.db
    main.DB_NAME = TEST_DB

    # Удаляем старую тестовую базу, если она была
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

    telegram_id = 123456789
    username = "test_user"

    # Тест 1. Создание таблиц
    try:
        main.create_tables()
        assert os.path.exists(TEST_DB)
        print_success("Создание базы данных и таблиц")
    except Exception as error:
        print_error("Создание базы данных и таблиц", error)

    # Тест 2. Добавление пользователя
    try:
        main.add_user(telegram_id, username)
        user_id = main.get_user_id(telegram_id)
        assert user_id is not None
        print_success("Добавление пользователя")
    except Exception as error:
        print_error("Добавление пользователя", error)

    # Тест 3. Добавление расхода
    try:
        result = main.add_expense(
            telegram_id=telegram_id,
            amount=350,
            category="еда",
            comment="обед"
        )
        assert result is True
        print_success("Добавление расхода")
    except Exception as error:
        print_error("Добавление расхода", error)

    # Тест 4. Получение последних расходов
    try:
        expenses = main.get_last_expenses(telegram_id)
        assert len(expenses) > 0
        assert expenses[0][0] == 350
        assert expenses[0][1] == "еда"
        assert expenses[0][2] == "обед"
        print_success("Получение списка последних расходов")
    except Exception as error:
        print_error("Получение списка последних расходов", error)

    # Тест 5. Подсчет суммы за месяц
    try:
        total = main.get_month_total(telegram_id)
        assert total == 350
        print_success("Подсчет суммы расходов за месяц")
    except Exception as error:
        print_error("Подсчет суммы расходов за месяц", error)

    # Тест 6. Добавление второго расхода
    try:
        result = main.add_expense(
            telegram_id=telegram_id,
            amount=120,
            category="транспорт",
            comment="автобус"
        )
        assert result is True

        total = main.get_month_total(telegram_id)
        assert total == 470

        print_success("Добавление второго расхода и пересчет суммы")
    except Exception as error:
        print_error("Добавление второго расхода и пересчет суммы", error)

    # Тест 7. Получение расходов по категориям
    try:
        categories = main.get_category_totals(telegram_id)

        assert len(categories) >= 2

        category_names = [category[0] for category in categories]

        assert "еда" in category_names
        assert "транспорт" in category_names

        print_success("Получение расходов по категориям")
    except Exception as error:
        print_error("Получение расходов по категориям", error)

    # Тест 8. Удаление последнего расхода
    try:
        result = main.delete_last_expense(telegram_id)
        assert result is True

        total = main.get_month_total(telegram_id)
        assert total == 350

        print_success("Удаление последнего расхода")
    except Exception as error:
        print_error("Удаление последнего расхода", error)

    print("\nТестирование завершено.")


run_tests()