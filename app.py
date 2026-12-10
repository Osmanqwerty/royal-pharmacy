import sys
from typing import Any

import requests
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QIntValidator
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

API_BASE_URL = "http://127.0.0.1:8000"
EVIDENCE_SCIENCE = "Проверен наукой"
EVIDENCE_TRADITIONAL = "Традиционный"

APP_STYLESHEET = """
QWidget {
    background-color: #f5f6f8;
    color: #1f2937;
    font-family: "Segoe UI", "Noto Sans", "DejaVu Sans", sans-serif;
    font-size: 13px;
}

QMainWindow, QDialog {
    background-color: #f5f6f8;
}

QGroupBox {
    background-color: #ffffff;
    border: 1px solid #d0d5dd;
    border-radius: 4px;
    margin-top: 10px;
    padding: 14px 12px 12px 12px;
    font-weight: 600;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 10px;
    padding: 0 4px;
    background-color: #ffffff;
    color: #1f2937;
}

QFrame#statusBar {
    background-color: #ffffff;
    border: 1px solid #d0d5dd;
    border-radius: 4px;
}

QTabWidget::pane {
    border: 1px solid #d0d5dd;
    background-color: #ffffff;
    border-radius: 4px;
    top: -1px;
}

QTabBar::tab {
    background-color: #e9ecf0;
    color: #374151;
    border: 1px solid #d0d5dd;
    border-bottom: none;
    padding: 7px 16px;
    margin-right: 2px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}

QTabBar::tab:selected {
    background-color: #ffffff;
    color: #111827;
    font-weight: 600;
}

QTabBar::tab:hover:!selected {
    background-color: #dfe4ea;
}

QLineEdit, QComboBox, QListWidget {
    background-color: #ffffff;
    border: 1px solid #c5cbd3;
    border-radius: 3px;
    padding: 5px 8px;
    color: #1f2937;
}

QLineEdit:focus, QComboBox:focus, QListWidget:focus {
    border-color: #2b579a;
}

QComboBox::drop-down {
    border: none;
    width: 22px;
}

QTableWidget {
    background-color: #ffffff;
    alternate-background-color: #f9fafb;
    border: 1px solid #d0d5dd;
    gridline-color: #e5e7eb;
    selection-background-color: #dbeafe;
    selection-color: #111827;
}

QHeaderView::section {
    background-color: #f0f2f5;
    color: #1f2937;
    font-weight: 600;
    border: none;
    border-right: 1px solid #d0d5dd;
    border-bottom: 1px solid #d0d5dd;
    padding: 6px 8px;
    text-align: left;
}

QPushButton {
    background-color: #ffffff;
    color: #1f2937;
    border: 1px solid #c5cbd3;
    border-radius: 3px;
    padding: 6px 14px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #f3f4f6;
}

QPushButton:pressed {
    background-color: #e5e7eb;
}

QPushButton:disabled {
    background-color: #f3f4f6;
    color: #9ca3af;
    border-color: #e5e7eb;
}

QPushButton#primaryButton {
    background-color: #2b579a;
    color: #ffffff;
    border: 1px solid #244980;
}

QPushButton#primaryButton:hover {
    background-color: #23477d;
}

QPushButton#primaryButton:pressed {
    background-color: #1c3964;
}

QPushButton#dangerButton {
    background-color: #b91c1c;
    color: #ffffff;
    border: 1px solid #991b1b;
}

QPushButton#dangerButton:hover {
    background-color: #991b1b;
}

QPushButton#dangerButton:disabled {
    background-color: #f3f4f6;
    color: #9ca3af;
    border: 1px solid #e5e7eb;
}

QLabel#mutedLabel {
    color: #6b7280;
    font-size: 12px;
    background-color: transparent;
}

QLabel#headerTitle {
    font-size: 15px;
    font-weight: 700;
    color: #111827;
    background-color: transparent;
}

QLabel#statusInfo {
    color: #374151;
    background-color: transparent;
}
"""


class ApiError(Exception):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ApiClient:
    def __init__(self, base_url: str = API_BASE_URL, timeout: float = 10.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.access_token: str | None = None
        self.user: dict[str, Any] | None = None

    @property
    def username(self) -> str:
        return self.user.get("username", "") if self.user else ""

    @property
    def role(self) -> str:
        return self.user.get("role", "") if self.user else ""

    def logout(self) -> None:
        self.access_token = None
        self.user = None

    def _extract_error(self, response: requests.Response) -> str:
        try:
            payload = response.json()
        except ValueError:
            text = response.text.strip()
            return text or f"Ошибка сервера (HTTP {response.status_code})"

        if isinstance(payload, dict) and "detail" in payload:
            detail = payload["detail"]
            if isinstance(detail, str):
                return detail
            if isinstance(detail, list):
                messages = []
                for item in detail:
                    if isinstance(item, dict) and "msg" in item:
                        messages.append(str(item["msg"]))
                    else:
                        messages.append(str(item))
                if messages:
                    return "; ".join(messages)
        return f"Ошибка сервера (HTTP {response.status_code})"

    def _request(
        self,
        method: str,
        path: str,
        *,
        auth: bool = False,
        **kwargs: Any,
    ) -> dict[str, Any]:
        headers = dict(kwargs.pop("headers", {}) or {})
        if auth:
            if not self.access_token:
                raise ApiError("Отсутствует токен авторизации. Выполните вход заново.", 401)
            headers["Authorization"] = f"Bearer {self.access_token}"

        url = f"{self.base_url}{path}"
        try:
            response = self.session.request(
                method,
                url,
                headers=headers,
                timeout=self.timeout,
                **kwargs,
            )
        except requests.exceptions.ConnectionError:
            raise ApiError(
                f"Не удалось подключиться к серверу {self.base_url}. "
                "Убедитесь, что API запущено."
            )
        except requests.exceptions.Timeout:
            raise ApiError("Превышено время ожидания ответа от сервера.")
        except requests.exceptions.RequestException as exc:
            raise ApiError(f"Ошибка сети: {exc}")

        if response.status_code >= 400:
            raise ApiError(self._extract_error(response), status_code=response.status_code)

        try:
            return response.json()
        except ValueError:
            raise ApiError("Сервер вернул некорректный ответ (ожидался JSON).")

    def login(self, username: str, password: str) -> dict[str, Any]:
        data = self._request(
            "POST",
            "/auth/login",
            json={"username": username, "password": password},
        )
        self.access_token = data.get("access_token")
        self.user = data.get("user")
        if not self.access_token or not isinstance(self.user, dict):
            raise ApiError("Сервер вернул неполные данные авторизации.")
        return data

    def register(
        self,
        username: str,
        password: str,
        admin_password: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "username": username,
            "password": password,
        }
        if admin_password:
            payload["admin_password"] = admin_password
        return self._request("POST", "/auth/register", json=payload)

    def get_categories(self) -> list[str]:
        data = self._request("GET", "/categories")
        return list(data.get("categories", []))

    def get_medicines(
        self,
        categories: list[str] | None = None,
        evidence: str | None = None,
    ) -> dict[str, Any]:
        params: list[tuple[str, str]] = []
        if categories:
            for category in categories:
                params.append(("categories", category))
        if evidence:
            params.append(("evidence", evidence))
        return self._request("GET", "/medicines", params=params)

    def create_client(self, full_name: str, phone_or_note: str | None = None) -> dict[str, Any]:
        payload = {
            "full_name": full_name,
            "phone_or_note": phone_or_note or None,
        }
        return self._request("POST", "/clients", json=payload)

    def delete_client(self, client_id: int) -> dict[str, Any]:
        return self._request("DELETE", f"/clients/{client_id}", auth=True)

    def create_recommendation(
        self,
        client_id: int,
        categories: list[str],
        evidence: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "client_id": client_id,
            "categories": categories,
            "evidence": evidence,
        }
        return self._request("POST", "/recommendations", json=payload)

    def get_history(self, query: str) -> dict[str, Any]:
        return self._request("GET", "/history", params={"query": query})

    def get_suppliers(self) -> dict[str, Any]:
        return self._request("GET", "/suppliers")


def configure_table(table: QTableWidget, headers: list[str]) -> None:
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.setAlternatingRowColors(True)
    table.setWordWrap(True)
    table.verticalHeader().setVisible(False)


def format_iso_date(value: Any) -> str:
    if value is None:
        return ""
    text = str(value)
    if "T" in text:
        date_part, time_part = text.split("T", 1)
        return f"{date_part} {time_part[:5]}"
    return text


class AuthWindow(QWidget):
    authenticated = pyqtSignal()

    def __init__(self, api: ApiClient):
        super().__init__()
        self.api = api
        self.setWindowTitle("Королевская Аптека Тайланд — Авторизация")
        self.setFixedWidth(420)
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(12)

        title = QLabel("Королевская Аптека Тайланд")
        title.setObjectName("headerTitle")
        subtitle = QLabel(f"Подключение к API: {self.api.base_url}")
        subtitle.setObjectName("mutedLabel")

        root.addWidget(title)
        root.addWidget(subtitle)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_login_tab(), "Вход")
        self.tabs.addTab(self._build_register_tab(), "Регистрация")
        root.addWidget(self.tabs)

    def _build_login_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        form = QFormLayout()
        form.setSpacing(10)

        self.login_username = QLineEdit()
        self.login_username.setPlaceholderText("Введите логин")

        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText("Введите пароль")
        self.login_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.login_password.returnPressed.connect(self._handle_login)

        form.addRow("Логин:", self.login_username)
        form.addRow("Пароль:", self.login_password)
        layout.addLayout(form)

        self.login_button = QPushButton("Войти")
        self.login_button.setObjectName("primaryButton")
        self.login_button.clicked.connect(self._handle_login)
        layout.addWidget(self.login_button)
        layout.addStretch()
        return widget

    def _build_register_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        form = QFormLayout()
        form.setSpacing(10)

        self.reg_username = QLineEdit()
        self.reg_username.setPlaceholderText("Минимум 3 символа")

        self.reg_password = QLineEdit()
        self.reg_password.setPlaceholderText("Минимум 4 символа")
        self.reg_password.setEchoMode(QLineEdit.EchoMode.Password)

        self.reg_admin_password = QLineEdit()
        self.reg_admin_password.setPlaceholderText("Оставьте пустым для роли user")
        self.reg_admin_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_admin_password.returnPressed.connect(self._handle_register)

        form.addRow("Логин:", self.reg_username)
        form.addRow("Пароль:", self.reg_password)
        form.addRow("Пароль админа:", self.reg_admin_password)
        layout.addLayout(form)

        note = QLabel("Для регистрации обычного сотрудника оставьте поле «Пароль админа» пустым.")
        note.setObjectName("mutedLabel")
        note.setWordWrap(True)
        layout.addWidget(note)

        self.register_button = QPushButton("Зарегистрироваться")
        self.register_button.setObjectName("primaryButton")
        self.register_button.clicked.connect(self._handle_register)
        layout.addWidget(self.register_button)
        layout.addStretch()
        return widget

    def reset_fields(self) -> None:
        self.login_password.clear()
        self.reg_password.clear()
        self.reg_admin_password.clear()
        self.tabs.setCurrentIndex(0)
        self.login_username.setFocus()

    def _handle_login(self) -> None:
        username = self.login_username.text().strip()
        password = self.login_password.text()
        if not username or not password:
            QMessageBox.warning(self, "Проверка ввода", "Введите логин и пароль.")
            return

        self.login_button.setEnabled(False)
        try:
            self.api.login(username, password)
        except ApiError as exc:
            QMessageBox.warning(self, "Ошибка входа", exc.message)
            return
        finally:
            self.login_button.setEnabled(True)

        self.authenticated.emit()

    def _handle_register(self) -> None:
        username = self.reg_username.text().strip()
        password = self.reg_password.text()
        admin_password = self.reg_admin_password.text().strip() or None

        if len(username) < 3:
            QMessageBox.warning(self, "Проверка ввода", "Логин должен быть не короче 3 символов.")
            return
        if len(password) < 4:
            QMessageBox.warning(self, "Проверка ввода", "Пароль должен быть не короче 4 символов.")
            return

        self.register_button.setEnabled(False)
        try:
            result = self.api.register(username, password, admin_password)
        except ApiError as exc:
            QMessageBox.warning(self, "Ошибка регистрации", exc.message)
            return
        finally:
            self.register_button.setEnabled(True)

        created_user = result.get("user", {})
        role = created_user.get("role", "user")
        QMessageBox.information(
            self,
            "Регистрация завершена",
            f"Пользователь «{created_user.get('username', username)}» "
            f"(роль: {role}) успешно зарегистрирован. Выполните вход.",
        )
        self.login_username.setText(username)
        self.login_password.clear()
        self.reg_password.clear()
        self.reg_admin_password.clear()
        self.tabs.setCurrentIndex(0)
        self.login_password.setFocus()


class MedicinesTab(QWidget):
    def __init__(self, api: ApiClient):
        super().__init__()
        self.api = api
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        filters_box = QGroupBox("Фильтры")
        filters_layout = QHBoxLayout(filters_box)
        filters_layout.setSpacing(10)

        filters_layout.addWidget(QLabel("Категория:"))
        self.category_combo = QComboBox()
        self.category_combo.setMinimumWidth(240)
        self.category_combo.addItem("Все категории", None)
        self.category_combo.currentIndexChanged.connect(self.load_medicines)
        filters_layout.addWidget(self.category_combo)

        filters_layout.addWidget(QLabel("Доказательность:"))
        self.evidence_combo = QComboBox()
        self.evidence_combo.setMinimumWidth(180)
        self.evidence_combo.addItem("Все", None)
        self.evidence_combo.addItem(EVIDENCE_SCIENCE, EVIDENCE_SCIENCE)
        self.evidence_combo.addItem(EVIDENCE_TRADITIONAL, EVIDENCE_TRADITIONAL)
        self.evidence_combo.currentIndexChanged.connect(self.load_medicines)
        filters_layout.addWidget(self.evidence_combo)

        self.refresh_button = QPushButton("Обновить")
        self.refresh_button.setObjectName("primaryButton")
        self.refresh_button.clicked.connect(self.load_medicines)
        filters_layout.addWidget(self.refresh_button)

        filters_layout.addStretch()
        self.count_label = QLabel("Найдено: 0")
        self.count_label.setObjectName("statusInfo")
        filters_layout.addWidget(self.count_label)

        layout.addWidget(filters_box)

        self.table = QTableWidget()
        configure_table(self.table, ["ID", "Название", "Категория", "Доказательность", "Описание"])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table.setColumnWidth(1, 220)
        self.table.setColumnWidth(2, 190)
        layout.addWidget(self.table)

    def set_categories(self, categories: list[str]) -> None:
        current = self.category_combo.currentData()
        self.category_combo.blockSignals(True)
        self.category_combo.clear()
        self.category_combo.addItem("Все категории", None)
        for category in categories:
            self.category_combo.addItem(category, category)
        idx = self.category_combo.findData(current)
        if idx >= 0:
            self.category_combo.setCurrentIndex(idx)
        self.category_combo.blockSignals(False)

    def load_medicines(self) -> None:
        selected_category = self.category_combo.currentData()
        selected_evidence = self.evidence_combo.currentData()
        categories = [selected_category] if selected_category else None

        try:
            data = self.api.get_medicines(categories=categories, evidence=selected_evidence)
        except ApiError as exc:
            QMessageBox.warning(self, "Ошибка загрузки препаратов", exc.message)
            return

        items = data.get("items", [])
        self.count_label.setText(f"Найдено: {data.get('count', len(items))}")

        self.table.setRowCount(len(items))
        for row_idx, item in enumerate(items):
            id_item = QTableWidgetItem(str(item.get("id", "")))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 0, id_item)
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(item.get("name", ""))))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(item.get("category", ""))))
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(item.get("evidence_type", ""))))
            self.table.setItem(row_idx, 4, QTableWidgetItem(str(item.get("description", ""))))
        self.table.resizeRowsToContents()


class ClientsTab(QWidget):
    def __init__(self, api: ApiClient):
        super().__init__()
        self.api = api
        self._build_ui()
        self.apply_role_permissions()

    def _build_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(14)

        left_col = QVBoxLayout()
        left_col.setSpacing(12)

        create_box = QGroupBox("Создание клиента")
        create_layout = QVBoxLayout(create_box)
        create_layout.setSpacing(10)

        create_form = QFormLayout()
        create_form.setSpacing(8)
        self.client_name_input = QLineEdit()
        self.client_name_input.setPlaceholderText("Например: Иван Петров")
        self.client_note_input = QLineEdit()
        self.client_note_input.setPlaceholderText("Телефон или заметка (необязательно)")
        create_form.addRow("Имя клиента:", self.client_name_input)
        create_form.addRow("Контакт / заметка:", self.client_note_input)
        create_layout.addLayout(create_form)

        self.create_client_btn = QPushButton("Создать клиента")
        self.create_client_btn.setObjectName("primaryButton")
        self.create_client_btn.clicked.connect(self._handle_create_client)
        create_layout.addWidget(self.create_client_btn)

        self.created_client_label = QLabel("Клиент в этой сессии ещё не создавался.")
        self.created_client_label.setObjectName("mutedLabel")
        self.created_client_label.setWordWrap(True)
        create_layout.addWidget(self.created_client_label)

        left_col.addWidget(create_box)

        delete_box = QGroupBox("Удаление клиента")
        delete_layout = QVBoxLayout(delete_box)
        delete_layout.setSpacing(10)

        delete_form = QFormLayout()
        delete_form.setSpacing(8)
        self.delete_client_id_input = QLineEdit()
        self.delete_client_id_input.setValidator(QIntValidator(1, 999999999))
        self.delete_client_id_input.setPlaceholderText("ID клиента")
        delete_form.addRow("ID клиента:", self.delete_client_id_input)
        delete_layout.addLayout(delete_form)

        self.delete_client_btn = QPushButton("Удалить клиента")
        self.delete_client_btn.setObjectName("dangerButton")
        self.delete_client_btn.clicked.connect(self._handle_delete_client)
        delete_layout.addWidget(self.delete_client_btn)

        self.delete_role_hint = QLabel("")
        self.delete_role_hint.setObjectName("mutedLabel")
        self.delete_role_hint.setWordWrap(True)
        delete_layout.addWidget(self.delete_role_hint)

        left_col.addWidget(delete_box)
        left_col.addStretch()

        right_col = QVBoxLayout()
        right_col.setSpacing(10)

        rec_box = QGroupBox("Подбор и сохранение рекомендаций")
        rec_layout = QVBoxLayout(rec_box)
        rec_layout.setSpacing(10)

        top_form = QHBoxLayout()
        top_form.setSpacing(10)
        top_form.addWidget(QLabel("ID клиента:"))
        self.rec_client_id_input = QLineEdit()
        self.rec_client_id_input.setValidator(QIntValidator(1, 999999999))
        self.rec_client_id_input.setPlaceholderText("Например: 1")
        self.rec_client_id_input.setFixedWidth(120)
        top_form.addWidget(self.rec_client_id_input)

        top_form.addWidget(QLabel("Доказательность:"))
        self.rec_evidence_combo = QComboBox()
        self.rec_evidence_combo.addItem("Все", None)
        self.rec_evidence_combo.addItem(EVIDENCE_SCIENCE, EVIDENCE_SCIENCE)
        self.rec_evidence_combo.addItem(EVIDENCE_TRADITIONAL, EVIDENCE_TRADITIONAL)
        top_form.addWidget(self.rec_evidence_combo)
        top_form.addStretch()
        rec_layout.addLayout(top_form)

        cat_header = QHBoxLayout()
        cat_header.addWidget(QLabel("Выберите категории (одну или несколько):"))
        cat_header.addStretch()
        clear_cats_btn = QPushButton("Снять выделение")
        clear_cats_btn.clicked.connect(self._clear_selected_categories)
        cat_header.addWidget(clear_cats_btn)
        rec_layout.addLayout(cat_header)

        self.categories_list = QListWidget()
        self.categories_list.setMaximumHeight(175)
        self.categories_list.itemClicked.connect(self._toggle_item_checkbox)
        rec_layout.addWidget(self.categories_list)

        action_row = QHBoxLayout()
        self.recommend_btn = QPushButton("Подобрать и сохранить")
        self.recommend_btn.setObjectName("primaryButton")
        self.recommend_btn.clicked.connect(self._handle_create_recommendation)
        action_row.addWidget(self.recommend_btn)

        self.rec_status_label = QLabel("")
        self.rec_status_label.setObjectName("statusInfo")
        action_row.addWidget(self.rec_status_label)
        action_row.addStretch()
        rec_layout.addLayout(action_row)

        self.rec_table = QTableWidget()
        configure_table(
            self.rec_table,
            ["ID", "Название", "Категория", "Доказательность", "Тег", "Описание"],
        )
        header = self.rec_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        self.rec_table.setColumnWidth(1, 200)
        self.rec_table.setColumnWidth(2, 170)
        rec_layout.addWidget(self.rec_table)

        right_col.addWidget(rec_box)

        layout.addLayout(left_col, 1)
        layout.addLayout(right_col, 2)

    def apply_role_permissions(self) -> None:
        is_admin = self.api.role == "admin"
        self.delete_client_btn.setEnabled(is_admin)
        if is_admin:
            self.delete_role_hint.setText("Доступ разрешён (роль: admin). Удаление удалит клиента и его рекомендации.")
        else:
            role_name = self.api.role or "user"
            self.delete_role_hint.setText(
                f"Удаление отключено: операция доступна только администратору (ваша роль: {role_name})."
            )

    def set_categories(self, categories: list[str]) -> None:
        self.categories_list.clear()
        for category in categories:
            item = QListWidgetItem(category)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            self.categories_list.addItem(item)

    def _toggle_item_checkbox(self, item: QListWidgetItem) -> None:
        if item.checkState() == Qt.CheckState.Checked:
            item.setCheckState(Qt.CheckState.Unchecked)
        else:
            item.setCheckState(Qt.CheckState.Checked)

    def _clear_selected_categories(self) -> None:
        for i in range(self.categories_list.count()):
            self.categories_list.item(i).setCheckState(Qt.CheckState.Unchecked)

    def _selected_categories(self) -> list[str]:
        selected = []
        for i in range(self.categories_list.count()):
            item = self.categories_list.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                selected.append(item.text())
        return selected

    def _handle_create_client(self) -> None:
        full_name = self.client_name_input.text().strip()
        note = self.client_note_input.text().strip()
        if not full_name:
            QMessageBox.warning(self, "Проверка ввода", "Введите имя клиента.")
            return

        self.create_client_btn.setEnabled(False)
        try:
            client = self.api.create_client(full_name, note or None)
        except ApiError as exc:
            QMessageBox.warning(self, "Ошибка создания клиента", exc.message)
            return
        finally:
            self.create_client_btn.setEnabled(True)

        client_id = client.get("id")
        self.created_client_label.setText(
            f"Создан клиент: {client.get('full_name')} (ID {client_id})"
        )
        self.rec_client_id_input.setText(str(client_id))
        self.client_name_input.clear()
        self.client_note_input.clear()

    def _handle_create_recommendation(self) -> None:
        raw_id = self.rec_client_id_input.text().strip()
        if not raw_id.isdigit():
            QMessageBox.warning(self, "Проверка ввода", "Укажите числовой ID клиента.")
            return

        categories = self._selected_categories()
        if not categories:
            QMessageBox.warning(self, "Проверка ввода", "Выберите хотя бы одну категорию.")
            return

        client_id = int(raw_id)
        evidence = self.rec_evidence_combo.currentData()

        self.recommend_btn.setEnabled(False)
        try:
            data = self.api.create_recommendation(client_id, categories, evidence)
        except ApiError as exc:
            QMessageBox.warning(self, "Ошибка подбора рекомендаций", exc.message)
            return
        finally:
            self.recommend_btn.setEnabled(True)

        rec_id = data.get("recommendation_id")
        medicines = data.get("medicines", [])
        self.rec_status_label.setText(
            f"Рекомендация №{rec_id} сохранена для клиента ID {client_id} "
            f"(подобрано: {data.get('count', len(medicines))})"
        )

        self.rec_table.setRowCount(len(medicines))
        for row_idx, med in enumerate(medicines):
            id_item = QTableWidgetItem(str(med.get("id", "")))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.rec_table.setItem(row_idx, 0, id_item)
            self.rec_table.setItem(row_idx, 1, QTableWidgetItem(str(med.get("name", ""))))
            self.rec_table.setItem(row_idx, 2, QTableWidgetItem(str(med.get("category", ""))))
            self.rec_table.setItem(row_idx, 3, QTableWidgetItem(str(med.get("evidence_type", ""))))
            self.rec_table.setItem(row_idx, 4, QTableWidgetItem(str(med.get("tag", ""))))
            self.rec_table.setItem(row_idx, 5, QTableWidgetItem(str(med.get("description", ""))))
        self.rec_table.resizeRowsToContents()

    def _handle_delete_client(self) -> None:
        if self.api.role != "admin":
            QMessageBox.warning(
                self,
                "Доступ запрещён",
                "Удаление клиента доступно только пользователю с ролью admin.",
            )
            return

        raw_id = self.delete_client_id_input.text().strip()
        if not raw_id.isdigit():
            QMessageBox.warning(self, "Проверка ввода", "Укажите числовой ID клиента для удаления.")
            return

        client_id = int(raw_id)
        confirm = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Удалить клиента с ID {client_id} и всю его историю рекомендаций?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return

        self.delete_client_btn.setEnabled(False)
        try:
            result = self.api.delete_client(client_id)
        except ApiError as exc:
            QMessageBox.warning(self, "Ошибка удаления клиента", exc.message)
            return
        finally:
            self.apply_role_permissions()

        QMessageBox.information(
            self,
            "Клиент удалён",
            result.get("message", f"Клиент с ID {client_id} удалён."),
        )
        self.delete_client_id_input.clear()
        if self.rec_client_id_input.text().strip() == str(client_id):
            self.rec_client_id_input.clear()
            self.rec_table.setRowCount(0)
            self.rec_status_label.clear()


class HistorySuppliersTab(QWidget):
    def __init__(self, api: ApiClient):
        super().__init__()
        self.api = api
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)

        splitter = QSplitter(Qt.Orientation.Vertical)

        history_box = QGroupBox("История рекомендаций")
        history_layout = QVBoxLayout(history_box)
        history_layout.setSpacing(10)

        search_row = QHBoxLayout()
        search_row.setSpacing(8)
        search_row.addWidget(QLabel("Клиент (ID или имя):"))
        self.history_query_input = QLineEdit()
        self.history_query_input.setPlaceholderText("Введите ID или часть имени клиента")
        self.history_query_input.returnPressed.connect(self.search_history)
        search_row.addWidget(self.history_query_input)

        self.history_search_btn = QPushButton("Найти")
        self.history_search_btn.setObjectName("primaryButton")
        self.history_search_btn.clicked.connect(self.search_history)
        search_row.addWidget(self.history_search_btn)

        self.history_count_label = QLabel("")
        self.history_count_label.setObjectName("mutedLabel")
        search_row.addWidget(self.history_count_label)
        history_layout.addLayout(search_row)

        self.history_table = QTableWidget()
        configure_table(
            self.history_table,
            [
                "ID рек.",
                "Дата",
                "ID клиента",
                "Клиент",
                "№ преп.",
                "Препарат",
                "Категория",
                "Доказательность",
                "Тег",
            ],
        )
        h_header = self.history_table.horizontalHeader()
        h_header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        h_header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        h_header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        h_header.setSectionResizeMode(3, QHeaderView.ResizeMode.Interactive)
        h_header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        h_header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        h_header.setSectionResizeMode(6, QHeaderView.ResizeMode.Interactive)
        h_header.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)
        h_header.setSectionResizeMode(8, QHeaderView.ResizeMode.ResizeToContents)
        self.history_table.setColumnWidth(3, 150)
        self.history_table.setColumnWidth(6, 170)
        history_layout.addWidget(self.history_table)

        suppliers_box = QGroupBox("Поставщики и аптеки")
        suppliers_layout = QVBoxLayout(suppliers_box)
        suppliers_layout.setSpacing(10)

        suppliers_bar = QHBoxLayout()
        self.suppliers_refresh_btn = QPushButton("Обновить список поставщиков")
        self.suppliers_refresh_btn.clicked.connect(self.load_suppliers)
        suppliers_bar.addWidget(self.suppliers_refresh_btn)

        self.suppliers_count_label = QLabel("")
        self.suppliers_count_label.setObjectName("mutedLabel")
        suppliers_bar.addWidget(self.suppliers_count_label)
        suppliers_bar.addStretch()
        suppliers_layout.addLayout(suppliers_bar)

        self.suppliers_table = QTableWidget()
        configure_table(
            self.suppliers_table,
            ["ID", "Название", "Тип", "Адрес", "Примечание"],
        )
        s_header = self.suppliers_table.horizontalHeader()
        s_header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        s_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        s_header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        s_header.setSectionResizeMode(3, QHeaderView.ResizeMode.Interactive)
        s_header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.suppliers_table.setColumnWidth(1, 210)
        self.suppliers_table.setColumnWidth(3, 250)
        suppliers_layout.addWidget(self.suppliers_table)

        splitter.addWidget(history_box)
        splitter.addWidget(suppliers_box)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter)

    def search_history(self) -> None:
        query = self.history_query_input.text().strip()
        if not query:
            QMessageBox.warning(self, "Проверка ввода", "Введите ID или имя клиента.")
            return

        self.history_search_btn.setEnabled(False)
        try:
            data = self.api.get_history(query)
        except ApiError as exc:
            QMessageBox.warning(self, "Ошибка поиска истории", exc.message)
            return
        finally:
            self.history_search_btn.setEnabled(True)

        items = data.get("items", [])
        count = data.get("count", len(items))
        self.history_count_label.setText(f"Записей: {count}")

        self.history_table.setRowCount(len(items))
        for row_idx, item in enumerate(items):
            values = [
                str(item.get("recommendation_id", "")),
                format_iso_date(item.get("recommendation_date")),
                str(item.get("client_id", "")),
                str(item.get("client_name", "")),
                str(item.get("medicine_number", "")),
                str(item.get("medicine_name", "")),
                str(item.get("medicine_category", "")),
                str(item.get("evidence_type", "")),
                str(item.get("tag", "")),
            ]
            for col_idx, val in enumerate(values):
                cell = QTableWidgetItem(val)
                if col_idx in (0, 2, 4):
                    cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.history_table.setItem(row_idx, col_idx, cell)
        self.history_table.resizeRowsToContents()

        if not items:
            QMessageBox.information(self, "История рекомендаций", "По данному запросу записи не найдены.")

    def load_suppliers(self) -> None:
        self.suppliers_refresh_btn.setEnabled(False)
        try:
            data = self.api.get_suppliers()
        except ApiError as exc:
            QMessageBox.warning(self, "Ошибка загрузки поставщиков", exc.message)
            return
        finally:
            self.suppliers_refresh_btn.setEnabled(True)

        items = data.get("items", [])
        self.suppliers_count_label.setText(f"Всего: {data.get('count', len(items))}")

        self.suppliers_table.setRowCount(len(items))
        for row_idx, item in enumerate(items):
            id_item = QTableWidgetItem(str(item.get("id", "")))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.suppliers_table.setItem(row_idx, 0, id_item)
            self.suppliers_table.setItem(row_idx, 1, QTableWidgetItem(str(item.get("name", ""))))
            self.suppliers_table.setItem(row_idx, 2, QTableWidgetItem(str(item.get("supplier_type", ""))))
            self.suppliers_table.setItem(row_idx, 3, QTableWidgetItem(str(item.get("address", ""))))
            self.suppliers_table.setItem(row_idx, 4, QTableWidgetItem(str(item.get("notes") or "")))
        self.suppliers_table.resizeRowsToContents()


class MainWindow(QMainWindow):
    logged_out = pyqtSignal()

    def __init__(self, api: ApiClient):
        super().__init__()
        self.api = api
        self.setWindowTitle("Королевская Аптека Тайланд")
        self.resize(1120, 740)
        self.setMinimumSize(920, 620)
        self._build_ui()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(14, 12, 14, 14)
        root.setSpacing(12)

        status_bar = QFrame()
        status_bar.setObjectName("statusBar")
        status_layout = QHBoxLayout(status_bar)
        status_layout.setContentsMargins(14, 8, 14, 8)
        status_layout.setSpacing(12)

        app_title = QLabel("Королевская Аптека Тайланд")
        app_title.setObjectName("headerTitle")
        status_layout.addWidget(app_title)
        status_layout.addStretch()

        self.user_status_label = QLabel("")
        self.user_status_label.setObjectName("statusInfo")
        status_layout.addWidget(self.user_status_label)

        self.logout_button = QPushButton("Выйти")
        self.logout_button.clicked.connect(self._handle_logout)
        status_layout.addWidget(self.logout_button)

        root.addWidget(status_bar)

        self.tabs = QTabWidget()
        self.medicines_tab = MedicinesTab(self.api)
        self.clients_tab = ClientsTab(self.api)
        self.history_suppliers_tab = HistorySuppliersTab(self.api)

        self.tabs.addTab(self.medicines_tab, "Препараты")
        self.tabs.addTab(self.clients_tab, "Клиенты и рекомендации")
        self.tabs.addTab(self.history_suppliers_tab, "История и поставщики")
        root.addWidget(self.tabs)

    def load_session(self) -> None:
        self.user_status_label.setText(
            f"Пользователь: {self.api.username}  |  Роль: {self.api.role}"
        )
        self.clients_tab.apply_role_permissions()

        try:
            categories = self.api.get_categories()
        except ApiError as exc:
            QMessageBox.warning(self, "Ошибка загрузки категорий", exc.message)
            categories = []

        self.medicines_tab.set_categories(categories)
        self.clients_tab.set_categories(categories)
        self.medicines_tab.load_medicines()
        self.history_suppliers_tab.load_suppliers()

    def _handle_logout(self) -> None:
        self.api.logout()
        self.logged_out.emit()


class AppController:
    def __init__(self) -> None:
        self.api = ApiClient()
        self.auth_window = AuthWindow(self.api)
        self.main_window: MainWindow | None = None
        self.auth_window.authenticated.connect(self._on_authenticated)

    def start(self) -> None:
        self.auth_window.show()

    def _on_authenticated(self) -> None:
        self.auth_window.hide()
        self.main_window = MainWindow(self.api)
        self.main_window.logged_out.connect(self._on_logged_out)
        self.main_window.show()
        self.main_window.load_session()

    def _on_logged_out(self) -> None:
        if self.main_window is not None:
            self.main_window.close()
            self.main_window.deleteLater()
            self.main_window = None
        self.auth_window.reset_fields()
        self.auth_window.show()


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(APP_STYLESHEET)

    controller = AppController()
    controller.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())