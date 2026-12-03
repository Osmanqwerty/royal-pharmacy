import psycopg2

from script19 import (
    ADMIN_PASSWORD,
    CATEGORIES,
    SCIENCE,
    TRADITIONAL,
    client_exists,
    connect_to_db,
    create_client_db,
    delete_client_db,
    find_medicines,
    get_history_rows,
    get_suppliers_rows,
    save_recommendation,
    short_tag,
)


def add_client(conn):
    name = ""
    while name == "":
        name = input("Введите имя клиента: ").strip()
    note = input("Введите контакт или заметку: ").strip()
    client_id = create_client_db(conn, name, note)
    print("Клиент сохранён. ID клиента:", client_id)
    return client_id, name


def remove_client(conn):
    raw_id = input("Введите ID клиента для удаления: ").strip()
    if not raw_id.isdigit():
        print("ID должен быть числом.")
        return None

    client_id = int(raw_id)
    if not client_exists(conn, client_id):
        print("Клиент с ID", client_id, "не найден.")
        return None

    password = input("Введите спец-пароль для подтверждения удаления: ").strip()
    if password != ADMIN_PASSWORD:
        print("Неверный пароль! Удаление отменено.")
        return None

    if delete_client_db(conn, client_id):
        print(f"Клиент с ID {client_id} и вся его история успешно удалены.")
        return client_id
    return None


def choose_categories():
    print()
    print("Выберите проблему со здоровьем:")
    for number, category in enumerate(CATEGORIES, start=1):
        print(f"{number}. {category}")

    text = input("Введите один или несколько номеров через запятую (например 1,4,7): ")
    chosen = []
    for part in text.replace(" ", "").split(","):
        if part.isdigit() and 1 <= int(part) <= len(CATEGORIES):
            category = CATEGORIES[int(part) - 1]
            if category not in chosen:
                chosen.append(category)
        elif part != "":
            print("Номер", part, "пропущен: такой категории нет.")
    return chosen


def choose_evidence():
    print()
    print("Какие препараты показать?")
    print("1. Все (с разделением на проверенные наукой и традиционные)")
    print("2. Только проверенные наукой")
    print("3. Только традиционные")
    choice = input("Ваш выбор: ").strip()
    if choice == "2":
        return SCIENCE
    if choice == "3":
        return TRADITIONAL
    return None


def print_medicines(rows):
    current_evidence = ""
    current_category = ""
    for med_id, name, category, description, evidence in rows:
        if evidence != current_evidence:
            print()
            print(f"##### {evidence.upper()} #####")
            current_evidence = evidence
            current_category = ""
        if category != current_category:
            print()
            print(f"=== {category} ===")
            current_category = category
        print(f"№{med_id} {name}")
        print(f"    {description}")


def make_recommendation(conn, client_id):
    categories = choose_categories()
    if not categories:
        print("Ничего не выбрано.")
        return

    evidence = choose_evidence()
    rows = find_medicines(conn, categories, evidence)
    if not rows:
        print("Препараты не найдены.")
        return

    print_medicines(rows)
    save_recommendation(conn, client_id, categories, rows)
    print()
    print("Рекомендации сохранены в базе данных для клиента с ID", client_id)
    print("Проверен наукой: есть клинические исследования, подтверждающие эффект.")
    print("Традиционный: основан на многолетнем применении, надёжных исследований мало.")
    print("Где искать препараты в Астане: пункт 3 главного меню.")


def show_history(conn):
    query = input("Введите ID или имя клиента: ").strip()
    if not query:
        print("Пустой запрос.")
        return

    raw_rows = get_history_rows(conn, query)
    if not raw_rows:
        print("История рекомендаций не найдена.")
        return

    current_recommendation = None
    for client_id, client_name, recommendation_id, date, number, name, _cat, evidence in raw_rows:
        if recommendation_id != current_recommendation:
            print()
            print(f"Клиент: {client_name} (ID {client_id})  |  {date}")
            current_recommendation = recommendation_id
        print(f"   №{number} {name} [{short_tag(evidence)}]")


def show_suppliers(conn):
    rows = get_suppliers_rows(conn)
    if not rows:
        print("Список поставщиков пуст.")
        return

    print()
    print("Поставщики и аптеки в Астане:")
    for supplier_id, name, supplier_type, address, notes in rows:
        print()
        print(f"{supplier_id}. {name} ({supplier_type})")
        print(f"   Адрес: {address}")
        if notes:
            print(f"   Примечание: {notes}")
    print()


def main():
    try:
        conn = connect_to_db()
    except psycopg2.Error as error:
        print("Не удалось подключиться к базе данных:")
        print(error)
        return

    print("=== Королевская Аптека Тайланд ===")
    client_id, client_name = add_client(conn)

    while True:
        print()
        print(f"Текущий клиент: {client_name} (ID {client_id})")
        print("1. Подобрать препараты по проблеме")
        print("2. Посмотреть историю рекомендаций по ID или имени клиента")
        print("3. Поставщики и аптеки в Астане")
        print("4. Добавить нового клиента")
        print("5. Удалить клиента по ID (требуется пароль)")
        print("0. Выход")
        choice = input("Ваш выбор: ").strip()

        try:
            if choice == "1":
                make_recommendation(conn, client_id)
            elif choice == "2":
                show_history(conn)
            elif choice == "3":
                show_suppliers(conn)
            elif choice == "4":
                client_id, client_name = add_client(conn)
            elif choice == "5":
                deleted_id = remove_client(conn)
                if deleted_id == client_id:
                    print("Текущий клиент удалён. Добавьте нового клиента:")
                    client_id, client_name = add_client(conn)
            elif choice == "0":
                break
            else:
                print("Неверный пункт меню.")
        except psycopg2.Error as error:
            conn.rollback()
            print("Ошибка базы данных:")
            print(error)

    conn.close()
    print("До свидания!")


if __name__ == "__main__":
    main()