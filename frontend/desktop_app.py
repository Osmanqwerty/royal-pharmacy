import os
import re
import sys
from typing import Any

import requests
from PyQt6.QtCore import QRectF, QSettings, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QFontDatabase,
    QIcon,
    QIntValidator,
    QPainter,
    QPalette,
    QPixmap,
)
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFontComboBox,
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

DEFAULT_THEME = "Нефрит"
DEFAULT_FONT = "Segoe UI"
DEFAULT_SIZE = 13

BASE_THEME = {
    "bg": "#EEF3F1", "surface": "#FFFFFF", "surface_alt": "#F7FAF8", "hover": "#F1F6F3", "soft": "#E7F0EC",
    "border": "#C9D6D0", "card_border": "#D5E0DB", "divider": "#E3EBE7", "row_line": "#EDF2EF",
    "text": "#000000", "muted": "#3F4B46", "placeholder": "#6B7A74",
    "accent": "#1D6B58", "accent_hover": "#175646", "accent_text": "#FFFFFF", "accent_disabled": "#B9CCC5",
    "side_bg": "#0F2F28", "side_text": "#C9DDD6", "side_role": "#9FBFB4", "brand_text": "#B7D2C8",
    "gold": "#E2A52B", "ghost_border": "#2D5A4E", "ghost_hover": "#17463B",
    "sci_stripe": "#1FA38D", "sci_bg": "#DDF3EE", "sci_text": "#0B6556",
    "trad_stripe": "#D9922B", "trad_bg": "#FBEBCF", "trad_text": "#8A5A0B",
    "danger": "#B3261E", "danger_hover": "#8F1D17",
    "scroll": "#BFD0C9", "toast_bg": "#14231F", "toast_ok": "#1D6B58", "toast_err": "#B3261E",
    "tag_bg": "#EEF3F1", "disabled_text": "#9AAAA4", "disabled_bg": "#F1F4F2",
}

THEMES = {
    "Нефрит": dict(BASE_THEME),
    "Тёмная": dict(BASE_THEME, **{
        "bg": "#14191C", "surface": "#1D2529", "surface_alt": "#222C31", "hover": "#26323A", "soft": "#2C3A42",
        "border": "#3A4A52", "card_border": "#2E3B42", "divider": "#2E3B42", "row_line": "#27333A",
        "text": "#F2F5F4", "muted": "#B4C2BD", "placeholder": "#8FA19A",
        "accent": "#2FA98C", "accent_hover": "#3FBFA0", "accent_text": "#06201A", "accent_disabled": "#34504A",
        "side_bg": "#0C1113", "side_text": "#C9D6D1", "side_role": "#8FA8A0", "brand_text": "#B7C7C1",
        "ghost_border": "#2D4048", "ghost_hover": "#1A262B",
        "sci_stripe": "#2FA98C", "sci_bg": "#16403A", "sci_text": "#8FE3CF",
        "trad_stripe": "#E0A33A", "trad_bg": "#4A3711", "trad_text": "#F3CF8A",
        "danger": "#D9453B", "danger_hover": "#B83A31",
        "scroll": "#3A4A52", "toast_bg": "#3A4A52", "toast_ok": "#1F7F69", "toast_err": "#B3261E",
        "tag_bg": "#2C3A42", "disabled_text": "#6F817A", "disabled_bg": "#222C31",
    }),
    "Undertale": dict(BASE_THEME, **{
        "bg": "#000000", "surface": "#0A0A0A", "surface_alt": "#111111", "hover": "#1A1A1A", "soft": "#2A2A2A",
        "border": "#FFFFFF", "card_border": "#FFFFFF", "divider": "#555555", "row_line": "#333333",
        "text": "#FFFFFF", "muted": "#C8C8C8", "placeholder": "#8A8A8A",
        "accent": "#FFD800", "accent_hover": "#FFE84D", "accent_text": "#000000", "accent_disabled": "#6B5C00",
        "side_bg": "#000000", "side_text": "#FFFFFF", "side_role": "#FFD800", "brand_text": "#FFFFFF",
        "gold": "#FF0000", "ghost_border": "#FFFFFF", "ghost_hover": "#222222",
        "sci_stripe": "#00C000", "sci_bg": "#003D00", "sci_text": "#7CFF7C",
        "trad_stripe": "#FF8A00", "trad_bg": "#4A2A00", "trad_text": "#FFB84D",
        "danger": "#FF0000", "danger_hover": "#B30000",
        "scroll": "#888888", "toast_bg": "#2A2A2A", "toast_ok": "#007A00", "toast_err": "#C00000",
        "tag_bg": "#222222", "disabled_text": "#6E6E6E", "disabled_bg": "#151515",
    }),
    "Сакура": dict(BASE_THEME, **{
        "bg": "#FBF1F4", "surface": "#FFFFFF", "surface_alt": "#FDF7F9", "hover": "#FBEAF0", "soft": "#F8DDE7",
        "border": "#E6C9D3", "card_border": "#EED6DE", "divider": "#F1DDE4", "row_line": "#F6E6EB",
        "muted": "#5A4650", "placeholder": "#8E7580",
        "accent": "#C2416B", "accent_hover": "#A3345A", "accent_disabled": "#E5B5C4",
        "side_bg": "#4A1F30", "side_text": "#F4D6E0", "side_role": "#E3B2C3", "brand_text": "#EBC4D1",
        "gold": "#F2B84B", "ghost_border": "#7A3A52", "ghost_hover": "#5E2A40",
        "sci_text": "#0B5A4E", "trad_text": "#7A4E08",
        "scroll": "#E2BCCA", "toast_bg": "#3B1B28",
        "tag_bg": "#FBEAF0", "disabled_text": "#A79199", "disabled_bg": "#F6EAEE",
    }),
    "Океан": dict(BASE_THEME, **{
        "bg": "#EDF4FA", "surface": "#FFFFFF", "surface_alt": "#F6FAFD", "hover": "#EAF2F9", "soft": "#DCEAF6",
        "border": "#C3D5E4", "card_border": "#D0DFEB", "divider": "#E0EBF3", "row_line": "#E9F1F7",
        "muted": "#3A4A59", "placeholder": "#6D7F8F",
        "accent": "#1F6FB2", "accent_hover": "#175A93", "accent_disabled": "#AECBE4",
        "side_bg": "#0E2B45", "side_text": "#CFE1F0", "side_role": "#9DB9D0", "brand_text": "#B9D0E3",
        "gold": "#F2B84B", "ghost_border": "#24496B", "ghost_hover": "#173B5A",
        "sci_text": "#0B5A4E", "trad_text": "#7A4E08",
        "scroll": "#B9CEDF", "toast_bg": "#10263B",
        "tag_bg": "#EAF2F9", "disabled_text": "#8FA3B4", "disabled_bg": "#EAF0F5",
    }),
}

CURRENT = {"theme": THEMES[DEFAULT_THEME]}

STYLE_TEMPLATE = """
QWidget { font-size: @fs@px; }
QWidget#root, QWidget#authRoot, QWidget#page { background: @bg@; }
QLabel { background: transparent; color: @text@; }
QToolTip { background: @toast_bg@; color: #FFFFFF; border: none; padding: 6px; }

QFrame#sidebar, QFrame#brandPanel { background: @side_bg@; }
QLabel#sideTitle { color: #FFFFFF; font-size: @fs_m@px; font-weight: 700; }
QLabel#sideUser { color: #FFFFFF; font-size: @fs@px; font-weight: 600; }
QLabel#sideRole { color: @side_role@; font-size: @fs_s@px; }
QLabel#brandTitle { color: #FFFFFF; font-size: @fs_brand@px; font-weight: 700; }
QLabel#brandText { color: @brand_text@; font-size: @fs@px; }

QPushButton#nav {
    background: transparent; color: @side_text@; border: none;
    border-left: 3px solid transparent; border-radius: 0;
    text-align: left; padding: 12px 20px; font-size: @fs@px;
}
QPushButton#nav:hover { background: rgba(255, 255, 255, 6%); }
QPushButton#nav:checked {
    background: rgba(255, 255, 255, 12%); color: #FFFFFF;
    border-left: 3px solid @gold@;
}
QPushButton#ghost {
    background: transparent; color: @side_text@; border: 1px solid @ghost_border@;
    border-radius: 8px; padding: 8px 12px;
}
QPushButton#ghost:hover { background: @ghost_hover@; }

QLabel#pageTitle { font-size: @fs_title@px; font-weight: 700; color: @text@; }
QLabel#pageSub { font-size: @fs@px; color: @muted@; }
QLabel#sectionLabel { font-size: @fs_m@px; font-weight: 600; }
QLabel#fieldLabel { font-size: @fs_s@px; color: @muted@; }
QLabel#muted { font-size: @fs_s@px; color: @muted@; }
QLabel#groupTitle { font-size: @fs_l@px; font-weight: 700; color: @text@; padding-top: 6px; }
QLabel#cardTitle { font-size: @fs_m@px; font-weight: 600; }
QLabel#empty { color: @muted@; font-size: @fs@px; }
QLabel#sample {
    background: @surface_alt@; border: 1px solid @card_border@; border-radius: 10px;
    padding: 12px 14px; font-size: @fs_m@px;
}

QFrame#card { background: @surface@; border: 1px solid @card_border@; border-radius: 12px; }
QFrame#stripe {
    border: none; background: @sci_stripe@;
    border-top-left-radius: 11px; border-bottom-left-radius: 11px;
}
QFrame#stripe[evidence="traditional"] { background: @trad_stripe@; }
QFrame#divider { background: @divider@; border: none; }

QLabel#badge {
    border-radius: 9px; padding: 3px 10px; font-size: @fs_s@px; font-weight: 600;
    background: @sci_bg@; color: @sci_text@;
}
QLabel#badge[evidence="traditional"] { background: @trad_bg@; color: @trad_text@; }
QLabel#tag {
    background: @tag_bg@; color: @text@; border-radius: 9px;
    padding: 3px 10px; font-size: @fs_s@px;
}

QLineEdit, QComboBox {
    background: @surface@; border: 1px solid @border@; border-radius: 8px;
    padding: 9px 12px; color: @text@;
    selection-background-color: @accent@; selection-color: @accent_text@;
}
QLineEdit:focus, QComboBox:focus { border: 1px solid @accent@; }
QComboBox QAbstractItemView {
    background: @surface@; border: 1px solid @card_border@; outline: 0; color: @text@;
    selection-background-color: @soft@; selection-color: @text@;
}
QCheckBox { color: @text@; spacing: 8px; }

QPushButton {
    background: @surface@; color: @text@; border: 1px solid @border@;
    border-radius: 8px; padding: 9px 16px; font-weight: 500;
}
QPushButton:hover { background: @hover@; }
QPushButton:pressed { background: @soft@; }
QPushButton:disabled { color: @disabled_text@; background: @disabled_bg@; }
QPushButton#primaryButton {
    background: @accent@; color: @accent_text@; border: 1px solid @accent@; font-weight: 600;
}
QPushButton#primaryButton:hover { background: @accent_hover@; }
QPushButton#primaryButton:disabled {
    background: @accent_disabled@; border-color: @accent_disabled@; color: @accent_text@;
}
QPushButton#dangerButton {
    background: @danger@; color: #FFFFFF; border: 1px solid @danger@; font-weight: 600;
}
QPushButton#dangerButton:hover { background: @danger_hover@; }

QPushButton#chip {
    background: @surface@; border: 1px solid @border@; border-radius: 17px;
    padding: 8px 14px; text-align: left;
}
QPushButton#chip:hover { background: @hover@; }
QPushButton#chip:checked { background: @accent@; border-color: @accent@; color: @accent_text@; }

QPushButton#seg { background: @surface@; border: 1px solid @border@; border-radius: 0; padding: 8px 16px; }
QPushButton#seg[pos="left"] { border-top-left-radius: 8px; border-bottom-left-radius: 8px; }
QPushButton#seg[pos="mid"] { border-left: none; }
QPushButton#seg[pos="right"] {
    border-left: none; border-top-right-radius: 8px; border-bottom-right-radius: 8px;
}
QPushButton#seg:hover { background: @hover@; }
QPushButton#seg:checked { background: @accent@; border-color: @accent@; color: @accent_text@; }

QTableWidget {
    background: @surface@; alternate-background-color: @surface_alt@;
    border: 1px solid @card_border@; border-radius: 8px; gridline-color: transparent;
    color: @text@; selection-background-color: @soft@; selection-color: @text@; outline: 0;
}
QTableWidget::item { padding: 6px 8px; border-bottom: 1px solid @row_line@; color: @text@; }
QHeaderView::section {
    background: @hover@; color: @text@; font-weight: 600; border: none;
    border-bottom: 1px solid @card_border@; padding: 10px; text-align: left;
}
QTableCornerButton::section { background: @hover@; border: none; }

QListWidget {
    background: @surface@; border: 1px solid @card_border@; border-radius: 10px;
    padding: 6px; outline: 0; color: @text@;
}
QListWidget::item { padding: 10px 12px; border-radius: 8px; }
QListWidget::item:hover { background: @hover@; }
QListWidget::item:selected { background: @soft@; color: @text@; }

QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }
QWidget#scrollBody { background: transparent; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: @scroll@; border-radius: 4px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }

QLabel#toast { background: @toast_bg@; color: #FFFFFF; border-radius: 10px; font-size: @fs@px; }
QLabel#toast[kind="error"] { background: @toast_err@; }
QLabel#toast[kind="success"] { background: @toast_ok@; }

QMessageBox, QDialog { background: @surface@; }
QMessageBox QLabel { color: @text@; }
"""


def theme_color(key: str) -> str:
    return CURRENT["theme"][key]


def build_style(theme_name: str, base_size: int) -> str:
    values: dict[str, Any] = dict(THEMES.get(theme_name, THEMES[DEFAULT_THEME]))
    values.update(
        {
            "fs": base_size,
            "fs_s": base_size - 1,
            "fs_m": base_size + 2,
            "fs_l": base_size + 3,
            "fs_title": base_size + 13,
            "fs_brand": base_size + 15,
        }
    )
    return re.sub(r"@(\w+)@", lambda match: str(values[match.group(1)]), STYLE_TEMPLATE)


def build_palette(theme: dict[str, str]) -> QPalette:
    palette = QPalette()
    roles = (
        (QPalette.ColorRole.Window, "bg"),
        (QPalette.ColorRole.WindowText, "text"),
        (QPalette.ColorRole.Base, "surface"),
        (QPalette.ColorRole.AlternateBase, "surface_alt"),
        (QPalette.ColorRole.Text, "text"),
        (QPalette.ColorRole.Button, "surface"),
        (QPalette.ColorRole.ButtonText, "text"),
        (QPalette.ColorRole.PlaceholderText, "placeholder"),
        (QPalette.ColorRole.ToolTipBase, "toast_bg"),
        (QPalette.ColorRole.Highlight, "accent"),
        (QPalette.ColorRole.HighlightedText, "accent_text"),
    )
    for role, key in roles:
        palette.setColor(role, QColor(theme[key]))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor("#FFFFFF"))
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, QColor(theme["disabled_text"]))
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, QColor(theme["disabled_text"]))
    return palette


def load_appearance() -> tuple[str, str, int]:
    settings = QSettings("RoyalPharmacy", "Frontend")
    theme = str(settings.value("theme", DEFAULT_THEME))
    family = str(settings.value("font_family", DEFAULT_FONT))
    try:
        size = int(settings.value("font_size", DEFAULT_SIZE))
    except (TypeError, ValueError):
        size = DEFAULT_SIZE
    if theme not in THEMES:
        theme = DEFAULT_THEME
    return theme, family, max(10, min(20, size))


def apply_appearance(theme_name: str, family: str, size: int) -> None:
    app = QApplication.instance()
    if theme_name not in THEMES:
        theme_name = DEFAULT_THEME
    CURRENT["theme"] = THEMES[theme_name]
    font = QFont(family)
    font.setPixelSize(size)
    app.setPalette(build_palette(CURRENT["theme"]))
    app.setFont(font)
    app.setStyleSheet(build_style(theme_name, size))
    settings = QSettings("RoyalPharmacy", "Frontend")
    settings.setValue("theme", theme_name)
    settings.setValue("font_family", family)
    settings.setValue("font_size", size)


def swatch_icon(theme_name: str) -> QIcon:
    theme = THEMES[theme_name]
    pixmap = QPixmap(52, 18)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QColor("#8A8A8A"))
    for index, key in enumerate(("bg", "side_bg", "accent", "gold")):
        painter.setBrush(QColor(theme[key]))
        painter.drawRoundedRect(QRectF(index * 13 + 0.5, 0.5, 10, 17), 4, 4)
    painter.end()
    return QIcon(pixmap)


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
        painter.setBrush(QColor(theme_color("gold")))
        painter.drawRoundedRect(QRectF(0, 0, side, side), side * 0.28, side * 0.28)
        painter.setBrush(QColor(theme_color("side_bg")))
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
            style = f"background: {theme_color('sci_bg')}; color: {theme_color('text')};"
        else:
            style = f"background: {theme_color('divider')}; color: {theme_color('text')};"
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
            color = theme_color("sci_text") if evidence_text == SCIENCE else theme_color("trad_text")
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


class SettingsPage(Page):
    appearance_changed = pyqtSignal(str, str, int)

    def __init__(self):
        super().__init__("Настройки", "Шрифт и цветовая тема. Изменения применяются сразу и запоминаются.")
        theme_name, family, size = load_appearance()
        self.theme_names = list(THEMES)

        font_card, font_layout = make_card((22, 20, 22, 20), 14)
        font_layout.addWidget(section("Шрифт"))
        row = QHBoxLayout()
        row.setSpacing(12)
        self.font_box = QFontComboBox()
        self.font_box.setCurrentFont(QFont(family))
        row.addWidget(labeled("Семейство шрифта", self.font_box), 1)
        self.size_box = QComboBox()
        for value in (11, 12, 13, 14, 15, 16, 18):
            self.size_box.addItem(f"{value} px", value)
        self.size_box.setCurrentIndex(max(self.size_box.findData(size), 0))
        row.addWidget(labeled("Размер", self.size_box))
        font_layout.addLayout(row)

        quick = QHBoxLayout()
        quick.setSpacing(8)
        quick.addWidget(muted("Быстрый выбор:"))
        for name in ("Segoe UI", "Comic Sans MS", "Papyrus", "Consolas"):
            button = QPushButton(name)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda _checked=False, value=name: self._quick_font(value))
            quick.addWidget(button)
        quick.addStretch()
        font_layout.addLayout(quick)

        sample = QLabel("Съешь ещё этих мягких французских булок, да выпей чаю. Abc 0123456789")
        sample.setObjectName("sample")
        sample.setWordWrap(True)
        font_layout.addWidget(sample)
        font_layout.addWidget(
            muted("Показываются только шрифты, установленные в системе. Если у шрифта нет русских букв, их подставит другой шрифт.", True)
        )
        self.root.addWidget(font_card)

        theme_card, theme_layout = make_card((22, 20, 22, 20), 14)
        theme_layout.addWidget(section("Цветовая тема"))
        grid = QGridLayout()
        grid.setSpacing(10)
        self.theme_group = QButtonGroup(self)
        self.theme_group.setExclusive(True)
        for index, name in enumerate(self.theme_names):
            chip = QPushButton(name)
            chip.setObjectName("chip")
            chip.setCheckable(True)
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            chip.setIcon(swatch_icon(name))
            chip.setIconSize(QSize(52, 18))
            chip.setChecked(name == theme_name)
            self.theme_group.addButton(chip, index)
            grid.addWidget(chip, index // 3, index % 3)
        for column in range(3):
            grid.setColumnStretch(column, 1)
        theme_layout.addLayout(grid)
        reset = QPushButton("Сбросить настройки")
        reset.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        reset.clicked.connect(self._reset)
        theme_layout.addWidget(reset)
        self.root.addWidget(theme_card)
        self.root.addStretch()

        self.font_box.currentFontChanged.connect(self._emit)
        self.size_box.currentIndexChanged.connect(self._emit)
        self.theme_group.idClicked.connect(self._emit)

    def _emit(self, *_args) -> None:
        theme = self.theme_names[self.theme_group.checkedId()]
        family = self.font_box.currentFont().family()
        size = int(self.size_box.currentData())
        self.appearance_changed.emit(theme, family, size)

    def _quick_font(self, name: str) -> None:
        installed = {family.lower() for family in QFontDatabase.families()}
        if name.lower() not in installed:
            notify(self, f"Шрифт «{name}» не установлен в системе.", "error")
            return
        self.font_box.setCurrentFont(QFont(name))

    def _reset(self) -> None:
        self.font_box.blockSignals(True)
        self.size_box.blockSignals(True)
        self.font_box.setCurrentFont(QFont(DEFAULT_FONT))
        self.size_box.setCurrentIndex(max(self.size_box.findData(DEFAULT_SIZE), 0))
        self.font_box.blockSignals(False)
        self.size_box.blockSignals(False)
        self.theme_group.button(self.theme_names.index(DEFAULT_THEME)).setChecked(True)
        self._emit()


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
        self.settings = SettingsPage()
        pages.append(("Настройки", self.settings))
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
        self.settings.appearance_changed.connect(self._appearance_changed)
        self.toast = Toast(central)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.toast.reposition()

    def _client_created(self, client_id: int, _name: str) -> None:
        self.pick.select_client(client_id)

    def _open_pick(self, client_id: int, _name: str) -> None:
        self.pick.select_client(client_id)
        self.nav.button(0).click()

    def _appearance_changed(self, theme: str, family: str, size: int) -> None:
        apply_appearance(theme, family, size)
        self.catalog.apply_filter()
        for mark in self.findChildren(BrandMark):
            mark.update()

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
    theme, family, size = load_appearance()
    apply_appearance(theme, family, size)

    controller = AppController()
    controller.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())