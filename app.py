import os
import sys
from typing import Any

import requests
from PyQt6.QtCore import QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QFont, QIntValidator, QPainter
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
SCIENCE = "Проверен наукой"
TRADITIONAL = "Традиционный"
SCIENCE_TEXT = "#0B6556"
TRADITIONAL_TEXT = "#8A5A0B"

STYLE = """
QWidget#root, QWidget#authRoot, QWidget#page { background: #EEF3F1; }
QLabel { background: transparent; color: #14231F; }
QToolTip { background: #14231F; color: #FFFFFF; border: none; padding: 6px; }

QFrame#sidebar, QFrame#brandPanel { background: #0F2F28; }
QLabel#sideTitle { color: #FFFFFF; font-size: 15px; font-weight: 700; }
QLabel#sideUser { color: #FFFFFF; font-size: 14px; font-weight: 600; }
QLabel#sideRole { color: #9FBFB4; font-size: 12px; }
QLabel#brandTitle { color: #FFFFFF; font-size: 28px; font-weight: 700; }
QLabel#brandText { color: #B7D2C8; font-size: 14px; }

QPushButton#nav {
    background: transparent; color: #C9DDD6; border: none;
    border-left: 3px solid transparent; border-radius: 0;
    text-align: left; padding: 12px 20px; font-size: 14px;
}
QPushButton#nav:hover { background: rgba(255, 255, 255, 6%); }
QPushButton#nav:checked {
    background: rgba(255, 255, 255, 12%); color: #FFFFFF;
    border-left: 3px solid #E2A52B;
}
QPushButton#ghost {
    background: transparent; color: #CFE3DC; border: 1px solid #2D5A4E;
    border-radius: 8px; padding: 8px 12px;
}
QPushButton#ghost:hover { background: #17463B; }

QLabel#pageTitle { font-size: 26px; font-weight: 700; color: #0F2F28; }
QLabel#pageSub { font-size: 14px; color: #5E6F69; }
QLabel#sectionLabel { font-size: 15px; font-weight: 600; }
QLabel#fieldLabel { font-size: 12px; color: #5E6F69; }
QLabel#muted { font-size: 12px; color: #5E6F69; }
QLabel#groupTitle { font-size: 16px; font-weight: 700; color: #0F2F28; padding-top: 6px; }
QLabel#cardTitle { font-size: 15px; font-weight: 600; }
QLabel#empty { color: #5E6F69; font-size: 14px; }

QFrame#card { background: #FFFFFF; border: 1px solid #D5E0DB; border-radius: 12px; }
QFrame#stripe {
    border: none; background: #1FA38D;
    border-top-left-radius: 11px; border-bottom-left-radius: 11px;
}
QFrame#stripe[evidence="traditional"] { background: #D9922B; }
QFrame#divider { background: #E3EBE7; border: none; }

QLabel#badge {
    border-radius: 9px; padding: 3px 10px; font-size: 12px; font-weight: 600;
    background: #DDF3EE; color: #0B6556;
}
QLabel#badge[evidence="traditional"] { background: #FBEBCF; color: #8A5A0B; }
QLabel#tag {
    background: #EEF3F1; color: #3D524B; border-radius: 9px;
    padding: 3px 10px; font-size: 12px;
}

QLineEdit, QComboBox {
    background: #FFFFFF; border: 1px solid #C9D6D0; border-radius: 8px;
    padding: 9px 12px; selection-background-color: #1D6B58;
}
QLineEdit:focus, QComboBox:focus { border: 1px solid #1D6B58; }
QComboBox QAbstractItemView {
    background: #FFFFFF; border: 1px solid #D5E0DB; outline: 0;
    selection-background-color: #E7F0EC; selection-color: #14231F;
}
QCheckBox { color: #5E6F69; spacing: 8px; }

QPushButton {
    background: #FFFFFF; color: #14231F; border: 1px solid #C9D6D0;
    border-radius: 8px; padding: 9px 16px; font-weight: 500;
}
QPushButton:hover { background: #F1F6F3; }
QPushButton:pressed { background: #E7F0EC; }
QPushButton:disabled { color: #9AAAA4; background: #F1F4F2; }
QPushButton#primaryButton {
    background: #1D6B58; color: #FFFFFF; border: 1px solid #1D6B58; font-weight: 600;
}
QPushButton#primaryButton:hover { background: #175646; }
QPushButton#primaryButton:disabled { background: #B9CCC5; border-color: #B9CCC5; color: #FFFFFF; }
QPushButton#dangerButton {
    background: #B3261E; color: #FFFFFF; border: 1px solid #B3261E; font-weight: 600;
}
QPushButton#dangerButton:hover { background: #8F1D17; }

QPushButton#chip {
    background: #FFFFFF; border: 1px solid #C9D6D0; border-radius: 17px;
    padding: 8px 14px; text-align: left;
}
QPushButton#chip:hover { background: #F1F6F3; }
QPushButton#chip:checked { background: #1D6B58; border-color: #1D6B58; color: #FFFFFF; }

QPushButton#seg { background: #FFFFFF; border: 1px solid #C9D6D0; border-radius: 0; padding: 8px 16px; }
QPushButton#seg[pos="left"] { border-top-left-radius: 8px; border-bottom-left-radius: 8px; }
QPushButton#seg[pos="mid"] { border-left: none; }
QPushButton#seg[pos="right"] {
    border-left: none; border-top-right-radius: 8px; border-bottom-right-radius: 8px;
}
QPushButton#seg:hover { background: #F1F6F3; }
QPushButton#seg:checked { background: #1D6B58; border-color: #1D6B58; color: #FFFFFF; }

QTableWidget {
    background: #FFFFFF; alternate-background-color: #F7FAF8;
    border: 1px solid #D5E0DB; border-radius: 8px; gridline-color: transparent;
    selection-background-color: #E7F0EC; selection-color: #14231F; outline: 0;
}
QTableWidget::item { padding: 6px 8px; border-bottom: 1px solid #EDF2EF; }
QHeaderView::section {
    background: #F1F6F3; color: #3D524B; font-weight: 600; border: none;
    border-bottom: 1px solid #D5E0DB; padding: 10px; text-align: left;
}

QListWidget {
    background: #FFFFFF; border: 1px solid #D5E0DB; border-radius: 10px;
    padding: 6px; outline: 0;
}
QListWidget::item { padding: 10px 12px; border-radius: 8px; }
QListWidget::item:hover { background: #F1F6F3; }
QListWidget::item:selected { background: #E7F0EC; color: #14231F; }

QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }
QWidget#scrollBody { background: transparent; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #BFD0C9; border-radius: 4px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }

QLabel#toast { background: #14231F; color: #FFFFFF; border-radius: 10px; font-size: 13px; }
QLabel#toast[kind="error"] { background: #B3261E; }
QLabel#toast[kind="success"] { background: #1D6B58; }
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



def repolish(widget: QWidget) -> None:
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def clear_layout(layout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        widget = item.widget()
        if widget is not None:
            widget.deleteLater()
        elif item.layout() is not None:
            clear_layout(item.layout())


def reset_grid(grid: QGridLayout) -> None:
    clear_layout(grid)
    for row in range(grid.rowCount() + 1):
        grid.setRowStretch(row, 0)


def evidence_key(evidence: str) -> str:
    return "science" if evidence == SCIENCE else "traditional"


def format_date(value: Any) -> str:
    text = str(value or "")
    if "T" in text:
        date_part, time_part = text.split("T", 1)
        return f"{date_part} {time_part[:5]}"
    return text


def make_badge(evidence: str) -> QLabel:
    badge = QLabel(evidence)
    badge.setObjectName("badge")
    badge.setProperty("evidence", evidence_key(evidence))
    badge.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
    return badge


def make_card(margins=(20, 18, 20, 18), spacing: int = 12) -> tuple[QFrame, QVBoxLayout]:
    card = QFrame()
    card.setObjectName("card")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(*margins)
    layout.setSpacing(spacing)
    return card, layout


def make_scroll() -> tuple[QScrollArea, QWidget]:
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    body = QWidget()
    body.setObjectName("scrollBody")
    scroll.setWidget(body)
    return scroll, body


def section(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("sectionLabel")
    return label


def muted(text: str, wrap: bool = False) -> QLabel:
    label = QLabel(text)
    label.setObjectName("muted")
    label.setWordWrap(wrap)
    return label


def labeled(text: str, widget: QWidget) -> QWidget:
    box = QWidget()
    layout = QVBoxLayout(box)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(6)
    label = QLabel(text)
    label.setObjectName("fieldLabel")
    layout.addWidget(label)
    layout.addWidget(widget)
    return box


def notify(widget: QWidget, text: str, kind: str = "info") -> None:
    window = widget.window()
    toast = getattr(window, "toast", None)
    if toast is not None:
        toast.show_message(text, kind)


def call_api(widget: QWidget, func, *args, **kwargs):
    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
    try:
        return func(*args, **kwargs)
    except ApiError as exc:
        notify(widget, exc.message, "error")
        return None
    finally:
        QApplication.restoreOverrideCursor()


class Toast(QLabel):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.setObjectName("toast")
        self.setWordWrap(True)
        self.setMargin(14)
        self.setFixedWidth(360)
        self.hide()
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.hide)

    def show_message(self, text: str, kind: str = "info") -> None:
        self.setProperty("kind", kind)
        repolish(self)
        self.setText(text)
        self.setFixedHeight(max(self.heightForWidth(360), 46))
        self.reposition()
        self.raise_()
        self.show()
        self.timer.start(4500)

    def reposition(self) -> None:
        parent = self.parentWidget()
        if parent is not None:
            self.move(parent.width() - self.width() - 24, 20)


class BrandMark(QWidget):
    def __init__(self, size: int = 56):
        super().__init__()
        self.setFixedSize(size, size)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        side = float(self.width())
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#E2A52B"))
        painter.drawRoundedRect(QRectF(0, 0, side, side), side * 0.28, side * 0.28)
        painter.setBrush(QColor("#0F2F28"))
        arm = side * 0.16
        length = side * 0.56
        center = side / 2
        painter.drawRoundedRect(QRectF(center - arm / 2, center - length / 2, arm, length), arm / 2, arm / 2)
        painter.drawRoundedRect(QRectF(center - length / 2, center - arm / 2, length, arm), arm / 2, arm / 2)


class Segmented(QWidget):
    changed = pyqtSignal()

    def __init__(self, options: list[tuple[str, Any]]):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.values: list[Any] = []
        for index, (label, value) in enumerate(options):
            button = QPushButton(label)
            button.setObjectName("seg")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            if index == 0:
                position = "left"
            elif index == len(options) - 1:
                position = "right"
            else:
                position = "mid"
            button.setProperty("pos", position)
            self.group.addButton(button, index)
            layout.addWidget(button)
            self.values.append(value)
        self.group.button(0).setChecked(True)
        self.group.idClicked.connect(lambda _index: self.changed.emit())

    def value(self) -> Any:
        return self.values[self.group.checkedId()]

    def reset(self) -> None:
        self.group.button(0).setChecked(True)


class MedicineCard(QFrame):
    def __init__(self, item: dict[str, Any]):
        super().__init__()
        self.setObjectName("card")
        evidence = str(item.get("evidence_type", ""))

        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)

        stripe = QFrame()
        stripe.setObjectName("stripe")
        stripe.setProperty("evidence", evidence_key(evidence))
        stripe.setFixedWidth(7)
        row.addWidget(stripe)

        body = QVBoxLayout()
        body.setContentsMargins(16, 14, 16, 14)
        body.setSpacing(6)

        top = QHBoxLayout()
        top.setSpacing(8)
        top.addWidget(muted(f"№{item.get('id', '')}"))
        title = QLabel(str(item.get("name", "")))
        title.setObjectName("cardTitle")
        title.setWordWrap(True)
        top.addWidget(title, 1)
        body.addLayout(top)

        body.addWidget(muted(str(item.get("category", ""))))

        description = QLabel(str(item.get("description", "")))
        description.setWordWrap(True)
        body.addWidget(description)

        foot = QHBoxLayout()
        foot.addWidget(make_badge(evidence))
        foot.addStretch()
        body.addLayout(foot)

        row.addLayout(body, 1)


def fill_cards(grid: QGridLayout, items: list[dict[str, Any]]) -> None:
    reset_grid(grid)
    if not items:
        label = QLabel("Препараты не найдены.")
        label.setObjectName("empty")
        grid.addWidget(label, 0, 0, 1, 2)
        return

    row = 0
    for evidence, title in ((SCIENCE, "Проверены наукой"), (TRADITIONAL, "Традиционные")):
        group = [item for item in items if item.get("evidence_type") == evidence]
        if not group:
            continue
        header = QLabel(f"{title} ({len(group)})")
        header.setObjectName("groupTitle")
        grid.addWidget(header, row, 0, 1, 2)
        row += 1
        for index, item in enumerate(group):
            grid.addWidget(MedicineCard(item), row + index // 2, index % 2, Qt.AlignmentFlag.AlignTop)
        row += (len(group) + 1) // 2
    grid.setRowStretch(row, 1)


def show_hint(grid: QGridLayout, text: str) -> None:
    reset_grid(grid)
    label = QLabel(text)
    label.setObjectName("empty")
    label.setWordWrap(True)
    grid.addWidget(label, 0, 0, 1, 2)
    grid.setRowStretch(1, 1)


class Page(QWidget):
    def __init__(self, title: str, subtitle: str = ""):
        super().__init__()
        self.setObjectName("page")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(32, 26, 32, 24)
        self.root.setSpacing(16)
        heading = QLabel(title)
        heading.setObjectName("pageTitle")
        self.root.addWidget(heading)
        if subtitle:
            sub = QLabel(subtitle)
            sub.setObjectName("pageSub")
            sub.setWordWrap(True)
            self.root.addWidget(sub)


class PickPage(Page):
    def __init__(self, api: ApiClient, known_clients: dict[int, str]):
        super().__init__(
            "Подбор препаратов",
            "Отметьте проблемы клиента. Подборку можно сначала посмотреть, а потом сохранить в историю.",
        )
        self.api = api
        self.known_clients = known_clients
        self.chips: list[QPushButton] = []

        card, box = make_card((20, 16, 20, 18), 14)

        top = QHBoxLayout()
        top.setSpacing(12)
        top.addWidget(QLabel("ID клиента"))
        self.client_input = QLineEdit()
        self.client_input.setValidator(QIntValidator(1, 999999999))
        self.client_input.setPlaceholderText("например 1")
        self.client_input.setFixedWidth(120)
        self.client_input.textChanged.connect(self._update_client_label)
        top.addWidget(self.client_input)
        self.client_label = muted("")
        top.addWidget(self.client_label, 1)
        top.addWidget(QLabel("Показать"))
        self.evidence = Segmented([("Все", None), (SCIENCE, SCIENCE), (TRADITIONAL, TRADITIONAL)])
        top.addWidget(self.evidence)
        box.addLayout(top)

        head = QHBoxLayout()
        head.addWidget(section("Проблемы со здоровьем"))
        self.selected_label = muted("Выбрано: 0")
        head.addWidget(self.selected_label)
        head.addStretch()
        clear_button = QPushButton("Снять выбор")
        clear_button.clicked.connect(self._clear_selection)
        head.addWidget(clear_button)
        box.addLayout(head)

        self.chip_grid = QGridLayout()
        self.chip_grid.setSpacing(8)
        box.addLayout(self.chip_grid)

        actions = QHBoxLayout()
        actions.setSpacing(10)
        self.preview_button = QPushButton("Показать подборку")
        self.preview_button.clicked.connect(self.preview)
        actions.addWidget(self.preview_button)
        self.save_button = QPushButton("Подобрать и сохранить")
        self.save_button.setObjectName("primaryButton")
        self.save_button.clicked.connect(self.save)
        actions.addWidget(self.save_button)
        actions.addStretch()
        box.addLayout(actions)
        self.root.addWidget(card)

        self.banner = QLabel("")
        self.banner.setWordWrap(True)
        self.banner.hide()
        self.root.addWidget(self.banner)

        scroll, body = make_scroll()
        self.grid = QGridLayout(body)
        self.grid.setContentsMargins(0, 0, 6, 0)
        self.grid.setHorizontalSpacing(14)
        self.grid.setVerticalSpacing(12)
        self.grid.setColumnStretch(0, 1)
        self.grid.setColumnStretch(1, 1)
        show_hint(self.grid, "Здесь появится подборка препаратов: сначала проверенные наукой, затем традиционные.")
        self.root.addWidget(scroll, 1)

    def set_categories(self, categories: list[str]) -> None:
        clear_layout(self.chip_grid)
        self.chips = []
        for index, category in enumerate(categories):
            chip = QPushButton(category)
            chip.setObjectName("chip")
            chip.setCheckable(True)
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            chip.toggled.connect(self._update_selected)
            self.chip_grid.addWidget(chip, index // 3, index % 3)
            self.chips.append(chip)
        for column in range(3):
            self.chip_grid.setColumnStretch(column, 1)

    def select_client(self, client_id: int) -> None:
        self.client_input.setText(str(client_id))

    def client_deleted(self, client_id: int) -> None:
        if self.client_input.text().strip() == str(client_id):
            self.client_input.clear()
            self.banner.hide()
            show_hint(self.grid, "Клиент удалён. Укажите другого клиента.")

    def _selected(self) -> list[str]:
        return [chip.text() for chip in self.chips if chip.isChecked()]

    def _update_selected(self) -> None:
        self.selected_label.setText(f"Выбрано: {len(self._selected())}")

    def _clear_selection(self) -> None:
        for chip in self.chips:
            chip.setChecked(False)

    def _update_client_label(self) -> None:
        raw = self.client_input.text().strip()
        name = self.known_clients.get(int(raw), "") if raw.isdigit() else ""
        self.client_label.setText(name)

    def _show_banner(self, text: str, kind: str) -> None:
        if kind == "success":
            style = "background: #DDF3EE; color: #0B6556;"
        else:
            style = "background: #E3EBE7; color: #14231F;"
        self.banner.setStyleSheet(style + " border-radius: 10px; padding: 10px 14px;")
        self.banner.setText(text)
        self.banner.show()

    def preview(self) -> None:
        categories = self._selected()
        if not categories:
            notify(self, "Отметьте хотя бы одну проблему.", "error")
            return
        data = call_api(self, self.api.get_medicines, categories=categories, evidence=self.evidence.value())
        if data is None:
            return
        items = data.get("items", [])
        fill_cards(self.grid, items)
        self._show_banner(f"Найдено препаратов: {len(items)}. Подборка пока не сохранена.", "info")

    def save(self) -> None:
        raw = self.client_input.text().strip()
        if not raw.isdigit():
            notify(self, "Укажите числовой ID клиента.", "error")
            return
        categories = self._selected()
        if not categories:
            notify(self, "Отметьте хотя бы одну проблему.", "error")
            return
        data = call_api(self, self.api.create_recommendation, int(raw), categories, self.evidence.value())
        if data is None:
            return
        medicines = data.get("medicines", [])
        fill_cards(self.grid, medicines)
        self._show_banner(
            f"Рекомендация №{data.get('recommendation_id')} сохранена для клиента ID {raw}. "
            f"Препаратов: {len(medicines)}.",
            "success",
        )
        notify(self, "Подборка сохранена в истории.", "success")


class CatalogPage(Page):
    def __init__(self, api: ApiClient):
        super().__init__("Каталог", "Все препараты базы: поиск, категория и доказательность.")
        self.api = api
        self.items: list[dict[str, Any]] = []

        bar = QHBoxLayout()
        bar.setSpacing(12)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск по названию или описанию")
        self.search.textChanged.connect(self.apply_filter)
        bar.addWidget(self.search, 1)
        self.category = QComboBox()
        self.category.setMinimumWidth(250)
        self.category.addItem("Все категории", None)
        self.category.currentIndexChanged.connect(self.load)
        bar.addWidget(self.category)
        self.evidence = Segmented([("Все", None), (SCIENCE, SCIENCE), (TRADITIONAL, TRADITIONAL)])
        self.evidence.changed.connect(self.load)
        bar.addWidget(self.evidence)
        self.count = muted("")
        bar.addWidget(self.count)
        self.root.addLayout(bar)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["№", "Название", "Категория", "Доказательность", "Описание"])
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setVisible(False)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table.setColumnWidth(1, 230)
        self.table.setColumnWidth(2, 200)
        self.root.addWidget(self.table, 1)

    def set_categories(self, categories: list[str]) -> None:
        self.category.blockSignals(True)
        self.category.clear()
        self.category.addItem("Все категории", None)
        for category in categories:
            self.category.addItem(category, category)
        self.category.blockSignals(False)

    def load(self) -> None:
        category = self.category.currentData()
        data = call_api(
            self,
            self.api.get_medicines,
            categories=[category] if category else None,
            evidence=self.evidence.value(),
        )
        if data is None:
            return
        self.items = data.get("items", [])
        self.apply_filter()

    def apply_filter(self) -> None:
        query = self.search.text().strip().lower()
        items = [
            item
            for item in self.items
            if query in f"{item.get('name', '')} {item.get('description', '')} {item.get('category', '')}".lower()
        ]
        self.count.setText(f"Найдено: {len(items)}")
        self.table.setRowCount(len(items))
        for row, item in enumerate(items):
            number = QTableWidgetItem(str(item.get("id", "")))
            number.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            evidence_text = str(item.get("evidence_type", ""))
            evidence = QTableWidgetItem(evidence_text)
            color = SCIENCE_TEXT if evidence_text == SCIENCE else TRADITIONAL_TEXT
            evidence.setForeground(QBrush(QColor(color)))
            font = QFont(evidence.font())
            font.setBold(True)
            evidence.setFont(font)
            self.table.setItem(row, 0, number)
            self.table.setItem(row, 1, QTableWidgetItem(str(item.get("name", ""))))
            self.table.setItem(row, 2, QTableWidgetItem(str(item.get("category", ""))))
            self.table.setItem(row, 3, evidence)
            self.table.setItem(row, 4, QTableWidgetItem(str(item.get("description", ""))))
        self.table.resizeRowsToContents()


class ClientsPage(Page):
    client_created = pyqtSignal(int, str)
    client_chosen = pyqtSignal(int, str)

    def __init__(self, api: ApiClient, known_clients: dict[int, str]):
        super().__init__("Клиенты", "Заведите клиента, чтобы сохранять для него подборки.")
        self.api = api
        self.known_clients = known_clients
        self.last_client: tuple[int, str] | None = None

        row = QHBoxLayout()
        row.setSpacing(18)

        create, create_layout = make_card((22, 20, 22, 20), 14)
        create_layout.addWidget(section("Новый клиент"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Например: Иван Петров")
        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText("Телефон или заметка (необязательно)")
        self.note_input.returnPressed.connect(self._create)
        create_layout.addWidget(labeled("Имя клиента", self.name_input))
        create_layout.addWidget(labeled("Контакт или заметка", self.note_input))
        self.create_button = QPushButton("Создать клиента")
        self.create_button.setObjectName("primaryButton")
        self.create_button.clicked.connect(self._create)
        create_layout.addWidget(self.create_button)
        self.go_button = QPushButton("Перейти к подбору")
        self.go_button.setEnabled(False)
        self.go_button.clicked.connect(self._go)
        create_layout.addWidget(self.go_button)
        create_layout.addStretch()
        row.addWidget(create, 1)

        listing, listing_layout = make_card((22, 20, 22, 20), 12)
        listing_layout.addWidget(section("Созданные в этой сессии"))
        listing_layout.addWidget(muted("Нажмите на клиента, чтобы подобрать ему препараты.", True))
        self.list = QListWidget()
        self.list.itemClicked.connect(self._chosen)
        listing_layout.addWidget(self.list, 1)
        row.addWidget(listing, 1)

        self.root.addLayout(row, 1)

    def _create(self) -> None:
        name = self.name_input.text().strip()
        note = self.note_input.text().strip()
        if not name:
            notify(self, "Введите имя клиента.", "error")
            return
        client = call_api(self, self.api.create_client, name, note or None)
        if client is None:
            return
        client_id = int(client.get("id"))
        client_name = str(client.get("full_name", name))
        self.known_clients[client_id] = client_name
        self.last_client = (client_id, client_name)
        item = QListWidgetItem(f"ID {client_id}   {client_name}")
        item.setData(Qt.ItemDataRole.UserRole, client_id)
        self.list.insertItem(0, item)
        self.go_button.setEnabled(True)
        self.name_input.clear()
        self.note_input.clear()
        notify(self, f"Клиент создан: {client_name} (ID {client_id}).", "success")
        self.client_created.emit(client_id, client_name)

    def _go(self) -> None:
        if self.last_client is not None:
            self.client_chosen.emit(*self.last_client)

    def _chosen(self, item: QListWidgetItem) -> None:
        client_id = int(item.data(Qt.ItemDataRole.UserRole))
        self.client_chosen.emit(client_id, self.known_clients.get(client_id, ""))


class HistoryPage(Page):
    def __init__(self, api: ApiClient):
        super().__init__("История", "Найдите клиента по ID или по части имени.")
        self.api = api

        bar = QHBoxLayout()
        bar.setSpacing(12)
        self.query = QLineEdit()
        self.query.setPlaceholderText("ID или имя клиента")
        self.query.returnPressed.connect(self.search)
        bar.addWidget(self.query, 1)
        self.search_button = QPushButton("Найти")
        self.search_button.setObjectName("primaryButton")
        self.search_button.clicked.connect(self.search)
        bar.addWidget(self.search_button)
        self.count = muted("")
        bar.addWidget(self.count)
        self.root.addLayout(bar)

        scroll, body = make_scroll()
        self.list_layout = QVBoxLayout(body)
        self.list_layout.setContentsMargins(0, 0, 6, 0)
        self.list_layout.setSpacing(12)
        self.root.addWidget(scroll, 1)

    def search(self) -> None:
        query = self.query.text().strip()
        if not query:
            notify(self, "Введите ID или имя клиента.", "error")
            return
        data = call_api(self, self.api.get_history, query)
        if data is None:
            return
        items = data.get("items", [])
        self.render(items)

    def render(self, items: list[dict[str, Any]]) -> None:
        clear_layout(self.list_layout)
        groups: dict[Any, list[dict[str, Any]]] = {}
        for item in items:
            groups.setdefault(item.get("recommendation_id"), []).append(item)
        self.count.setText(f"Рекомендаций: {len(groups)}")

        if not groups:
            label = QLabel("По этому запросу записей нет.")
            label.setObjectName("empty")
            self.list_layout.addWidget(label)
            self.list_layout.addStretch()
            return

        for rec_id, rows in groups.items():
            first = rows[0]
            card, layout = make_card((18, 14, 18, 14), 8)
            head = QHBoxLayout()
            title = QLabel(f"Рекомендация №{rec_id}")
            title.setObjectName("cardTitle")
            head.addWidget(title)
            head.addStretch()
            head.addWidget(muted(format_date(first.get("recommendation_date"))))
            layout.addLayout(head)
            layout.addWidget(muted(f"{first.get('client_name', '')} (ID {first.get('client_id', '')})"))
            divider = QFrame()
            divider.setObjectName("divider")
            divider.setFixedHeight(1)
            layout.addWidget(divider)
            for row in rows:
                line = QHBoxLayout()
                line.setSpacing(10)
                number = muted(f"№{row.get('medicine_number', '')}")
                number.setFixedWidth(46)
                line.addWidget(number)
                line.addWidget(QLabel(str(row.get("medicine_name", ""))), 1)
                line.addWidget(muted(str(row.get("medicine_category", ""))))
                line.addWidget(make_badge(str(row.get("evidence_type", ""))))
                layout.addLayout(line)
            self.list_layout.addWidget(card)
        self.list_layout.addStretch()


class SuppliersPage(Page):
    def __init__(self, api: ApiClient):
        super().__init__("Поставщики", "Аптеки и магазины Астаны, где можно искать препараты.")
        self.api = api
        self.items: list[dict[str, Any]] = []

        bar = QHBoxLayout()
        bar.setSpacing(12)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск по названию или адресу")
        self.search.textChanged.connect(self.render)
        bar.addWidget(self.search, 1)
        refresh = QPushButton("Обновить")
        refresh.clicked.connect(self.load)
        bar.addWidget(refresh)
        self.count = muted("")
        bar.addWidget(self.count)
        self.root.addLayout(bar)

        scroll, body = make_scroll()
        self.grid = QGridLayout(body)
        self.grid.setContentsMargins(0, 0, 6, 0)
        self.grid.setHorizontalSpacing(14)
        self.grid.setVerticalSpacing(12)
        self.grid.setColumnStretch(0, 1)
        self.grid.setColumnStretch(1, 1)
        self.root.addWidget(scroll, 1)

    def load(self) -> None:
        data = call_api(self, self.api.get_suppliers)
        if data is None:
            return
        self.items = data.get("items", [])
        self.render()

    def render(self) -> None:
        query = self.search.text().strip().lower()
        items = [
            item
            for item in self.items
            if query in " ".join(str(item.get(key) or "") for key in ("name", "address", "notes", "supplier_type")).lower()
        ]
        self.count.setText(f"Всего: {len(items)}")
        reset_grid(self.grid)
        for index, item in enumerate(items):
            self.grid.addWidget(self._card(item), index // 2, index % 2, Qt.AlignmentFlag.AlignTop)
        self.grid.setRowStretch((len(items) + 1) // 2, 1)

    def _card(self, item: dict[str, Any]) -> QFrame:
        card, layout = make_card((18, 16, 18, 16), 8)
        head = QHBoxLayout()
        title = QLabel(str(item.get("name", "")))
        title.setObjectName("cardTitle")
        title.setWordWrap(True)
        head.addWidget(title, 1)
        tag = QLabel(str(item.get("supplier_type", "")))
        tag.setObjectName("tag")
        tag.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        head.addWidget(tag)
        layout.addLayout(head)

        address = str(item.get("address", ""))
        address_label = QLabel(address)
        address_label.setWordWrap(True)
        layout.addWidget(address_label)

        notes = str(item.get("notes") or "")
        if notes:
            layout.addWidget(muted(notes, True))

        copy_button = QPushButton("Копировать адрес")
        copy_button.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        copy_button.clicked.connect(lambda _checked=False, text=address: self._copy(text))
        layout.addWidget(copy_button)
        return card

    def _copy(self, text: str) -> None:
        QApplication.clipboard().setText(text)
        notify(self, "Адрес скопирован.", "success")


class AdminPage(Page):
    client_deleted = pyqtSignal(int)

    def __init__(self, api: ApiClient):
        super().__init__("Администрирование", "Операции, доступные только администратору.")
        self.api = api

        row = QHBoxLayout()
        row.setSpacing(18)

        danger, danger_layout = make_card((22, 20, 22, 20), 14)
        danger_layout.addWidget(section("Удаление клиента"))
        danger_layout.addWidget(
            muted("Клиент и вся его история рекомендаций будут удалены без возможности восстановления.", True)
        )
        self.delete_input = QLineEdit()
        self.delete_input.setValidator(QIntValidator(1, 999999999))
        self.delete_input.setPlaceholderText("ID клиента")
        danger_layout.addWidget(labeled("ID клиента", self.delete_input))
        self.delete_button = QPushButton("Удалить клиента")
        self.delete_button.setObjectName("dangerButton")
        self.delete_button.clicked.connect(self._delete)
        danger_layout.addWidget(self.delete_button)
        danger_layout.addStretch()
        row.addWidget(danger, 1)

        server, server_layout = make_card((22, 20, 22, 20), 14)
        server_layout.addWidget(section("Сервер"))
        server_layout.addWidget(muted(f"Адрес API: {self.api.base_url}", True))
        check = QPushButton("Проверить подключение")
        check.clicked.connect(self._check)
        server_layout.addWidget(check)
        server_layout.addStretch()
        row.addWidget(server, 1)

        self.root.addLayout(row)
        self.root.addStretch()

    def _delete(self) -> None:
        raw = self.delete_input.text().strip()
        if not raw.isdigit():
            notify(self, "Укажите числовой ID клиента.", "error")
            return
        client_id = int(raw)
        answer = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Удалить клиента с ID {client_id} и всю его историю рекомендаций?\nДействие нельзя отменить.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        result = call_api(self, self.api.delete_client, client_id)
        if result is None:
            return
        notify(self, result.get("message", f"Клиент с ID {client_id} удалён."), "success")
        self.delete_input.clear()
        self.client_deleted.emit(client_id)

    def _check(self) -> None:
        result = call_api(self, self.api.get_categories)
        if result is not None:
            notify(self, "Сервер отвечает.", "success")


class HelpPage(Page):
    def __init__(self):
        super().__init__("Справка", "Как читать подборку препаратов.")
        card, layout = make_card((24, 22, 24, 22), 16)
        layout.addWidget(section("О доказательности препаратов"))
        rows = (
            (SCIENCE, "Есть клинические исследования, которые подтверждают эффект хотя бы частично."),
            (TRADITIONAL, "Основан на многолетнем применении. Надёжных клинических данных пока мало."),
        )
        for evidence, text in rows:
            line = QHBoxLayout()
            line.setSpacing(14)
            line.addWidget(make_badge(evidence), 0, Qt.AlignmentFlag.AlignTop)
            label = QLabel(text)
            label.setWordWrap(True)
            line.addWidget(label, 1)
            layout.addLayout(line)
        layout.addWidget(
            muted(
                "Деление ориентировочное и основано на общем уровне научных данных. "
                "Подборка носит справочный характер и не заменяет консультацию врача. "
                "Наличие препарата уточняйте у поставщика.",
                True,
            )
        )
        self.root.addWidget(card)
        self.root.addStretch()


class AuthWindow(QWidget):
    authenticated = pyqtSignal()

    def __init__(self, api: ApiClient):
        super().__init__()
        self.api = api
        self.setWindowTitle("Королевская Аптека Тайланд")
        self.setFixedSize(900, 560)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        panel = QFrame()
        panel.setObjectName("brandPanel")
        panel.setFixedWidth(360)
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(40, 48, 40, 36)
        panel_layout.setSpacing(14)
        panel_layout.addWidget(BrandMark(60))
        panel_layout.addSpacing(10)
        title = QLabel("Королевская\nАптека Тайланд")
        title.setObjectName("brandTitle")
        text = QLabel("Подбор тайских препаратов по запросу клиента: традиционных и проверенных наукой.")
        text.setObjectName("brandText")
        text.setWordWrap(True)
        panel_layout.addWidget(title)
        panel_layout.addWidget(text)
        panel_layout.addStretch()
        self.status = QLabel("")
        self.status.setObjectName("brandText")
        self.status.setWordWrap(True)
        panel_layout.addWidget(self.status)
        layout.addWidget(panel)

        right = QWidget()
        right.setObjectName("authRoot")
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(56, 48, 56, 40)
        right_layout.setSpacing(20)
        heading = QLabel("Вход в систему")
        heading.setObjectName("pageTitle")
        right_layout.addWidget(heading)
        self.mode = Segmented([("Вход", 0), ("Регистрация", 1)])
        self.mode.changed.connect(lambda: self.forms.setCurrentIndex(self.mode.value()))
        right_layout.addWidget(self.mode, 0, Qt.AlignmentFlag.AlignLeft)
        self.forms = QStackedWidget()
        self.forms.addWidget(self._login_form())
        self.forms.addWidget(self._register_form())
        right_layout.addWidget(self.forms)
        right_layout.addStretch()
        layout.addWidget(right, 1)

        self.toast = Toast(self)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.toast.reposition()

    def _password_toggle(self, *fields: QLineEdit) -> QCheckBox:
        box = QCheckBox("Показать пароль")

        def toggle(checked: bool) -> None:
            mode = QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
            for field in fields:
                field.setEchoMode(mode)

        box.toggled.connect(toggle)
        return box

    def _login_form(self) -> QWidget:
        form = QWidget()
        layout = QVBoxLayout(form)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        self.login_user = QLineEdit()
        self.login_user.setPlaceholderText("Введите логин")
        self.login_pass = QLineEdit()
        self.login_pass.setPlaceholderText("Введите пароль")
        self.login_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.login_pass.returnPressed.connect(self._login)

        layout.addWidget(labeled("Логин", self.login_user))
        layout.addWidget(labeled("Пароль", self.login_pass))
        layout.addWidget(self._password_toggle(self.login_pass))
        self.login_button = QPushButton("Войти")
        self.login_button.setObjectName("primaryButton")
        self.login_button.clicked.connect(self._login)
        layout.addWidget(self.login_button)
        return form

    def _register_form(self) -> QWidget:
        form = QWidget()
        layout = QVBoxLayout(form)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        self.reg_user = QLineEdit()
        self.reg_user.setPlaceholderText("Минимум 3 символа")
        self.reg_pass = QLineEdit()
        self.reg_pass.setPlaceholderText("Минимум 4 символа")
        self.reg_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_admin = QLineEdit()
        self.reg_admin.setPlaceholderText("Оставьте пустым для обычного сотрудника")
        self.reg_admin.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_admin.returnPressed.connect(self._register)

        layout.addWidget(labeled("Логин", self.reg_user))
        layout.addWidget(labeled("Пароль", self.reg_pass))
        layout.addWidget(labeled("Пароль администратора", self.reg_admin))
        layout.addWidget(self._password_toggle(self.reg_pass, self.reg_admin))
        self.register_button = QPushButton("Создать аккаунт")
        self.register_button.setObjectName("primaryButton")
        self.register_button.clicked.connect(self._register)
        layout.addWidget(self.register_button)
        return form

    def check_server(self) -> None:
        try:
            self.api.get_categories()
            ok = True
        except ApiError:
            ok = False
        color = "#7ED9B5" if ok else "#FFB4AB"
        state = "Сервер доступен" if ok else "Сервер не отвечает"
        self.status.setStyleSheet(f"color: {color};")
        self.status.setText(f"{state}: {self.api.base_url}")

    def reset_fields(self) -> None:
        self.login_pass.clear()
        self.reg_pass.clear()
        self.reg_admin.clear()
        self.mode.reset()
        self.forms.setCurrentIndex(0)
        self.login_user.setFocus()

    def _login(self) -> None:
        username = self.login_user.text().strip()
        password = self.login_pass.text()
        if not username or not password:
            notify(self, "Введите логин и пароль.", "error")
            return
        self.login_button.setEnabled(False)
        try:
            self.api.login(username, password)
        except ApiError as exc:
            notify(self, exc.message, "error")
            return
        finally:
            self.login_button.setEnabled(True)
        self.authenticated.emit()

    def _register(self) -> None:
        username = self.reg_user.text().strip()
        password = self.reg_pass.text()
        admin_password = self.reg_admin.text().strip() or None
        if len(username) < 3:
            notify(self, "Логин должен быть не короче 3 символов.", "error")
            return
        if len(password) < 4:
            notify(self, "Пароль должен быть не короче 4 символов.", "error")
            return
        self.register_button.setEnabled(False)
        try:
            result = self.api.register(username, password, admin_password)
        except ApiError as exc:
            notify(self, exc.message, "error")
            return
        finally:
            self.register_button.setEnabled(True)

        role = result.get("user", {}).get("role", "user")
        role_name = "администратор" if role == "admin" else "сотрудник"
        notify(self, f"Аккаунт создан ({role_name}). Теперь войдите.", "success")
        self.login_user.setText(username)
        self.login_pass.clear()
        self.reg_pass.clear()
        self.reg_admin.clear()
        self.mode.reset()
        self.forms.setCurrentIndex(0)
        self.login_pass.setFocus()


class MainWindow(QMainWindow):
    logged_out = pyqtSignal()

    def __init__(self, api: ApiClient):
        super().__init__()
        self.api = api
        self.known_clients: dict[int, str] = {}
        self.setWindowTitle("Королевская Аптека Тайланд")
        self.resize(1200, 780)
        self.setMinimumSize(1020, 680)

        central = QWidget()
        central.setObjectName("root")
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(0, 24, 0, 20)
        side.setSpacing(0)

        brand = QHBoxLayout()
        brand.setContentsMargins(20, 0, 20, 0)
        brand.setSpacing(12)
        brand.addWidget(BrandMark(42))
        title = QLabel("Королевская\nАптека Тайланд")
        title.setObjectName("sideTitle")
        brand.addWidget(title, 1)
        side.addLayout(brand)
        side.addSpacing(26)

        self.pick = PickPage(api, self.known_clients)
        self.catalog = CatalogPage(api)
        self.clients = ClientsPage(api, self.known_clients)
        self.history = HistoryPage(api)
        self.suppliers = SuppliersPage(api)
        self.help = HelpPage()
        pages = [
            ("Подбор", self.pick),
            ("Каталог", self.catalog),
            ("Клиенты", self.clients),
            ("История", self.history),
            ("Поставщики", self.suppliers),
        ]
        self.admin: AdminPage | None = None
        if api.role == "admin":
            self.admin = AdminPage(api)
            self.admin.client_deleted.connect(self.pick.client_deleted)
            pages.append(("Администрирование", self.admin))
        pages.append(("Справка", self.help))

        self.stack = QStackedWidget()
        self.nav = QButtonGroup(self)
        self.nav.setExclusive(True)
        for index, (label, page) in enumerate(pages):
            button = QPushButton(label)
            button.setObjectName("nav")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            self.nav.addButton(button, index)
            side.addWidget(button)
            self.stack.addWidget(page)
        self.nav.button(0).setChecked(True)
        self.nav.idClicked.connect(self.stack.setCurrentIndex)
        side.addStretch()

        user_box = QVBoxLayout()
        user_box.setContentsMargins(20, 0, 20, 0)
        user_box.setSpacing(2)
        self.user_label = QLabel("")
        self.user_label.setObjectName("sideUser")
        self.role_label = QLabel("")
        self.role_label.setObjectName("sideRole")
        user_box.addWidget(self.user_label)
        user_box.addWidget(self.role_label)
        user_box.addSpacing(12)
        logout = QPushButton("Выйти")
        logout.setObjectName("ghost")
        logout.setCursor(Qt.CursorShape.PointingHandCursor)
        logout.clicked.connect(self._logout)
        user_box.addWidget(logout)
        side.addLayout(user_box)

        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)

        self.clients.client_created.connect(self._client_created)
        self.clients.client_chosen.connect(self._open_pick)
        self.toast = Toast(central)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.toast.reposition()

    def _client_created(self, client_id: int, _name: str) -> None:
        self.pick.select_client(client_id)

    def _open_pick(self, client_id: int, _name: str) -> None:
        self.pick.select_client(client_id)
        self.nav.button(0).click()

    def _logout(self) -> None:
        self.api.logout()
        self.logged_out.emit()

    def load_session(self) -> None:
        self.user_label.setText(self.api.username)
        self.role_label.setText("Администратор" if self.api.role == "admin" else "Сотрудник")
        categories = call_api(self, self.api.get_categories) or []
        self.pick.set_categories(categories)
        self.catalog.set_categories(categories)
        self.catalog.load()
        self.suppliers.load()


class AppController:
    def __init__(self) -> None:
        self.api = ApiClient()
        self.auth_window = AuthWindow(self.api)
        self.main_window: MainWindow | None = None
        self.auth_window.authenticated.connect(self._on_authenticated)

    def start(self) -> None:
        self.auth_window.show()
        QTimer.singleShot(200, self.auth_window.check_server)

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
        self.auth_window.check_server()


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont("Noto Sans", 10))
    app.setStyleSheet(STYLE)

    controller = AppController()
    controller.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())