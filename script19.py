import psycopg2

CATEGORIES = [
    "Мужское здоровье и либидо",
    "Женское здоровье",
    "Простуда, кашель, насморк",
    "Печень и ЖКТ",
    "Почки",
    "Бронхолегочная система",
    "Сердце и давление",
    "Память и мозг",
    "Лимфа и детокс",
    "Ингаляторы",
    "Суставы и спина",
    "Иммунитет и тонус",
]

SCIENCE = "Проверен наукой"
TRADITIONAL = "Традиционный"


def connect_to_db():
    return psycopg2.connect(
        dbname="royal_pharmacy_2",
        user="postgres",
        password="postgres",
        host="localhost",
        port=5432,
    )


def add_client(conn):
    name = ""
    while name == "":
        name = input("Введите имя клиента: ").strip()
    note = input("Введите контакт или заметку: ").strip()

    cur = conn.cursor()
    cur.execute(
        "INSERT INTO clients (full_name, phone_or_note) VALUES (%s, %s) RETURNING id",
        (name, note),
    )
    client_id = cur.fetchone()[0]
    conn.commit()
    cur.close()

    print("Клиент сохранён. ID клиента:", client_id)
    return client_id, name


def choose_categories():
    print()
    print("Выберите проблему со здоровьем:")
    for number, category in enumerate(CATEGORIES, start=1):
        print(str(number) + ". " + category)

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


def find_medicines(conn, categories, evidence):
    sql = (
        "SELECT id, name, category, description, evidence_type FROM medicines "
        "WHERE category = ANY(%s) "
    )
    params = [categories]
    if evidence is not None:
        sql = sql + "AND evidence_type = %s "
        params.append(evidence)
    sql = sql + "ORDER BY (evidence_type = 'Проверен наукой') DESC, category, id"

    cur = conn.cursor()
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    return rows


def short_tag(evidence):
    if evidence == SCIENCE:
        return "наука"
    return "традиц."


def print_medicines(rows):
    current_evidence = ""
    current_category = ""
    for med_id, name, category, description, evidence in rows:
        if evidence != current_evidence:
            print()
            print("##### " + evidence.upper() + " #####")
            current_evidence = evidence
            current_category = ""
        if category != current_category:
            print()
            print("=== " + category + " ===")
            current_category = category
        print("№" + str(med_id) + " " + name)
        print("    " + description)


def save_recommendation(conn, client_id, categories, rows):
    categories_text = ", ".join(categories)
    medicines_text = "; ".join(
        "№" + str(row[0]) + " " + row[1] + " [" + short_tag(row[4]) + "]" for row in rows
    )

    cur = conn.cursor()
    cur.execute(
        "INSERT INTO recommendations (client_id, selected_category, recommended_medicines) "
        "VALUES (%s, %s, %s) RETURNING id",
        (client_id, categories_text, medicines_text),
    )
    recommendation_id = cur.fetchone()[0]

    for row in rows:
        cur.execute(
            "INSERT INTO recommendation_items (recommendation_id, medicine_id) VALUES (%s, %s)",
            (recommendation_id, row[0]),
        )

    conn.commit()
    cur.close()


def make_recommendation(conn, client_id):
    categories = choose_categories()
    if len(categories) == 0:
        print("Ничего не выбрано.")
        return

    evidence = choose_evidence()
    rows = find_medicines(conn, categories, evidence)
    if len(rows) == 0:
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
    if query == "":
        print("Пустой запрос.")
        return

    sql = (
        "SELECT client_id, client_name, recommendation_id, recommendation_date, "
        "medicine_number, medicine_name, evidence_type FROM recommendation_history "
    )
    order = (
        "ORDER BY recommendation_id, (evidence_type = 'Проверен наукой') DESC, "
        "medicine_category, medicine_number"
    )

    cur = conn.cursor()
    if query.isdigit():
        cur.execute(sql + "WHERE client_id = %s " + order, (int(query),))
    else:
        cur.execute(sql + "WHERE client_name ILIKE %s " + order, ("%" + query + "%",))
    rows = cur.fetchall()
    cur.close()

    if len(rows) == 0:
        print("История рекомендаций не найдена.")
        return

    current_recommendation = None
    for client_id, client_name, recommendation_id, date, number, name, evidence in rows:
        if recommendation_id != current_recommendation:
            print()
            print("Клиент: " + client_name + " (ID " + str(client_id) + ")  |  " + date)
            current_recommendation = recommendation_id
        print("   №" + str(number) + " " + name + " [" + short_tag(evidence) + "]")


def show_suppliers(conn):
    cur = conn.cursor()
    cur.execute("SELECT id, name, supplier_type, address, notes FROM suppliers ORDER BY id")
    rows = cur.fetchall()
    cur.close()

    if len(rows) == 0:
        print("Список поставщиков пуст.")
        return

    print()
    print("Поставщики и аптеки в Астане:")
    for supplier_id, name, supplier_type, address, notes in rows:
        print()
        print(str(supplier_id) + ". " + name + " (" + supplier_type + ")")
        print("   Адрес: " + address)
        if notes:
            print("   Примечание: " + notes)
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
        print("Текущий клиент: " + client_name + " (ID " + str(client_id) + ")")
        print("1. Подобрать препараты по проблеме")
        print("2. Посмотреть историю рекомендаций по ID или имени клиента")
        print("3. Поставщики и аптеки в Астане")
        print("4. Добавить нового клиента")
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


main()