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


def connect_to_db():
    return psycopg2.connect(
        dbname="royal_pharmacy",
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


def find_medicines(conn, categories):
    cur = conn.cursor()
    cur.execute(
        "SELECT id, name, category, description FROM medicines "
        "WHERE category = ANY(%s) ORDER BY category, id",
        (categories,),
    )
    rows = cur.fetchall()
    cur.close()
    return rows


def print_medicines(rows):
    current_category = ""
    for med_id, name, category, description in rows:
        if category != current_category:
            print()
            print("=== " + category + " ===")
            current_category = category
        print("№" + str(med_id) + " " + name)
        print("    " + description)


def save_recommendation(conn, client_id, categories, rows):
    categories_text = ", ".join(categories)
    medicines_text = "; ".join("№" + str(row[0]) + " " + row[1] for row in rows)

    cur = conn.cursor()
    cur.execute(
        "INSERT INTO recommendations (client_id, selected_category, recommended_medicines) "
        "VALUES (%s, %s, %s)",
        (client_id, categories_text, medicines_text),
    )
    conn.commit()
    cur.close()


def make_recommendation(conn, client_id):
    categories = choose_categories()
    if len(categories) == 0:
        print("Ничего не выбрано.")
        return

    rows = find_medicines(conn, categories)
    if len(rows) == 0:
        print("Препараты не найдены.")
        return

    print_medicines(rows)
    save_recommendation(conn, client_id, categories, rows)
    print()
    print("Рекомендации сохранены в базе данных для клиента с ID", client_id)


def show_history(conn):
    query = input("Введите ID или имя клиента: ").strip()
    if query == "":
        print("Пустой запрос.")
        return

    sql = (
        "SELECT c.id, c.full_name, r.selected_category, r.recommended_medicines, r.created_at "
        "FROM recommendations r JOIN clients c ON c.id = r.client_id "
    )

    cur = conn.cursor()
    if query.isdigit():
        cur.execute(sql + "WHERE c.id = %s ORDER BY r.created_at", (int(query),))
    else:
        cur.execute(sql + "WHERE c.full_name ILIKE %s ORDER BY r.created_at", ("%" + query + "%",))
    rows = cur.fetchall()
    cur.close()

    if len(rows) == 0:
        print("История рекомендаций не найдена.")
        return

    for client_id, full_name, categories, medicines, created_at in rows:
        print()
        print("Клиент: " + full_name + " (ID " + str(client_id) + ")")
        print("Дата: " + created_at.strftime("%d.%m.%Y %H:%M"))
        print("Категории: " + categories)
        print("Препараты: " + medicines)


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
        print("3. Добавить нового клиента")
        print("0. Выход")
        choice = input("Ваш выбор: ").strip()

        try:
            if choice == "1":
                make_recommendation(conn, client_id)
            elif choice == "2":
                show_history(conn)
            elif choice == "3":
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