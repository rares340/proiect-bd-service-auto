from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFormLayout, QLineEdit, QPushButton, QMessageBox
)

import api
from api import ApiError
from session import UserSession


class LoginWindow(QWidget):
    def __init__(self, on_login_success):
        super().__init__()
        self.on_login_success = on_login_success
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Autentificare")
        self.resize(400, 250)

        layout = QVBoxLayout()

        title = QLabel("Autentificare Sistem")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        layout.addWidget(title)

        form_layout = QFormLayout()
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Introduceti utilizatorul")
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setPlaceholderText("Introduceti parola")
        self.pass_input.returnPressed.connect(self.handle_login)

        form_layout.addRow("Utilizator:", self.user_input)
        form_layout.addRow("Parola:", self.pass_input)
        layout.addLayout(form_layout)

        self.login_btn = QPushButton("Conectare")
        self.login_btn.setStyleSheet("background-color: #2b5797; color: white; font-weight: bold; padding: 8px;")
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)

        self.setLayout(layout)

    def handle_login(self):
        username = self.user_input.text().strip()
        password = self.pass_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Eroare", "Completati toate campurile")
            return

        try:
            data = api.post("/login", json={"nume_utilizator": username, "parola": password})
        except ApiError as e:
            QMessageBox.critical(self, "Acces esuat", str(e))
            return

        UserSession.get_instance().set_session(data)
        self.on_login_success()
