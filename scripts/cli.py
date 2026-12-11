import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import psycopg2

from app.config import CATEGORIES, SCIENCE_LABEL, TRADITIONAL_LABEL, settings
from app.db import connect_to_db
from app.services.exceptions import ServiceError
from app.services.pharmacy_service import PharmacyService


def add_client(service: PharmacyService) -> tuple[int, str]:
    name = ""
    while not name:
        name = input("Введите имя клиента: ").strip()
    note = input("Введите контакт или заметку: ").strip()
    client = service.create_client(name, note or None)
    print(f"Клиент сохранён. ID клиента: {client['id']}")
    return client["id"], client["full_name"]


def remove_client(service: PharmacyService) -> int | None:
    raw_id = input("Введите ID клиента для удаления: ").strip()
    if not raw_id.isdigit():
        print("ID должен быть числом.")
        return None

    client_id = int(raw_id)
    password = input("Введите спец-пароль для подтверждения удаления: ").strip()
    if password != settings.admin_password:
        print("Неверный пароль! Удаление отменено.")
        return None

    try:
        service.delete_client(client_id)
        print(f"Клиент с ID {client_id} и вся его история успешно удалены.")
        return client_id
    except ServiceError as exc:
        print(exc.message)
        return None


def choose_categories() -> list[str]:
    print("\nВыберите проблему со здоровьем:")
    for number, category in enumerate(CATEGORIES, start=1):
        print(f"{number}. {category}")

    text = input("Введите один или несколько номеров через запятую (например 1,4,7): ")
    chosen: list[str] = []
    for part in text.replace(" ", "").split(","):
        if part.isdigit() and 1 <= int(part) <= len(CATEGORIES):
            category = CATEGORIES[int(part) - 1]
            if category not in chosen:
                chosen.append(category)
        elif part != "":
            print(f"Номер {part} пропущен: такой категории нет.")
    return chosen


def choose_evidence() -> str | None:
    print("\nКакие препараты показать?")
    print("1. Все (с разделением на проверенные наукой и традиционные)")
    print("2. Только проверенные наукой")
    print("3. Только традиционные")
    choice = input("Ваш выбор: ").strip()
    if choice == "2":
        return SCIENCE_LABEL
    if choice == "3":
        return TRADITIONAL_LABEL
    return None


def print_medicines(medicines: list[dict]) -> None:
    current_evidence = ""
    current_category = ""
    for med in medicines:
        if med["evidence_type"] != current_evidence:
            print(f"\n##### {med['evidence_type'].upper()} #####")
            current_evidence = med["evidence_type"]
            current_category = ""
        if med["category"] != current_category:
            print(f"\n=== {med['category']} ===")
            current_category = med["category"]
        print(f"№{med['id']} {med['name']}")
        print(f"    {med['description']}")


def make_recommendation(service: PharmacyService, client_id: int) -> None:
    categories = choose_categories()
    if not categories:
        print("Ничего не выбрано.")
        return

    evidence = choose_evidence()
    try:
        result = service.create_recommendation(client_id, categories, evidence)
    except ServiceError as exc:
        print(exc.message)
        return

    print_medicines(result["medicines"])
    print(f"\nРекомендации сохранены в базе данных для клиента с ID {client_id}")
    print("Проверен наукой: есть клинические исследования, подтверждающие эффект.")
    print("Традиционный: основан на многолетнем применении, надёжных исследований мало.")
    print("Где искать препараты в Астане: пункт 3 главного меню.")


def show_history(service: PharmacyService) -> None:
    query = input("Введите ID или имя клиента: ").strip()
    try:
        items = service.get_history(query)
    except ServiceError as exc:
        print(exc.message)
        return

    if not items:
        print("История рекомендаций не найдена.")
        return

    current_recommendation = None
    for item in items:
        if item["recommendation_id"] != current_recommendation:
            print(
                f"\nКлиент: {item['client_name']} (ID {item['client_id']})  |  "
                f"{item['recommendation_date']}"
            )
            current_recommendation = item["recommendation_id"]
        print(f"   №{item['medicine_number']} {item['medicine_name']} [{item['tag']}]")


def show_suppliers(service: PharmacyService) -> None:
    suppliers = service.list_suppliers()
    if not suppliers:
        print("Список поставщиков пуст.")
        return

    print("\nПоставщики и аптеки в Астане:")
    for sup in suppliers:
        print(f"\n{sup['id']}. {sup['name']} ({sup['supplier_type']})")
        print(f"   Адрес: {sup['address']}")
        if sup["notes"]:
            print(f"   Примечание: {sup['notes']}")
    print()


def main() -> None:
    try:
        conn = connect_to_db()
    except psycopg2.Error as error:
        print("Не удалось подключиться к базе данных:")
        print(error)
        return

    service = PharmacyService(conn)
    print("=== Королевская Аптека Тайланд ===")
    client_id, client_name = add_client(service)

    while True:
        print(f"\nТекущий клиент: {client_name} (ID {client_id})")
        print("1. Подобрать препараты по проблеме")
        print("2. Посмотреть историю рекомендаций по ID или имени клиента")
        print("3. Поставщики и аптеки в Астане")
        print("4. Добавить нового клиента")
        print("5. Удалить клиента по ID (требуется пароль)")
        print("0. Выход")
        choice = input("Ваш выбор: ").strip()

        try:
            if choice == "1":
                make_recommendation(service, client_id)
            elif choice == "2":
                show_history(service)
            elif choice == "3":
                show_suppliers(service)
            elif choice == "4":
                client_id, client_name = add_client(service)
            elif choice == "5":
                deleted_id = remove_client(service)
                if deleted_id == client_id:
                    print("Текущий клиент удалён. Добавьте нового клиента:")
                    client_id, client_name = add_client(service)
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
